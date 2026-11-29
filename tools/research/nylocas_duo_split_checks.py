"""Compare native split coordinates and expiry blast bounds with original Blert duo events.

Run alongside nylocas_duo_accuracy.py. Prints descriptive counts without mutating data.
The optional witness output is one row per screened player and natural expiry.
"""

import argparse
import json
from collections import Counter, defaultdict

from nylocas_duo_accuracy import CORPUS, human_rooms


def point(event):
    return event["xCoord"], event["yCoord"]


def distance(player, anchor, size=1):
    x, y = anchor
    px, py = player
    return max(0, x - px, px - (x + size - 1), y - py, py - (y + size - 1))


def split_counts(events, bodies, births, removals, players, counts):
    """Use all child births on single-parent ticks, including missing parent IDs."""
    parents_at = defaultdict(list)
    children_at = defaultdict(list)
    children_of = defaultdict(list)
    wave31, = (e["tick"] for e in events if e["type"] == 120 and e["nyloWave"]["wave"] == 31)
    for rid, body in bodies.items():
        meta = body["nylo"]
        if meta["big"]:
            parents_at[body["deathTick"]].append(rid)
        elif meta["spawnType"] not in (1, 2, 3):
            children_at[body["spawnTick"]].append(rid)
            children_of[meta["parentRoomId"]].append(rid)
            counts["split children"] += 1
            counts[f"child style {meta['style']}"] += 1
    assert parents_at.keys() == children_at.keys()
    changed_room = False
    for tick, parents in parents_at.items():
        assert len(children_at[tick]) == 2 * len(parents)
        single = len(parents) == 1
        for rid in parents:
            counts["big parents"] += 1
            kids = children_at[tick] if single else children_of[rid]
            if len(kids) != 2:
                counts["unresolved pairs"] += 1
                continue
            assert all(births[k]["tick"] == tick for k in kids)
            px, py = point(removals[rid])
            expected = [(px, py), (px + 1, py + 1)]
            observed = sorted((point(births[k]) for k in kids), key=lambda p: p[1])
            counts["resolved pairs"] += 1
            if tick >= wave31:
                counts["resolved pairs from wave 31"] += 1
            if observed == expected:
                continue
            changed_room = True
            counts["different pairs"] += 1
            counts["different pairs on single-parent ticks"] += single
            counts["different pairs from wave 31"] += tick >= wave31
            # Pair the children by their two distinct y coordinates; avoid assuming
            # that room IDs encode their original parent-offset ordering.
            for real, local in zip(observed, expected):
                if real == local:
                    continue
                dx = real[0] - local[0]
                assert real[1] == local[1] and abs(dx) == 1
                inward = (local[0] < 3290 and dx == 1) or (local[0] > 3301 and dx == -1)
                counts["inward child displacements"] += inward
                counts["other child displacements"] += not inward
                if len(players[tick]) != 2:
                    counts["missing player position pairs"] += 1
                    continue
                observed_range = min(distance(p, real) for p in players[tick].values())
                local_range = min(distance(p, local) for p in players[tick].values())
                counts[f"local minus observed nearest-player distance {local_range - observed_range}"] += 1
                counts["within five observed but beyond five locally"] += observed_range <= 5 < local_range
    counts["rooms with different pair"] += changed_room


def blast_checks(uuid, hp_frames, fighting, expiries, counts, witnesses):
    """A loss is net player HP. Its source is unlabelled in the original events."""
    for name, frames in hp_frames.items():
        for tick, group in expiries.items():
            if any(t not in frames for t in range(tick - 5, tick + 5)):
                continue
            tile = frames[tick][0]
            if frames[tick - 1][0] != tile:
                continue
            # Exclude nearby ordinary wave fighting forms over a five-tick window.
            # Check the player's actual position at each sample and their blast-tick tile.
            if any(min(distance(frames[t][0], p, size), distance(tile, p, size)) <= 2
                   for t in range(tick - 3, tick + 2) for p, size in fighting[t]):
                continue
            for rid, anchor, size in group:
                if size == 1 and frames[tick + 1][0] != tile:
                    continue
                if any(other != rid and distance(tile, p, s) <= 4
                       for t in range(tick - 2, tick + 3)
                       for other, p, s in expiries.get(t, ())):
                    continue
                # Compare HP first at the predicted animation start, then the following
                # sample. The latter is the small's removal tick; big removal is +3.
                before, during, after = (frames[t][1] for t in (tick - 1, tick, tick + 1))
                edge = distance(tile, anchor, size)
                sw = distance(tile, anchor)
                tag = f"{'big' if size == 2 else 'small'} edge {min(edge, 4)} SW {min(sw, 5)}"
                counts[tag + " samples"] += 1
                counts[tag + " loss at animation tick"] += before > during
                counts[tag + " loss on following tick"] += during > after
                if witnesses is not None:
                    witnesses.append(dict(uuid=uuid, player=name, predicted_animation_tick=tick,
                                          room_id=rid, size=size, player_tile=tile, anchor=anchor,
                                          edge_distance=edge, sw_distance=sw,
                                          hp_before=before, hp_during=during, hp_after=after))


