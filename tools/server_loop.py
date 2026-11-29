"""Restart the tmux game server, with two Ctrl+C presses within three seconds to stop."""

import os
from pathlib import Path
import signal
import subprocess
import time


def run_server(command, cwd, restart_delay=3):
    child = None
    stopping = False
    last_interrupt = float("-inf")
    shutdown_deadline = None

    def signal_child(signum):
        if child is not None:
            try:
                os.killpg(child.pid, signum)
            except ProcessLookupError:
                pass

    def interrupt(signum, frame):
        nonlocal stopping, last_interrupt, shutdown_deadline
        now = time.monotonic()
        stopping = stopping or signum == signal.SIGTERM or now - last_interrupt <= 3
        last_interrupt = now
        if stopping:
            print("Stopping server loop.", flush=True)
            signal_child(signal.SIGTERM)
        else:
            print("Restarting server. Press Ctrl+C again within 3 seconds to stop.", flush=True)
            signal_child(signal.SIGINT)
        shutdown_deadline = now + 10

    old_handlers = {s: signal.signal(s, interrupt) for s in (signal.SIGINT, signal.SIGTERM)}
    try:
        while not stopping:
            print("Starting game server. Press Ctrl+C twice within 3 seconds to stop.", flush=True)
            try:
                child = subprocess.Popen(command, cwd=cwd, start_new_session=True)
            except OSError as error:
                print(f"Could not start game server. {error}", flush=True)
            else:
                while child.poll() is None:
                    if shutdown_deadline is not None and time.monotonic() >= shutdown_deadline:
                        signal_child(signal.SIGKILL)
                    time.sleep(0.1)
                print(f"Game server exited with status {child.returncode}.", flush=True)
                # The launcher can exit before Gradle and the JVM. Reap its process
                # group before allowing another server to bind the same ports.
                signal_child(signal.SIGTERM)
                deadline = time.monotonic() + 10
                while time.monotonic() < deadline:
                    try:
                        os.killpg(child.pid, 0)
                    except ProcessLookupError:
                        break
                    time.sleep(0.1)
                signal_child(signal.SIGKILL)
                child = None
            shutdown_deadline = None
            if not stopping:
                print(f"Restarting game server in {restart_delay} seconds.", flush=True)
                deadline = time.monotonic() + restart_delay
                while not stopping and time.monotonic() < deadline:
                    time.sleep(0.1)
    finally:
        signal_child(signal.SIGTERM)
        for signum, handler in old_handlers.items():
            signal.signal(signum, handler)


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    run_server([str(root / "dev"), "server"], root)
