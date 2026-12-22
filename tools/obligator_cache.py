"""One-off, stopped-server Obligator cache preparation. POSIX/Linux; no Python dependencies."""

import argparse
import contextlib
import errno
import fcntl
import hashlib
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ("obligator-233", "game", "enriched", "js5")
STATE = ".obligator-prepared.json"
JOURNAL = ".obligator-transaction.json"
BACKUPS = ".obligator-backups"
MARKER = ".obligator-visuals-v1"
ITEM_MARKER = ".item-assets-v1"
ITEM_VERSION = "rev233/item-assets-v1\n"
INIT = """gradle.projectsEvaluated {
    def main = rootProject
    if (main.tasks.findByName('prepareObligatorAssets') == null) return
    ['prepareObligatorAssets','packCache'].each { name ->
        main.tasks.named(name, JavaExec).configure { workingDir System.getenv('OBLIGATOR_STAGE') }
    }
}
"""


def save(path, obj):
    tmp = path.with_name(path.name + ".tmp")
    with tmp.open("w") as f:
        json.dump(obj, f, sort_keys=True)
        f.flush()
        os.fsync(f.fileno())
    tmp.replace(path)


def load(path):
    return json.loads(path.read_text())


def add_file(h, label, path):
    if not path.is_file() or path.is_symlink():
        raise ValueError(f"Expected a regular file: {path}")
    h.update(str(label).encode() + b"\0" + str(path.stat().st_size).encode() + b"\0")
    with path.open("rb") as f:
        while block := f.read(1024 * 1024):
            h.update(block)


def disk(h, label, path):
    for required in ("main_file_cache.dat2", "main_file_cache.idx255"):
        if not (path / required).is_file() or (path / required).stat().st_size == 0:
            raise ValueError(f"Missing cache data: {path / required}")
    for p in sorted(path.glob("main_file_cache.*")):
        add_file(h, label + "/" + p.name, p)


def inputs(source, root, server, full=False):
    h = hashlib.sha256(b"localscape-item-assets-v1\0" if full else b"localscape-obligator-oneoff-v1\0")
    if (source / "main_file_cache.dat2").exists():
        disk(h, "donor", source)
    else:
        files = sorted(source.glob("*/*/*.bin"))
        if not files:
            raise ValueError("Supply a disk cache or a nonempty loose visual pack (archive/group/file.bin).")
        for p in files:
            if not p.resolve().is_relative_to(source):
                raise ValueError("Loose input escapes the supplied directory.")
            add_file(h, "donor/" + p.relative_to(source).as_posix(), p)
    disk(h, "vanilla", root / "vanilla")
    for p in sorted((server / ".data/symbols").glob("*.sym")):
        add_file(h, "symbols/" + p.name, p)
    # No keys are exposed; this is only a cache invalidation fingerprint.
    add_file(h, "xteas.json", root / "xteas.json")
    rev = subprocess.check_output(["git", "-C", str(server), "rev-parse", "HEAD"], text=True)
    h.update(rev.strip().encode())
    return h.hexdigest()


def outputs(root, full=False):
    h = hashlib.sha256()
    if (root / OUTPUT[0] / MARKER).read_text() != "rev233/obligator-v1\n":
        raise ValueError("Unverified overlay marker.")
    if full and (root / OUTPUT[0] / ITEM_MARKER).read_text() != ITEM_VERSION:
        raise ValueError("Unverified item asset marker.")
    for name in OUTPUT:
        disk(h, name, root / name)
    return h.hexdigest()


def running(server):
    # Also catch same-checkout startup and the restarting Linux watchdog before they bind.
    for entry in Path("/proc").glob("[0-9]*"):
        try:
            cwd = (entry / "cwd").resolve(strict=True)
            if cwd not in (server, server.parent.parent) and not cwd.is_relative_to(server):
                continue
            args = (entry / "cmdline").read_bytes().decode(errors="replace").split("\0")
        except (OSError, RuntimeError):
            continue
        if (any(Path(a).name == "server_loop.py" for a in args) or
                any(a == "org.rsmod.server.app.GameServerKt" for a in args) or
                ("server" in args and any(Path(a).name == "dev" for a in args)) or
                (any(a in ("run", ":run", ":server:app:run") for a in args)
                 and any("gradle" in Path(a).name.lower() for a in args))):
            raise ValueError("LocalScape server/auto-restart process is running; stop it first.")


