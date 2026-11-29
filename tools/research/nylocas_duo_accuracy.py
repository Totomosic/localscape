"""Reproduce the November 29 duo phase and lifetime comparison from original events."""
import argparse
import csv
import gzip
import hashlib
import json
from io import TextIOWrapper
from pathlib import Path
from statistics import mean, median
from zipfile import ZipFile

CORPUS = Path(__file__).resolve().parents[2] / "docs/research/nylocas"
DATA = CORPUS / "duo-accuracy"


def read_archive(folder, entry):
    raw = gzip.decompress((folder / entry["path"]).read_bytes())
    if hashlib.sha256(raw).hexdigest() != entry["sha256"]:
        raise ValueError(f"Checksum mismatch in {entry['path']}")
    return json.loads(raw)


def human_rooms():
    seen = set()
    with ZipFile(DATA / "recent-blert.zip") as store:
        for row in json.loads(store.read("challenges.json")):
            if not row.get("splits", {}).get("42", {}).get("accurate"):
                continue
            uid = row["uuid"]
            assert uid not in seen
            seen.add(uid)
            raid = json.loads(store.read(f"{uid}.raid.json"))
            events = json.loads(store.read(f"{uid}.events.json"))
            assert raid["splits"]["42"] == row["splits"]["42"]["ticks"]
            yield "recent", raid, events

    for folder in (CORPUS / "ranger", CORPUS / "mage"):
        manifest = json.loads((folder / "manifest.json").read_text())
        for room in manifest["recordings"]:
            if room["uuid"] in seen:
                continue
            seen.add(room["uuid"])
            yield "fast", *(read_archive(folder, room["files"][kind]) for kind in ("raid", "events"))


def experienced_splits():
    """The same five vetted pairs, retaining every room in their pinned histories."""
    prior = json.loads((CORPUS / "vetting/summary.json").read_text())
    expected = {r["uuid"]: r["bossTicks"] for pair in prior["pairs"] if pair["vetted"]
                for r in pair["recordings"]}
    pages = json.loads(gzip.decompress((DATA / "experienced-splits.json.gz").read_bytes()))
    rooms = {}
    for page in pages.values():
        for row in page:
            uid = row["uuid"]
            assert uid not in rooms and row["mode"] == 11 and row["scale"] == 2
            splits = row["splits"]
            assert all(splits[k]["accurate"] for k in ("33", "36", "39", "42"))
            w20, w31, last, boss = (splits[k]["ticks"] for k in ("33", "36", "39", "42"))
            assert boss == expected[uid] and w20 <= w31 <= last < boss
            rooms[uid] = dict(postcap=w31 - w20, clear=last - w31, wait=boss - last, boss=boss)
    assert set(rooms) == set(expected)
    return rooms


def summarize_room(source, key, waves, cleanup, boss, bodies, hp_samples):
    # birth and removal use [birth, removal). Pre-wave-31 births include lane and split.
    final = [b for b in bodies if b["end"] == cleanup]
    late_bigs = [b for b in bodies if b["big"] and b["end"] >= waves[20] and b["zero"] is not None]
    late_smalls = [b for b in bodies if not b["big"] and b["end"] >= waves[20] and b["zero"] is not None]
    assert final and all(b["zero"] is None or b["zero"] <= b["end"] for b in bodies)
    assert (boss - cleanup == 16 + (waves[31] - cleanup) % 4)
    return dict(
        cohort=source, room=key, **{f"wave{wave}": waves[wave] for wave in range(20, 32)},
        cleanup=cleanup, boss=boss, postcap=waves[31] - waves[20], late=waves[31] - waves[28],
        clear=cleanup - waves[31], wait=boss - cleanup,
        bodies31=sum(b["born"] <= waves[31] < b["end"] for b in bodies),
        births_after31=sum(b["born"] > waves[31] for b in bodies),
        last_birth=max(b["born"] for b in bodies) - waves[31],
        final_includes_age52_small=int(any(not b["big"] and b["zero"] is None
                                           and b["end"] - b["born"] == 52 for b in final)),
        late_zero_bigs=len(late_bigs),
        late_big_plus5=sum(b["end"] - b["zero"] == 5 for b in late_bigs),
        late_zero_smalls=len(late_smalls),
        late_small_plus1=sum(b["end"] - b["zero"] == 1 for b in late_smalls),
        stat_profiles31=len(hp_samples),
        below_melee31=sum(a < 118 or s < 118 for a, s, r, m in hp_samples),
        below_ranged31=sum(r < 112 for a, s, r, m in hp_samples),
        below_magic31=sum(m < 112 for a, s, r, m in hp_samples),
    )


