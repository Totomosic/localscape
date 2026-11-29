#!/usr/bin/env python3
"""Measure the wave-31 melee tail and shared magic attacks from native duo traces."""

import argparse
import csv
from pathlib import Path


def audit(directory):
    with (directory / "trials.csv").open() as source:
        trials = list(csv.DictReader(source))
    results = []
    with (directory / "server.log").open() as source:
        for line in source:
            fields = line.lstrip().rstrip("\r\n").split("\t")
            if fields[0] == "NYLO_PLAYERS" and fields[1] == "0":
                trial = trials[len(results)]
                row = dict(seed=trial["seed"], status=trial["status"], boss_ticks=int(trial["ticks"]),
                           wave19_stalls=int(trial["stalls_by_last_spawned_wave"].split(";")[19]),
                           wave31_tick=None, fresh_clear_ticks=0, melee_only_tail=0, uncovered_melee_tail=0,
                           ranger_north_magic=0, ranger_south_magic=0,
                           mage_north_magic=0, mage_south_magic=0)
                results.append(row)
                spawns, launches, pending = {}, {}, {}
            elif fields[0] == "NYLO_FORECAST":
                tick, key, _, damage = map(int, fields[1:5])
                pending[tick, key] = damage
            elif fields[0] == "NYLO_PRIMARY":
                tick, role, target = map(int, fields[1:4])
                launches[tick, role] = target, fields[6]
            elif fields[0] == "NYLO_TRACE":
                tick, role, wave = map(int, fields[1:4])
                spawns.setdefault(wave, tick)
                if wave != 31:
                    continue
                row["wave31_tick"] = spawns[31]
                cutoff = spawns[29]
                launch = launches.get((tick, role))
                fresh_count = 0
                has_other_style = False
                uncovered = 0
                for raw in filter(None, fields[11].split(";")):
                    key, _, age, style, _, hp, _, y, _, _, dying = raw.split(",")
                    if tick - int(age) <= cutoff:
                        continue
                    if role == 0 and int(hp) > 0 and dying == "false":
                        fresh_count += 1
                        has_other_style |= style != "MELEE"
                        uncovered += int(hp) > pending[tick, int(key)]
                    if launch == (int(key), "null") and style == "MAGIC":
                        name = ("ranger", "mage")[role]
                        side = "north" if int(y) >= 4249 else "south"
                        row[f"{name}_{side}_magic"] += 1
                if role == 0 and fresh_count:
                    row["fresh_clear_ticks"] = tick + 1 - spawns[31]
                    # Only the uninterrupted melee-only tail after the final other style counts.
                    if has_other_style:
                        row["melee_only_tail"] = 0
                        row["uncovered_melee_tail"] = 0
                    else:
                        row["melee_only_tail"] = max(row["melee_only_tail"], fresh_count)
                        row["uncovered_melee_tail"] = max(row["uncovered_melee_tail"], uncovered)
    if len(trials) != len(results) or not results:
        raise ValueError("Native trace and trial CSV have different or missing room coverage")
    if any(row["wave31_tick"] is None and row["status"] == "completed" for row in results):
        raise ValueError("Completed room has no wave-31 observation")
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    rows = audit(args.directory)
    with (args.directory / "partner-cleanup.csv").open("w", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