@contextlib.contextmanager
def exclusive(root, port):
    # Directory fd flock does not create a file (including during --dry-run).
    fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY)
    with contextlib.ExitStack() as stack:
        stack.callback(os.close, fd)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise ValueError("Another cache operation is already running.") from None
        for family, addr in [(socket.AF_INET, "0.0.0.0"), (socket.AF_INET6, "::")]:
            try:
                s = stack.enter_context(socket.socket(family))
                if family == socket.AF_INET6:
                    s.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 1)
                s.bind((addr, port))  # Reserve the port without accepting any connections.
            except OSError as e:
                if family == socket.AF_INET6 and e.errno in (errno.EAFNOSUPPORT, errno.EADDRNOTAVAIL):
                    continue
                raise ValueError(f"Cannot reserve game port {port}; stop the server/port owner first ({e}).") from None
        yield


def build(server, work, source, full=False):
    cache = work / ".data/cache"
    cache.mkdir(parents=True)
    live = server / ".data/cache"
    (cache / "vanilla").symlink_to((live / "vanilla").resolve(), target_is_directory=True)
    (cache / "xteas.json").symlink_to((live / "xteas.json").resolve())
    shutil.copytree(server / ".data/symbols", work / ".data/symbols")
    init = work / "prepare.gradle"
    task, prop = ("prepareItemAssets", "itemAssetSource") if full else ("prepareObligatorAssets", "obligatorSource")
    init.write_text(INIT.replace("prepareObligatorAssets", task))
    env = dict(os.environ, OBLIGATOR_STAGE=str(work))
    if not env.get("JAVA_HOME") and env.get("JAVA21_HOME"):
        env["JAVA_HOME"] = env["JAVA21_HOME"]
    shared_cache = server.parent.parent / ".state/gradle"
    if shared_cache.is_dir():
        env.setdefault("GRADLE_USER_HOME", str(shared_cache))
    command = ["bash", "gradlew"]
    if home := env.get("LOCALSCAPE_GRADLE_HOME"):
        # Optional preinstalled distribution on offline hosts; never silently use a different Gradle.
        executable = str(Path(home).resolve() / "bin/gradle")
        props = (server / "gradle/wrapper/gradle-wrapper.properties").read_text()
        pin = re.search(r"gradle-([0-9.]+)-(?:bin|all)\.zip", props)
        version = subprocess.check_output([executable, "--version"], text=True, env=env)
        if not pin or not re.search(r"(?m)^Gradle " + re.escape(pin[1]) + r"\s*$", version):
            raise ValueError("LOCALSCAPE_GRADLE_HOME must match the project's pinned Gradle version.")
        command = [executable]
    subprocess.run([*command, "--no-daemon", "--console=plain", "--max-workers=1",
                    "-I", str(init), task, "-P" + prop + "=" + str(source),
                    "packCache"], cwd=server, env=env, check=True)


def backup_dir(root, token):
    if len(token) != 32 or any(c not in "0123456789abcdef" for c in token):
        raise ValueError("Invalid recorded backup id; no files moved.")
    base = root / BACKUPS
    folder = base / token
    if base.is_symlink() or folder.is_symlink():
        raise ValueError("Refusing a symlinked backup path.")
    return folder


def restore(root, token):
    folder = backup_dir(root, token)
    old = load(folder / "manifest.json")["previous"]
    if not isinstance(old, list) or set(old) - {*OUTPUT, STATE}:
        raise ValueError("Invalid backup manifest; no files moved.")
    save(root / JOURNAL, {"backup": token})
    displaced = folder / "replaced"
    displaced.mkdir(exist_ok=True)
    for name in (*OUTPUT, STATE):
        before, now = folder / name, root / name
        if before.exists() or name not in old:
            if now.exists():
                now.rename(displaced / name)
            if before.exists():
                before.rename(now)
    (root / JOURNAL).unlink()


