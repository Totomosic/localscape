"""Compare player attack ticks with the first substantial HP loss on regular Nylocas.

Run alongside nylocas_duo_accuracy.py and nylocas_gear_damage_audit.py.
The JSON contains counters for matched observations, witnesses, and unmatched observations.
"""
import json
from collections import Counter, defaultdict

from nylocas_duo_accuracy import CORPUS, human_rooms
from nylocas_gear_damage_audit import apply_delta


ATTACKS = {
    12: "blowpipe", 16: "black_chin", 19: "claw_scratch", 24: "dinh_special",
    38: "scythe", 40: "shadow", 54: "twisted_bow", 101: "sulphur_blades",
    104: "eye", 120: "obligator_thrust", 121: "obligator_smash",
    124: "ascension", 125: "zorya", 126: "zorya_special", 127: "zorya_buffed",
}
RANGED = {12, 16, 54, 124}
MAGIC = {40, 104, 125, 126, 127}
AREA_NAMES = ("BARRAGE", "BURST", "SCYTHE", "CHIN_", "DINHS_SPEC", "HALBERD")


def impact_delay(kind, distance):
    if kind in {104, 54}:
        cycles = 46 + 5 * distance
    elif kind in {12, 16, 124}:
        cycles = 32 + 5 * distance
    elif kind == 40:
        cycles = 72 + 10 * distance
    elif kind in {125, 126, 127}:
        cycles = 36 + 5 * distance
    else:
        return 1
    return 1 + cycles // 30


def area_types():
    definitions = json.loads((CORPUS / "mage/attack-definitions.json").read_text())
    return {14, 120} | {
        row["protoId"] for row in definitions
        if any(name in row["name"] for name in AREA_NAMES)
    }


def new_summary():
    return dict(
        rooms=0, raw_events=0, raw_fields=Counter(), impact=defaultdict(Counter),
        observed_delays=defaultdict(Counter), outliers=[], gear=Counter(), eye_magic=Counter(),
        specials=Counter(), nine_tile_casts=[],
    )


def launch_equipment(summary, events, births):
    equipment, magic = defaultdict(dict), {}
    for event in sorted(events, key=lambda e: (e["tick"], e["type"] != 4)):
        if event["type"] == 4:
            update = event["player"]
            name = update["name"]
            if update.get("snapshot"):
                equipment[name].clear()
            for delta in update.get("equipmentDeltas", []):
                apply_delta(equipment[name], delta)
            if "magic" in update:
                magic[name] = update["magic"] >> 16
            continue
        if event["type"] != 5:
            continue
        attack = event["attack"]
        weapon = attack.get("weapon", {}).get("id")
        if weapon == 28688 and attack["type"] in {12, 68}:
            summary["specials"][f"stage_attack_{attack['type']}"] += 1
        room_id = attack.get("target", {}).get("roomId")
        if room_id not in births:
            continue
        name = event["player"]["name"]
        worn = equipment[name]
        if worn.get(4, (None,))[0] != weapon:
            continue
        if weapon == 31113:
            summary["eye_magic"][str(magic.get(name, "unreported"))] += 1
        if weapon == 34681:
            ammo = worn.get(3, (None,))[0]
            quiver = worn.get(11, (None,))[0]
            summary["gear"][f"{ammo},{quiver}"] += 1


def observe_room(summary, raid, events, area):
    uid = raid["uuid"]
    assert raid["mode"] == 11 and raid["scale"] == 2
    assert raid["tobRooms"]["nylocas"]["ticksLost"] == 0
    summary["rooms"] += 1
    summary["raw_events"] += len(events)
    births, hp, shots = {}, defaultdict(list), defaultdict(list)
    area_shots = []
    for event in sorted(events, key=lambda e: e["tick"]):
        summary["raw_fields"].update(event.keys())
        kind, tick = event["type"], event["tick"]
        if kind in {7, 8, 9}:
            npc = event["npc"]
            rid = npc["roomId"]
            if kind == 7 and npc.get("nylo"):
                births[rid] = npc["nylo"]
            if "hitpoints" in npc:
                hp[rid].append((tick, npc["hitpoints"] >> 16))
        elif kind == 5:
            attack = event["attack"]
            if "target" in attack:
                shots[attack["target"].get("roomId")].append(event)
            if attack["type"] in area:
                area_shots.append(event)
    launch_equipment(summary, events, births)
    for rid, target_shots in shots.items():
        if rid not in births or not hp[rid]:
            continue
        size = "big" if births[rid]["big"] else "small"
        for event in target_shots:
            a = event["attack"]
            if a.get("weapon", {}).get("id") == 34725 and a["type"] in {125, 126, 127}:
                if a.get("distanceToTarget", 0) >= 9:
                    summary["nine_tile_casts"].append({
                        "room": uid, "tick": event["tick"], "target": rid, "size": size,
                        "distance": a["distanceToTarget"], "origin": [event["xCoord"],event["yCoord"]],
                    })
        first = target_shots[0]
        attack = first["attack"]
        kind = attack["type"]
        distance = attack.get("distanceToTarget", 0)
        if kind not in ATTACKS or distance <= 0:
            continue
        required_style = 1 if kind in RANGED else 2 if kind in MAGIC else 0
        if required_style != births[rid]["style"]:
            continue
        tick, full = first["tick"], 16 if size == "big" else 8
        previous_hp = [health for t, health in hp[rid] if t <= tick]
        if not previous_hp or any(health != full for health in previous_hp):
            continue
        first_loss = next(((t, health) for t, health in hp[rid] if t > tick and health < full), None)
        if not first_loss:
            continue
        loss_tick, health = first_loss
        observed = loss_tick - tick
        if observed > 8 or full - health < 4:
            continue
        if len(target_shots) > 1 and target_shots[1]["tick"] <= loss_tick:
            continue
        if any(a is not first and tick - 6 <= a["tick"] <= loss_tick for a in area_shots):
            continue
        label = f"{size}:{ATTACKS[kind]}"
        expected = impact_delay(kind, distance)
        summary["impact"][label]["total"] += 1
        summary["impact"][label]["match"] += int(expected == observed)
        summary["observed_delays"][f"{label}:distance{distance}"][observed] += 1
        if expected != observed:
            summary["outliers"].append(dict(
                room=uid, tick=tick, target=rid, attack=label, wave=births[rid]["wave"],
                distance=distance, predicted=expected, observed=observed,
                first_hp=full, next_hp=health,
            ))


def main():
    cohort = json.loads((CORPUS / "vetting/summary.json").read_text())
    vetted = {room["uuid"] for room in cohort["eligiblePinnedRecordings"]}
    summaries = {group: new_summary() for group in ("recent", "vetted_fast")}
    area = area_types()
    for group, raid, events in human_rooms():
        if group == "fast" and raid["uuid"] not in vetted:
            continue
        observe_room(summaries["recent" if group == "recent" else "vetted_fast"], raid, events, area)
    assert summaries["vetted_fast"]["rooms"] == len(vetted)
    print(json.dumps(summaries, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
