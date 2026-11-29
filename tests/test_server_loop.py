import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time
import unittest


class ServerLoopTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.starts = self.root / "starts"
        self.log = self.root / "output"

    def launch(self, body):
        server = self.root / "server.py"
        server.write_text(
            "from pathlib import Path\nimport os, signal, time\n"
            f"with Path({str(self.starts)!r}).open('a') as f: f.write(str(os.getpid()) + '\\n')\n"
            + body
        )
        command = [sys.executable, str(server)]
        code = (
            "from tools.server_loop import run_server; "
            f"run_server({command!r}, {str(self.root)!r}, restart_delay=0.2)"
        )
        with self.log.open("w") as output:
            self.process = subprocess.Popen(
                [sys.executable, "-c", code], stdout=output, stderr=output,
                cwd=Path(__file__).resolve().parents[1], start_new_session=True,
            )
        self.addCleanup(self.stop)

    def stop(self):
        if self.process.poll() is None:
            self.process.send_signal(signal.SIGTERM)
            try:
                self.process.wait(timeout=15)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait()

    def wait_for(self, predicate):
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline:
            if predicate():
                return
            time.sleep(0.02)
        self.fail(self.log.read_text())

    def start_count(self):
        return len(self.starts.read_text().splitlines()) if self.starts.exists() else 0

    def test_restarts_after_error_and_clean_exit(self):
        for status in (1, 0):
            with self.subTest(status=status):
                self.starts.unlink(missing_ok=True)
                self.launch(f"raise SystemExit({status})\n")
                self.wait_for(lambda: self.start_count() >= 2)
                self.stop()
                self.assertIn(f"exited with status {status}", self.log.read_text())

    def test_single_interrupt_restarts_and_double_interrupt_stops(self):
        self.launch("signal.signal(signal.SIGINT, lambda *args: exit(0))\ntime.sleep(60)\n")
        self.wait_for(lambda: self.start_count() == 1)
        self.process.send_signal(signal.SIGINT)
        self.wait_for(lambda: self.start_count() >= 2)
        # Let the first interrupt's three-second confirmation window expire.
        time.sleep(3.1)
        self.process.send_signal(signal.SIGINT)
        self.wait_for(lambda: self.log.read_text().count("Press Ctrl+C again") == 2)
        self.process.send_signal(signal.SIGINT)
        self.assertEqual(0, self.process.wait(timeout=15))
        self.assertIn("Stopping server loop.", self.log.read_text())

    def test_second_interrupt_terminates_a_server_that_ignores_the_first(self):
        self.launch("signal.signal(signal.SIGINT, signal.SIG_IGN)\ntime.sleep(60)\n")
        self.wait_for(lambda: self.start_count() == 1)
        pid = int(self.starts.read_text().strip())
        self.process.send_signal(signal.SIGINT)
        self.wait_for(lambda: "Press Ctrl+C again" in self.log.read_text())
        self.process.send_signal(signal.SIGINT)
        self.assertEqual(0, self.process.wait(timeout=15))
        with self.assertRaises(ProcessLookupError):
            os.kill(pid, 0)
        self.assertEqual(1, self.start_count())
