"""Reconstruct normal duo wave admissions, lane styles and Vasilias clocks.

Run from this directory with `python nylocas_duo_wave_checks.py`. The CSV used
below is the playable server's integration fixture. NylocasWavesTest checks the
Kotlin wave table and style at every age against the same CSV. Blert records
boss attack animations and estimates HP. Stall markers are recorder-inferred.
"""

import csv
import json
from bisect import bisect_right
from collections import Counter, defaultdict
from io import TextIOWrapper
from itertools import groupby
from statistics import median
from zipfile import ZipFile

from nylocas_duo_accuracy import CORPUS, DATA, human_rooms, read_archive


ROOT = CORPUS.parents[2]
FIXTURE = (
    ROOT / "upstream/rsmod/content/areas/dungeons/nylocas/src/integration"
    / "resources/nylocas-waves.csv"
)
STYLE_ID = {"Melee": 0, "Ranged": 1, "Magic": 2}
FLICKER_AGES = (5, 7, 26)


def recorded_rooms():
    seen = set()
    for cohort, raid, events in human_rooms():
        if raid["uuid"] not in seen:
            seen.add(raid["uuid"])
            yield cohort, raid, events
    for folder in (CORPUS, ROOT / "docs/nylo-pathing"):
        for row in json.loads((folder / "manifest.json").read_text())["recordings"]:
            if row["uuid"] in seen or row["scale"] != 2:
                continue
            seen.add(row["uuid"])
            yield "other", *(read_archive(folder, row["files"][kind]) for kind in ("raid", "events"))


def wave_fixture():
    delays, styles = {}, {}
    with FIXTURE.open(newline="") as file:
        for row in csv.DictReader(file):
            wave = int(row["wave"])
            delay = int(row["ticks_after_previous"])
            assert delays.setdefault(wave, delay) == delay
            stages = [STYLE_ID[row["initial_style"]]]
            for age in FLICKER_AGES:
                value = row[f"style_at_{age}"]
                stages.append(STYLE_ID[value] if value else stages[-1])
            key = wave, int(row["x"]), int(row["y"]), row["size"] == "Big", stages[0]
            assert key not in styles
            styles[key] = stages
    assert len(delays) == 31 and len(styles) == 120
    return delays, styles


def regular(event):
    return 8342 <= event.get("npc", {}).get("id", -1) <= 8353


def boss(event):
    return 8354 <= event.get("npc", {}).get("id", -1) <= 8357


def verify_lanes(events, styles, waves, counts, age_26_rows):
    lanes = {}
    seen = set()
    for event in events:
        if event["type"] not in (7, 8) or not regular(event):
            continue
        npc = event["npc"]
        rid, tick = npc["roomId"], event["tick"]
        actual_style = (npc["id"] - 8342) % 3
        if event["type"] == 7 and npc["nylo"]["spawnType"] in (1, 2, 3):
            wave = npc["nylo"]["wave"]
            key = wave, event["xCoord"], event["yCoord"], npc["nylo"]["big"], actual_style
            assert key in styles and key not in seen and tick == waves[wave]
            seen.add(key)
            lanes[rid] = tick, key
            counts["lane births"] += 1
        if rid in lanes and npc["hitpoints"] >> 16 > 0:
            born, key = lanes[rid]
            age = tick - born
            assert actual_style == styles[key][bisect_right(FLICKER_AGES, age)], (rid, age, key)
            counts["positive-HP lane snapshots matching style"] += 1
            if age == 26:
                age_26_rows.add(key)
    assert seen == styles.keys()


def verify_checks(by_type, delays, waves, counts, cohort_waves):
    births = Counter(e["tick"] for e in by_type[7] if regular(e))
    removals = Counter(e["tick"] for e in by_type[9] if regular(e))
    lanes = Counter(e["tick"] for e in by_type[7] if regular(e) and e["npc"]["nylo"]["spawnType"] in (1, 2, 3))
    assert sum(births.values()) == sum(removals.values()) == 206
    stall_ticks = {e["tick"] for e in by_type[121]}
    assert len(stall_ticks) == len(by_type[121])
    assert len(waves) == len(by_type[120]) == 31
    for wave in range(1, 32):
        tick = waves[wave]
        retry_count = 0
        if wave != 1:
            first_due = waves[wave - 1] + delays[wave]
            assert tick >= first_due and (tick - first_due) % 4 == 0
            retries = set(range(first_due, tick, 4))
            assert retries.issubset(stall_ticks)
            stall_ticks -= retries
            retry_count = len(retries)
            counts["matching adjacent wave intervals"] += 1
        cohort_waves[wave].append((tick, retry_count))
    assert not stall_ticks

    population = 0
    check_by_tick = {e["tick"]: e for e in by_type[120] + by_type[121]}
    assert len(check_by_tick) == len(by_type[120]) + len(by_type[121])
    for tick in sorted(births.keys() | removals.keys() | check_by_tick.keys()):
        previous = population
        population += births[tick] - removals[tick]
        if tick not in check_by_tick:
            continue
        check = check_by_tick[tick]
        admitted = check["type"] == 120
        incoming = check["nyloWave"]["wave"] + (0 if admitted else 1)
        cap = 12 if incoming <= 20 else 24
        pre_lane = population - lanes[tick]
        assert check["nyloWave"]["nylosAlive"] == population
        assert admitted == (pre_lane < cap)
        counts["successful admissions" if admitted else "stalled checks"] += 1
        counts["successful post-spawn overshoots"] += admitted and population > cap
        counts["incorrect predictions using previous tick"] += admitted != (previous < cap)
        without_splits = pre_lane - (births[tick] - lanes[tick])
        counts["incorrect predictions ignoring same-tick splits"] += admitted != (without_splits < cap)
    assert population == 0
    return max(removals)