def check_form_changes_and_deaths(events, bodies, counts):
    positions, first_zero = defaultdict(dict), {}
    multi_hits = Counter()
    changes = Counter()
    previous_form = {}
    for event in events:
        tick = event["tick"]
        if event["type"] == 5:
            attack = event["attack"]
            if attack.get("weapon", {}).get("id") in (29084, 22325, 25736, 25739):
                multi_hits[attack.get("target", {}).get("roomId"), tick] += 1
            continue
        npc = event.get("npc", {})
        rid = npc.get("roomId")
        if rid not in bodies or event["type"] not in (7, 8):
            continue
        meta = bodies[rid]["nylo"]
        if meta["big"]:
            positions[rid][tick] = point(event)
            if npc["hitpoints"] >> 16 == 0:
                first_zero.setdefault(rid, tick)
        elif meta["spawnType"] not in (1, 2, 3):
            if previous_form.get(rid, npc["id"]) < 8348 <= npc["id"] and npc["hitpoints"] >> 16 > 0:
                changes[tick] += 1
            previous_form[rid] = npc["id"]
    counts["rooms with a live child changing to fighting form"] += bool(changes)
    counts["live children changing to fighting form"] += sum(changes.values())
    counts["ticks with multiple live children changing to fighting form"] += sum(n >= 2 for n in changes.values())
    for rid, tick in first_zero.items():
        number = multi_hits[rid, tick - 1]
        if number and all(positions[rid].get(t) == positions[rid][tick] for t in range(tick - 4, tick + 1)):
            delay = bodies[rid]["deathTick"] - tick
            counts[f"stationary multihit candidates with big removal at +{delay}"] += number


def analyze_room(raid, events, witnesses=None):
    room = raid["tobRooms"]["nylocas"]
    assert raid["mode"] == 11 and raid["scale"] == 2 and room["ticksLost"] == 0
    bodies = {b["roomId"]: b for b in room["npcs"].values() if 8342 <= b["spawnNpcId"] <= 8353}
    births, removals = {}, {}
    terminal_anchors = {}
    players, hp_frames = defaultdict(dict), defaultdict(dict)
    fighting, expiries = defaultdict(list), defaultdict(list)
    counts = Counter(rooms=1)
    for event in events:
        typ, tick = event["type"], event["tick"]
        if typ == 4:
            player = event["player"]
            name = player["name"]
            players[tick][name] = point(event)
            if "hitpoints" in player:
                hp_frames[name][tick] = point(event), player["hitpoints"] >> 16
            continue
        npc = event.get("npc", {})
        rid = npc.get("roomId")
        if rid not in bodies or typ not in (7, 8, 9):
            continue
        hp = npc["hitpoints"] >> 16
        body = bodies[rid]
        size = 2 if body["nylo"]["big"] else 1
        animation_tick = body["spawnTick"] + (52 if size == 2 else 51)
        if typ in (7, 8) and tick == animation_tick:
            terminal_anchors[rid] = point(event)
        if typ == 7:
            assert tick == body["spawnTick"]
            births[rid] = event
        if typ in (7, 8) and hp > 0 and 8348 <= npc["id"] <= 8353:
            fighting[tick].append((point(event), size))
        if typ == 9:
            assert tick == body["deathTick"]
            removals[rid] = event
            if hp > 0:
                age = tick - body["spawnTick"]
                assert age == (55 if size == 2 else 52)
                counts[f"positive HP removed at age {age}"] += 1
                assert terminal_anchors[rid] == point(event)
                expiries[animation_tick].append((rid, terminal_anchors[rid], size))
    assert births.keys() == removals.keys() == bodies.keys()
    check_form_changes_and_deaths(events, bodies, counts)
    split_counts(events, bodies, births, removals, players, counts)
    blast_checks(raid["uuid"], hp_frames, fighting, expiries, counts, witnesses)
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--witnesses", help="Optional path to save all screened expiry windows as JSON")
    args = parser.parse_args()
    vetted = {r["uuid"] for r in json.loads((CORPUS / "vetting/summary.json").read_text())
              ["eligiblePinnedRecordings"]}
    totals = defaultdict(Counter)
    witnesses = [] if args.witnesses else None
    for cohort, raid, events in human_rooms():
        counts = analyze_room(raid, events, witnesses)
        totals[cohort].update(counts)
        if cohort == "fast" and raid["uuid"] in vetted:
            totals["vetted fast subset"].update(counts)
    print(json.dumps(totals, sort_keys=True, indent=2))
    if args.witnesses:
        with open(args.witnesses, "w") as output:
            json.dump(witnesses, output, indent=2)


if __name__ == "__main__":
    main()