def read_human(source, raid, events):
    room = raid["tobRooms"]["nylocas"]
    uid = raid["uuid"]
    assert raid["scale"] == 2 and raid["mode"] == 11 and room["ticksLost"] == 0
    waves = {e["nyloWave"]["wave"]: e["tick"] for e in events if e["type"] == 120}
    assert len(waves) == 31
    cleanup, = [e["tick"] for e in events if e["type"] == 122]
    boss, = [e["tick"] for e in events if e["type"] == 123]
    assert [waves[20], waves[31], cleanup, boss] == [raid["splits"][str(i)] for i in (33, 36, 39, 42)]
    bodies = {n["roomId"]: dict(big=n["nylo"]["big"], born=n["spawnTick"], end=n["deathTick"], zero=None)
              for n in room["npcs"].values() if 8342 <= n["spawnNpcId"] <= 8353}
    assert len(bodies) == 206 and max(b["end"] for b in bodies.values()) == cleanup
    profiles = []
    for e in events:
        npc = e.get("npc", {})
        body = bodies.get(npc.get("roomId"))
        if body is not None and e["type"] == 7:
            maximum = 16 if body["big"] else 8
            assert (npc["hitpoints"] & 0xFFFF) == maximum
        if body is not None and e["type"] in (7, 8, 9) and npc["hitpoints"] >> 16 == 0:
            if body["zero"] is None or body["zero"] > e["tick"]:
                body["zero"] = e["tick"]
        if e["type"] == 4 and e["tick"] == waves[31]:
            player = e["player"]
            fields = ("attack", "strength", "ranged", "magic")
            if all(k in player for k in fields):
                profiles.append(tuple(player[k] >> 16 for k in fields))
    return summarize_room(source, uid, waves, cleanup, boss, bodies.values(), profiles)


def check_scythe_witnesses(uid, events):
    # Two independent duos at the same tiles. Both players' attack streams are visible.
    witnesses = {
        "a09fef0c-78ce-424f-bed3-01a676d18300": (251, 39876, 39693, 0),
        "c112f942-5558-4ed3-af57-2118458aea8a": (245, 46112, 45892, 8),
    }
    if uid not in witnesses:
        return
    tick, small, big, big_after = witnesses[uid]
    hp = {}
    shots = []
    for event in events:
        t = event["tick"]
        if event["type"] == 5 and tick - 7 <= t <= tick + 1:
            shots.append((t, event["attack"]["type"], event["attack"]["target"]["roomId"]))
        npc = event.get("npc", {})
        if npc.get("roomId") in (small, big) and t in (tick, tick + 1):
            hp[t, npc["roomId"]] = npc["hitpoints"] >> 16
    assert [s for s in shots if s[1] == 38] == [(tick, 38, small)]
    # Other launches are pipe, Eye or sulphur blades, directed at other NPCs.
    assert all(kind in (12, 104, 101) and target not in (small, big)
               for t, kind, target in shots if kind != 38)
    assert (hp[tick, small], hp[tick + 1, small]) == (8, 0)
    assert (hp[tick, big], hp[tick + 1, big]) == (16, big_after)


