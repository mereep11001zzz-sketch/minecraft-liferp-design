"""Disposable installed NeoForge server used by the Linux distribution-JAR smoke test."""

import contextlib
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import signal
import subprocess
import threading
import time
from urllib.request import urlopen

NEOFORGE = "26.1.2.130"
INSTALLER = f"neoforge-{NEOFORGE}-installer.jar"
URL = f"https://maven.neoforged.net/releases/net/neoforged/neoforge/{NEOFORGE}/{INSTALLER}"


class EulaPending(RuntimeError):
    """The caller has not supplied explicit EULA acceptance."""


def digest(path, algorithm="sha256"):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, algorithm).hexdigest()


def prepare(root: Path, jar: Path, evidence: Path, *, eula_accepted: bool,
            port: int = 25565):
    """Create an entirely new server. The caller owns the disposable root."""
    if eula_accepted is not True:
        raise EulaPending("Server pending: explicit acceptance of https://aka.ms/MinecraftEULA is required.")
    if not 1 <= port <= 65535:
        raise ValueError("Invalid server port")
    server_dir = Path(root).resolve() / "server"
    server_dir.mkdir(parents=True, exist_ok=False)
    evidence = Path(evidence).resolve()
    evidence.mkdir(parents=True, exist_ok=True)

    installer = server_dir / INSTALLER
    with urlopen(URL, timeout=120) as response, installer.open("xb") as dest:
        shutil.copyfileobj(response, dest)
    with urlopen(URL + ".sha1", timeout=30) as response:
        published_sha1 = response.read(256).decode("ascii").split()[0].lower()
    if not re.fullmatch(r"[a-f0-9]{40}", published_sha1) or digest(installer, "sha1") != published_sha1:
        raise RuntimeError("NeoForge installer checksum mismatch")
    with (evidence / "server-install.log").open("x") as log:
        subprocess.run(["java", "-jar", installer.name, "--installServer"], cwd=server_dir,
                       stdout=log, stderr=subprocess.STDOUT, check=True, timeout=900)

    mods = server_dir / "mods"
    mods.mkdir(exist_ok=True)
    if list(mods.iterdir()):
        raise RuntimeError("Expected an empty mods directory")
    jar = Path(jar).resolve(strict=True)
    installed = mods / jar.name
    shutil.copyfile(jar, installed)
    built_hash = digest(jar)
    installed_hash = digest(installed)
    if built_hash != installed_hash:
        raise RuntimeError("Installed JAR differs from the build output")
    properties = (
        f"server-ip=127.0.0.1\nserver-port={port}\nonline-mode=false\n"
        "enforce-secure-profile=false\nlevel-name=foundation-test\nlevel-seed=26012\n"
        "view-distance=4\nsimulation-distance=3\nspawn-protection=0\n"
        "enable-query=false\nenable-rcon=false\nmax-players=1\npause-when-empty-seconds=0\n"
    )
    (server_dir / "server.properties").write_text(properties, encoding="ascii")
    (server_dir / "eula.txt").write_text("eula=true\n", encoding="ascii")
    (server_dir / "user_jvm_args.txt").write_text("-Xms256m\n-Xmx1536m\n", encoding="ascii")
    (evidence / "server-artifact.json").write_text(json.dumps({
        "minecraft": "26.1.2", "neoforge": NEOFORGE, "installer_url": URL,
        "installer_sha256": digest(installer), "installed_mod": installed.name,
        "built_sha256": built_hash, "installed_sha256": installed_hash,
        "world": "foundation-test", "listen": f"127.0.0.1:{port}"
    }, indent=2) + "\n", encoding="utf-8")
    return DedicatedServer(server_dir, evidence, port)


class DedicatedServer:
    def __init__(self, directory, evidence, port):
        self.directory = directory
        self.evidence = evidence
        self.port = port
        self.generation = 0
        self.marker = secrets.randbelow(99_999_999) + 1
        self.condition = threading.Condition()
        self.lines = []
        self.process = None

    def mark(self):
        with self.condition:
            return len(self.lines)

    def command(self, text):
        if "\n" in text or "\r" in text:
            raise ValueError("Pass one server command at a time")
        self.process.stdin.write(text + "\n")
        self.process.stdin.flush()

    def wait(self, pattern, *, after=0, timeout=120):
        """Wait for a regex in this run's console output, including lines already read."""
        regex = re.compile(pattern)
        deadline = time.monotonic() + timeout
        with self.condition:
            while True:
                for line in self.lines[after:]:
                    if regex.search(line):
                        return line
                after = len(self.lines)
                if self.process.poll() is not None:
                    raise RuntimeError(f"Server exited while waiting for {pattern!r} (see server-{self.generation}.log)")
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise TimeoutError(f"Timed out waiting for {pattern!r} (see server-{self.generation}.log)")
                self.condition.wait(min(remaining, 1))

    def _read_console(self, output):
        for line in self.process.stdout:
            output.write(line)
            output.flush()
            with self.condition:
                self.lines.append(line.rstrip())
                self.condition.notify_all()

    @contextlib.contextmanager
    def running(self):
        """Start the installed server and stop it cleanly before another generation."""
        if self.process is not None:
            raise RuntimeError("The server is already running")
        self.generation += 1
        self.lines.clear()
        with (self.evidence / f"server-{self.generation}.log").open("x", encoding="utf-8") as output:
            self.process = subprocess.Popen(
                ["bash", "run.sh", "nogui"], cwd=self.directory, stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                errors="replace", start_new_session=True,
            )
            reader = threading.Thread(target=self._read_console, args=(output,), daemon=True)
            reader.start()
            try:
                self.wait(r"Done \([\d.]+s\)!", timeout=300)
                yield self
            finally:
                try:
                    if self.process.poll() is None:
                        self.command("stop")
                    if self.process.wait(timeout=90) != 0:
                        raise RuntimeError(f"Server shutdown failed (see server-{self.generation}.log)")
                finally:
                    if self.process.poll() is None:
                        os.killpg(self.process.pid, signal.SIGKILL)
                        self.process.wait()
                    reader.join()
                    self.process.stdin.close()
                    self.process.stdout.close()
                    self.process = None

    def write_marker(self):
        """Wait for vanilla to confirm the marker, then flush all world data."""
        self.command("scoreboard objectives add liferp_check dummy")
        self.command(f"scoreboard players set marker liferp_check {self.marker}")
        self.verify_marker()
        after = self.mark()
        self.command("save-all flush")
        self.wait(r"Saved the game", after=after, timeout=120)

    def verify_marker(self):
        """A fresh server can emit this line only if its world contains the saved score."""
        after = self.mark()
        indicator = f"LIFERP_SAVED_SCORE_{self.marker}"
        self.command(f"execute if score marker liferp_check matches {self.marker} run say {indicator}")
        return self.wait(r"\[Server\]\s+" + indicator + r"\s*$", after=after)
