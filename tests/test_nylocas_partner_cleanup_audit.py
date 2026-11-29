import tempfile
import unittest
from pathlib import Path

from tools.research.nylocas_partner_cleanup_audit import audit


class PartnerCleanupAuditTest(unittest.TestCase):
    def test_late_split_restarts_the_tail_and_lethal_flights_are_covered(self):
        log = ["NYLO_PLAYERS\t0"]

        def frame(tick, wave, crabs, attacks=()):
            raw = []
            for key, born, style, y, pending in crabs:
                log.append(f"NYLO_FORECAST\t{tick}\t{key}\t8\t{pending}")
                raw.append(f"{key},{wave},{tick-born},{style},false,8,3295,{y},0,0,false")
            for role, key, rule in attacks:
                log.append(f"NYLO_PRIMARY\t{tick}\t{role}\t{key}\t1\t{key}\t{rule}")
            for role in (0, 1):
                log.append(f"NYLO_TRACE\t{tick}\t{role}\t{wave}\ttrue\tfalse\t0\t0\t-1\tnull\tplan\t" + ";".join(raw))

        frame(100, 29, [])
        old = (1, 100, "RANGE", 4248, 0)
        red = (2, 101, "MELEE", 4248, 0)
        covered = (3, 102, "MELEE", 4248, 8)
        blue = (4, 105, "MAGIC", 4249, 0)
        frame(110, 31, [old, red, covered, (5, 102, "MELEE", 4249, 0)])
        frame(111, 31, [old, red, covered, blue], [(0, 4, "null"), (1, 4, "East magic 31")])
        frame(112, 31, [old, red, covered])
        frame(113, 31, [old])
        with tempfile.TemporaryDirectory() as tmp:
            run = Path(tmp)
            (run / "server.log").write_text("\n".join(log))
            (run / "trials.csv").write_text("seed,status,ticks,stalls_by_last_spawned_wave\n1,completed,120,"
                                            + ";".join(["0"] * 31) + "\n")
            row, = audit(run)
        self.assertEqual((2, 1), (row["melee_only_tail"], row["uncovered_melee_tail"]))
        self.assertEqual(3, row["fresh_clear_ticks"])
        self.assertEqual(1, row["ranger_north_magic"])
        self.assertEqual(0, row["mage_north_magic"])