def publish(root, ready, fingerprint, out_hash):
    token = uuid.uuid4().hex
    folder = backup_dir(root, token)
    folder.mkdir(parents=True)
    names = (*OUTPUT, STATE)
    save(folder / "manifest.json", {"previous": [n for n in names if (root / n).exists()]})
    save(ready / STATE, {"input": fingerprint, "output": out_hash, "backup": token})
    save(root / JOURNAL, {"backup": token})
    try:
        for n in names:
            if (root / n).exists():
                (root / n).rename(folder / n)
            (ready / n).rename(root / n)
    except BaseException:
        restore(root, token)
        raise
    (root / JOURNAL).unlink()


def prepare(server, source, port, dry=False, force=False, rollback=False, builder=None, full=False):
    root = (server / ".data/cache").resolve(strict=True)
    if not 1 <= port <= 65535:
        raise ValueError("Game port must be 1–65535.")
    if any((root / n).is_symlink() for n in (*OUTPUT, STATE, JOURNAL)):
        raise ValueError("Managed output is symlinked; no changes made.")
    running(server)
    with exclusive(root, port):
        if rollback:
            meta = root / JOURNAL if (root / JOURNAL).exists() else root / STATE
            if not meta.is_file():
                raise ValueError("No recorded installation or interrupted transaction to roll back.")
            token = load(meta)["backup"]
            backup_dir(root, token)
            if not dry:
                restore(root, token)
            return "Would restore prior caches." if dry else "Restored prior caches. No server was started."
        if (root / JOURNAL).exists():
            raise ValueError("Interrupted cache transaction. Stop the server and run --rollback first.")
        if not source or not source.is_dir():
            raise ValueError("Supply an existing local donor cache or visual pack directory.")
        source = source.resolve()
        if not full and (root / OUTPUT[0] / ITEM_MARKER).exists() and not force:
            raise ValueError("Combined item assets already installed. Use prepare-item-cache, --rollback, or --force for a deliberate downgrade.")
        fingerprint = inputs(source, root, server, full=full)
        if not force and (root / STATE).is_file():
            previous = load(root / STATE)
            if previous.get("input") == fingerprint:
                try:
                    valid = outputs(root, full=full) == previous.get("output")
                except (OSError, ValueError):
                    valid = False
                if valid:
                    return "Already prepared and verified. No Gradle tasks ran."
        if dry:
            return "Would import, run packCache in staging, and install four verified caches. No changes made."
        with tempfile.TemporaryDirectory(prefix=".obligator-work-", dir=root) as temp:
            work = Path(temp)
            if builder is None:
                build(server, work, source, full=full)
            else:
                builder(server, work, source)
            ready = work / ".data/cache"
            verified = outputs(ready, full=full)
            running(server)
            publish(root, ready, fingerprint, verified)
        return ("Prepared item caches." if full else "Prepared Obligator caches.") + " Previous caches backed up; start the server normally."


def main(argv=None, *, full=False):
    p = argparse.ArgumentParser(description="One-off item cache preparation; never starts or deploys a server.")
    p.add_argument("source", nargs="?", type=Path, help="extracted compatible donor cache or loose art pack")
    p.add_argument("--dry-run", action="store_true", help="check inputs and report the plan without writing")
    group = p.add_mutually_exclusive_group()
    group.add_argument("--force", action="store_true", help="rebuild even if input/output checksums match")
    group.add_argument("--rollback", action="store_true", help="restore the previous caches or recover an interrupted promotion")
    p.add_argument("--port", type=int, help="actual server port if it differs from project.json")
    args = p.parse_args(argv)
    if (args.rollback and args.source) or (not args.rollback and not args.source):
        p.error("provide a source directory, or use --rollback without a source")
    try:
        cfg = load(ROOT / "project.json")
        if cfg["revision"] != 233:
            raise ValueError("Only revision 233 is supported.")
        server = (ROOT / "upstream/rsmod").resolve(strict=True)
        port = args.port if args.port is not None else cfg["game_port"]
        print(prepare(server, args.source, port, args.dry_run, args.force, args.rollback, full=full))
        return 0
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as e:
        print(f"Cannot prepare cache: {e}", file=sys.stderr)
        return 1