def native_rows(trials_file, f):
    trials = list(csv.DictReader(trials_file))
    assert len(trials) == 200
    assert all(t["status"] in ("completed", "death") for t in trials)
    assert all(t["ranger_food_remaining"] == t["mage_food_remaining"] == "5" for t in trials)
    results = []
    trial = None
    index = -1
    for line in f:
        fields = line.lstrip().rstrip("\r\n").split("\t")
        if fields[0] != "NYLO_TRACE" or fields[2] != "0":
            continue
        tick, wave = int(fields[1]), int(fields[3])
        if tick == 0:
            if trial is not None and trial["status"] == "completed":
                assert cleanup is not None
            index += 1
            trial = trials[index]
            assert int(trial["trial"]) == index and int(trial["seed"]) == 112829101 + index
            waves, bodies, active = {}, {}, set()
            cleanup = None
        waves.setdefault(wave, tick)
        present = set()
        for raw in filter(None, fields[11].split(";")):
            key, _, age, _, big, hp, *_ = raw.split(",")
            body = bodies.setdefault(key, dict(born=tick - int(age), big=big == "true", zero=None))
            assert body["born"] == tick - int(age)
            present.add(key)
            if hp == "0" and body["zero"] is None:
                body["zero"] = tick
        for key in active - present:
            bodies[key]["end"] = tick
        active = present
        if wave == 31 and not present and cleanup is None:
            cleanup = tick
            assert len(bodies) == 206
            if trial["status"] != "completed":
                continue
            result = summarize_room("native", trial["seed"], waves, cleanup, int(trial["ticks"]),
                                    bodies.values(), [])
            results.append(result)
    assert index + 1 == len(trials)
    assert len(results) == sum(t["status"] == "completed" for t in trials)
    print(f"Native attempts {len(trials)}, boss spawns {len(results)}, deaths {len(trials) - len(results)}")
    return results


def read_native(folder):
    if folder is not None:
        with (folder / "trials.csv").open() as trials, (folder / "server.log").open() as trace:
            return native_rows(trials, trace)
    with ZipFile(DATA / "native-verification.zip") as archive:
        with TextIOWrapper(archive.open("trials.csv")) as trials, TextIOWrapper(archive.open("server.log")) as trace:
            return native_rows(trials, trace)


def show(name, rows):
    print(f"\n{name} ({len(rows)} rooms)")
    for field in ("postcap", "late", "clear", "wait", "boss", "bodies31", "births_after31", "last_birth"):
        values = sorted(int(r[field]) for r in rows)
        print(f"  {field:16} mean {mean(values):6.2f} median {median(values):5g} "
              f"range {values[0]}..{values[-1]}")
    print("  rooms ending on an age-52 small", sum(int(r["final_includes_age52_small"]) for r in rows))
    print("  late big first-zero +5 / all", sum(int(r["late_big_plus5"]) for r in rows),
          sum(int(r["late_zero_bigs"]) for r in rows))
    print("  late small first-zero +1 / all", sum(int(r["late_small_plus1"]) for r in rows),
          sum(int(r["late_zero_smalls"]) for r in rows))
    print("  wave-31 stat profiles, below local melee/ranged/magic floors",
          *[sum(int(r[k]) for r in rows) for k in ("stat_profiles31", "below_melee31", "below_ranged31", "below_magic31")])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native", type=Path, help="Recalculate the saved native rows from this simulation directory")
    parser.add_argument("--csv", type=Path, help="Write all per-room results")
    args = parser.parse_args()
    rows = []
    for source, raid, events in human_rooms():
        rows.append(read_human(source, raid, events))
        check_scythe_witnesses(raid["uuid"], events)
    rows.extend(read_native(args.native))
    if args.csv:
        with args.csv.open("w", newline="") as out:
            writer = csv.DictWriter(out, rows[0].keys(), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
    for name in ("recent", "fast", "native"):
        show(name, [r for r in rows if r["cohort"] == name])
    show("native with same boss cutoff as fast", [r for r in rows if r["cohort"] == "native" and int(r["boss"]) <= 326])
    experienced = experienced_splits()
    print(f"\nExperienced pair histories ({len(experienced)} rooms, no room-time cutoff)")
    for field in ("postcap", "clear", "wait", "boss"):
        values = [r[field] for r in experienced.values()]
        print(f"  {field:16} mean {mean(values):6.2f} median {median(values):5g}")
    for row in rows:
        if row["room"] in experienced:
            assert all(older == row[field] for field, older in experienced[row["room"]].items())
