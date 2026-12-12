"""Exercise the packaged mod in a temporary client and an installed dedicated server."""
import json
import os
import re
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import traceback
from uuid import uuid4

from dedicated import digest, prepare

PROJECT = Path(__file__).resolve().parents[1]
RUNTIME = PROJECT / "verification/client"
JAR = PROJECT / "build/libs/liferp-0.1.0.jar"
EVIDENCE = PROJECT / "evidence"
LOAD_MESSAGE = "LifeRP loaded: liferp 0.1.0"


def play(phase, game, server=None, player_tag=None):
    args = [sys.executable, str(PROJECT / "ci/client.py"), phase,
            "--runtime", str(RUNTIME), "--instance", str(game),
            "--evidence", str(EVIDENCE), "--jar", str(JAR)]
    if server is None:
        subprocess.run(args, check=True)
        return

    log = EVIDENCE / f"server-{server.generation}.log"
    args.extend(["--server-log", str(log), "--address", f"127.0.0.1:{server.port}"])
    start = server.mark()
    with subprocess.Popen(args) as client:
        # Observe the player while connected. client.py drives the GUI and exits on its own.
        for _ in range(60):
            try:
                server.wait(r"LifeRPTrial joined the game", after=start, timeout=5)
                break
            except TimeoutError:
                if client.poll() is not None:
                    raise RuntimeError(f"Client exited before joining (see {phase}.log)")
        else:
            raise TimeoutError(f"No join for {phase} in {log.name}")

        query = server.mark()
        if phase == "first":
            server.command(f"tag LifeRPTrial add {player_tag}")
        signal = f"LIFERP_PLAYER_{phase.upper()}_{player_tag}"
        server.command(f"execute if entity @a[name=LifeRPTrial,tag={player_tag}] run say {signal}")
        observed = server.wait(r"\[Server\]\s+" + signal + r"\s*$", after=query, timeout=15)
        if client.wait() != 0:
            raise RuntimeError(f"Client failed after joining (see {phase}.log)")
    server.wait(r"LifeRPTrial left the game", after=start)
    return observed


def verify(root, result):
    game = root / "client"
    mods = game / "mods"
    mods.mkdir(parents=True)
    installed = mods / JAR.name
    shutil.copyfile(JAR, installed)
    result["client_jar_sha256"] = digest(installed)
    if result["client_jar_sha256"] != result["sha256"]:
        raise ValueError("Client copy differs from the build output")

    errors = result["failed_checks"] = {}

    def check(name, operation):
        result["stage"] = name
        try:
            value = operation()
        except Exception as error:
            errors[name] = f"{type(error).__name__}: {error}"
            result[name] = "failed"
            traceback.print_exc()
            return None
        result[name] = "pass"
        return value

    check("title", lambda: play("title", game))
    if os.environ.get("LIFERP_ACCEPT_EULA", "false").lower() == "true":
        result["stage"] = "server installation"
        server = prepare(root, JAR, EVIDENCE, eula_accepted=True)
        player_tag = "liferp_ci_" + uuid4().hex
        result["player_tag"] = player_tag

        def run_server(phase):
            with server.running():
                server.wait(re.escape(LOAD_MESSAGE), timeout=5)
                if phase == "reentry":
                    result["persisted_score"] = check("world_reload", server.verify_marker)
                result[f"player_tag_{phase}"] = check(phase, lambda: play(phase, game, server, player_tag))
                if phase == "first":
                    check("world_save", server.write_marker)

        # Save and restart even if the graphical client fails; retain each independent result.
        check("server_first_start_stop", lambda: run_server("first"))
        check("server_second_start_stop", lambda: run_server("reentry"))
        result["stage"] = "complete"
    else:
        result["stage"] = result["server"] = "server skipped (EULA acceptance not supplied)"

    if errors:
        result["stage"] = "incomplete"
        raise RuntimeError("Failed checks: " + ", ".join(errors))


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
