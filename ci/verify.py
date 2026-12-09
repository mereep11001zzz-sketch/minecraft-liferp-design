"""Exercise the packaged mod in a temporary client and an installed dedicated server."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from dedicated import digest, prepare

PROJECT = Path(__file__).resolve().parents[1]
RUNTIME = PROJECT / "verification/client"
JAR = PROJECT / "build/libs/liferp-0.1.0.jar"
EVIDENCE = PROJECT / "evidence"
LOAD_MESSAGE = "LifeRP loaded: liferp 0.1.0"


def play(phase, game, server_log=None):
    args = [sys.executable, str(PROJECT / "ci/client.py"), phase,
            "--runtime", str(RUNTIME), "--instance", str(game),
            "--evidence", str(EVIDENCE), "--jar", str(JAR)]
    if server_log is not None:
        args.extend(["--server-log", str(server_log), "--address", "127.0.0.1:25565"])
    subprocess.run(args, check=True)


def verify(root, result):
    game = root / "client"
    mods = game / "mods"
    mods.mkdir(parents=True)
    installed = mods / JAR.name
    shutil.copyfile(JAR, installed)
    result["client_jar_sha256"] = digest(installed)
    if result["client_jar_sha256"] != result["sha256"]:
        raise ValueError("Client copy differs from the build output")

    result["stage"] = "client title"
    play("title", game)
    result["title"] = "pass"
    if os.environ.get("LIFERP_ACCEPT_EULA", "false").lower() != "true":
        result["stage"] = "server skipped (EULA acceptance not supplied)"
        return

    result["stage"] = "server installation"
    server = prepare(root, JAR, EVIDENCE, eula_accepted=True)
    for number, phase in enumerate(("first", "reentry"), 1):
        result["stage"] = f"server {number} start"
        with server.running():
            server.wait(LOAD_MESSAGE.replace(".", r"\."), timeout=5)
            if number == 2:
                result["stage"] = "read saved score after restart"
                result["persisted_score"] = server.verify_marker()
            result["stage"] = f"{phase} connection and rendering"
            play(phase, game, EVIDENCE / f"server-{number}.log")
            server.wait(r"LifeRPTrial joined the game")
            server.wait(r"LifeRPTrial left the game")
            result[phase] = "pass"
            if number == 1:
                result["stage"] = "save and stop first server"
                server.write_marker()
    result["stage"] = "complete"


def main():
    EVIDENCE.mkdir(exist_ok=False)
    result = {"commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=PROJECT,
                                                text=True).strip(),
              "artifact": JAR.name, "sha256": digest(JAR), "stage": "starting"}
    try:
        with tempfile.TemporaryDirectory(prefix="liferp-") as temp:
            verify(Path(temp), result)
    except Exception as error:
        result["error"] = str(error)
        raise
    finally:
        report = json.dumps(result, ensure_ascii=False, indent=2)
        (EVIDENCE / "result.json").write_text(report + "\n", encoding="utf-8")
        print(report, flush=True)


if __name__ == "__main__":
    main()