def cardinal_neighbors(boss_tile, players):
    if boss_tile is None or len(players) != 2:
        return False
    x, y = boss_tile
    return all(
        (px in (x - 1, x + 4) and y <= py <= y + 3)
        or (py in (y - 1, y + 4) and x <= px <= x + 3)
        for px, py in players.values()
    )


def verify_boss(raid, events, by_type, waves, last_body, counts, distributions):
    cleanup, = (e["tick"] for e in by_type[122])
    drop, = (e["tick"] for e in by_type[123])
    assert last_body == cleanup
    assert drop == cleanup + 16 + (waves[1] - cleanup) % 4
    distributions["cleanup to drop"][drop - cleanup] += 1

    samples = [e for e in events if e["type"] in (7, 8) and boss(e)]
    changes = [next(group) for _, group in groupby(samples, lambda e: e["npc"]["id"])]
    assert [(e["tick"] - drop, e["npc"]["id"]) for e in changes[:2]] == [(0, 8354), (2, 8355)]
    assert changes[2]["tick"] == drop + 11
    despawn, = (e["tick"] for e in by_type[9] if boss(e))
    finish = raid["splits"]["30"]
    assert finish == despawn + (waves[1] - despawn) % 4
    distributions["boss despawn to room completion"][finish - despawn] += 1
    boss_tiles = {e["tick"]: (e["xCoord"], e["yCoord"]) for e in samples}
    player_tiles = defaultdict(dict)
    for e in by_type[4]:
        player_tiles[e["tick"]][e["player"]["name"]] = (e["xCoord"], e["yCoord"])
    attacks = [e["tick"] for e in by_type[10] if boss(e)]
    for first, following in zip(changes[2:], changes[3:]):
        start, end = first["tick"], following["tick"]
        assert end - start == 10
        counts["complete subsequent boss form intervals"] += 1
        in_phase = [t for t in attacks if start <= t < end]
        if first["npc"]["id"] == 8355 or not in_phase:
            continue
        tiles = boss_tiles[start], player_tiles[start]
        if not cardinal_neighbors(*tiles):
            continue
        if all((boss_tiles.get(t), player_tiles[t]) == tiles for t in range(start, in_phase[0] + 1)):
            distributions["static cardinal magic/range first attack offset"][in_phase[0] - start] += 1


def verify_native(delays, styles):
    """Replay each post-wave-1 decision against native NPCs visible on its due tick."""
    lane_sizes = Counter(key[0] for key in styles)
    counts = Counter()
    with ZipFile(DATA / "native-verification.zip") as archive:
        with TextIOWrapper(archive.open("trials.csv")) as outcomes:
            trials = iter(csv.DictReader(outcomes))
            with TextIOWrapper(archive.open("server.log")) as trace:
                for line in trace:
                    fields = line.rstrip("\n").split("\t")
                    tick, wave = int(fields[1]), int(fields[3])
                    if tick == 0:
                        completed = next(trials)["status"] == "completed"
                        previous_wave, due = 0, None
                    if not completed:
                        continue
                    if 0 < previous_wave < 31:
                        if tick == due:
                            incoming = previous_wave + 1
                            admitted = wave == incoming
                            assert admitted or wave == previous_wave
                            bodies = fields[11].count(";") + 1 if fields[11] else 0
                            before_lanes = bodies - (lane_sizes[incoming] if admitted else 0)
                            assert admitted == (before_lanes < (12 if incoming <= 20 else 24))
                            counts["admissions" if admitted else "stalls"] += 1
                            if not admitted:
                                due += 4
                        else:
                            assert previous_wave == wave
                    if wave != previous_wave and wave < 31:
                        due = tick + delays[wave + 1]
                    previous_wave = wave
            assert next(trials, None) is None
    return counts


def analyze():
    delays, styles = wave_fixture()
    counts = Counter()
    distributions = defaultdict(Counter)
    cohorts = defaultdict(lambda: defaultdict(list))
    age_26_rows = set()
    for cohort, raid, events in recorded_rooms():
        assert raid["mode"] == 11 and raid["scale"] == 2 and not raid["tobRooms"]["nylocas"]["ticksLost"]
        by_type = defaultdict(list)
        for event in events:
            by_type[event["type"]].append(event)
        waves = {e["nyloWave"]["wave"]: e["tick"] for e in by_type[120]}
        try:
            verify_lanes(events, styles, waves, counts, age_26_rows)
            last = verify_checks(by_type, delays, waves, counts, cohorts[cohort])
            verify_boss(raid, events, by_type, waves, last, counts, distributions)
        except (AssertionError, KeyError, ValueError) as error:
            raise ValueError(f"Replay check failed for {raid['uuid']}: {error}") from error
        counts["rooms"] += 1
        distributions["wave 1"][waves[1]] += 1
        distributions["rooms per cohort"][cohort] += 1
    counts["spawn identities observed alive at age 26"] = len(age_26_rows)
    return delays, counts, distributions, cohorts, verify_native(delays, styles)


if __name__ == "__main__":
    delays, counts, distributions, cohorts, native = analyze()
    print(json.dumps({"counts": counts, "distributions": distributions, "native after wave 1": native}, indent=2, sort_keys=True))
    print("\nwave,incoming_gap,earliest_tick,fast_median,recent_median,fast_stalls,recent_stalls")
    floor = 0
    for wave in range(1, 32):
        floor += delays[wave]
        fast_ticks, fast_stalls = zip(*cohorts["fast"][wave])
        recent_ticks, recent_stalls = zip(*cohorts["recent"][wave])
        print(f"{wave},{delays[wave]},{floor},{median(fast_ticks):g},{median(recent_ticks):g},"
              f"{sum(fast_stalls)},{sum(recent_stalls)}")
