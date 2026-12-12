"""Exercise the packaged mod in an isolated NeoForge client on an Xvfb display."""
import argparse
from difflib import SequenceMatcher
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess as sp
import tempfile
import time
from uuid import UUID


parser = argparse.ArgumentParser()
parser.add_argument("session", choices=["title", "first", "reentry"])
for name in ("runtime", "instance", "evidence", "jar"):
    parser.add_argument("--" + name, required=True, type=Path)
parser.add_argument("--server-log", type=Path)
parser.add_argument("--address", default="127.0.0.1:25565")
args = parser.parse_args()
session = args.session
game = args.instance.resolve()
output = args.evidence.resolve()
runtime = args.runtime.resolve() / "build"
log = output / f"{session}.log"
picture = output / f"{session}.png"
name = "LifeRPTrial"
user_id = UUID(bytes=hashlib.md5(("OfflinePlayer:" + name).encode()).digest(), version=3)
marker = "LifeRP loaded: liferp 0.1.0"


def run(command, timeout=20):
    return sp.check_output(command, timeout=timeout)


def wait_for(description, check, timeout=100):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if client.poll() is not None:
            raise RuntimeError(f"Client exited with {client.returncode} while waiting for {description}")
        result = check()
        if result:
            return result
        time.sleep(1)
    raise TimeoutError(description)


def game_window():
    for line in run(["wmctrl", "-lp"]).decode(errors="replace").splitlines():
        fields = line.split(None, 4)
        if len(fields) == 5 and "minecraft" in fields[4].lower() and fields[2] in ("0", str(client.pid)):
            return fields[0]
    return None


def grab(destination):
    run(["ffmpeg", "-y", "-nostdin", "-loglevel", "error", "-f", "x11grab", "-video_size",
         "854x480", "-i", os.environ["DISPLAY"], "-frames:v", "1", "-threads", "1", destination])


def check_image(path):
    rgb = run(["ffmpeg", "-nostdin", "-loglevel", "error", "-i", path, "-vf", "scale=64:36",
               "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-threads", "1", "-"])
    buckets = {tuple(c // 16 for c in rgb[i:i + 3]) for i in range(0, len(rgb), 3)}
    if len(rgb) != 64 * 36 * 3 or len(buckets) < 12:
        raise RuntimeError(f"Capture has too few distinct colors ({len(buckets)}): {path.name}")


def title_visible():
    grab(candidate)
    # Limit OCR to the centered menu. White glyphs have good contrast after thresholding.
    ink = run(["ffmpeg", "-nostdin", "-loglevel", "error", "-i", candidate, "-vf",
               "crop=560:312:147:154,scale=1120:624:flags=neighbor,format=gray,lut=y='if(gt(val,220),0,255)'",
               "-frames:v", "1", "-threads", "1", "-f", "image2pipe", "-c:v", "png", "-"])
    result = sp.run(["tesseract", "stdin", "stdout", "-l", "eng", "--psm", "6"],
                    input=ink, stdout=sp.PIPE, stderr=sp.DEVNULL, check=True, timeout=15)
    words = re.findall(r"[a-z]+", result.stdout.decode(errors="replace").lower())
    labels = ("singleplayer", "multiplayer", "realms", "options", "quit")
    matches = {label for label in labels if any(
        SequenceMatcher(None, label, word).ratio() >= 0.81 for word in words)}
    if len(matches) >= 2 and matches.intersection(("singleplayer", "multiplayer")):
        check_image(candidate)
        shutil.copyfile(candidate, picture)
        print("Recognized title menu buttons:", sorted(matches), flush=True)
        return True
    return False


def joined():
    with args.server_log.open("rb") as stream:
        stream.seek(server_start)
        return f"{name} joined the game".encode() in stream.read()


def list_visible():
    # A server command entered through the keyboard proves the in-world UI accepts input.
    if re.search(r"\[CHAT\].*players online:.*LifeRPTrial", log.read_text(errors="replace")):
        return True
    run(["xdotool", "key", "slash"])
    time.sleep(0.4)
    run(["xdotool", "type", "--delay", "70", "list"])
    run(["xdotool", "key", "Return"])
    time.sleep(2)
    return False


def world_capture():
    wait_for("new join in dedicated server log", joined, 210)
    time.sleep(6)
    wait_for("in-game /list response", list_visible, 90)
    shots = game / "screenshots"
    previous = set(shots.glob("*.png"))
    run(["xdotool", "key", "F2"])
    source = wait_for("new Minecraft F2 screenshot", lambda: next(
        (p for p in shots.glob("*.png") if p not in previous and p.stat().st_size > 0), None), 20)
    # F2 creates the file before the screenshot writer finishes the PNG.
    wait_for("completed Minecraft PNG", lambda: source.read_bytes().endswith(b"IEND\xaeB\x60\x82"), 15)
    check_image(source)
    shutil.copyfile(source, picture)
    if session == "first":
        walk_and_record()


def walk_and_record():
    with tempfile.TemporaryDirectory() as directory:
        video = Path(directory) / "first.mp4"
        diagnostics = Path(directory) / "encoder.log"
        with diagnostics.open("w") as encoder_log:
            try:
                recorder = sp.Popen(["ffmpeg", "-y", "-nostdin", "-loglevel", "error",
                                     "-f", "x11grab", "-framerate", "12", "-video_size", "854x480",
                                     "-i", os.environ["DISPLAY"], "-t", "6", "-an", "-c:v", "libx264",
                                     "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-threads", "2",
                                     "-movflags", "+faststart", video], stderr=encoder_log)
            except OSError as error:
                recorder = None
                (output / "recording.txt").write_text(f"Could not start the encoder: {error}\n")
            try:
                time.sleep(0.7)
                for _ in range(7):
                    run(["xdotool", "mousemove_relative", "--", "11", "2"])
                    time.sleep(0.12)
                run(["xdotool", "keydown", "w"])
                try:
                    time.sleep(1.5)
                finally:
                    run(["xdotool", "keyup", "w"])

                if recorder is not None:
                    try:
                        status = recorder.wait(timeout=20)
                        if status != 0:
                            raise RuntimeError(f"ffmpeg exited with status {status}")
                        frames = run(["ffmpeg", "-nostdin", "-loglevel", "error", "-i", video, "-vf",
                                      "fps=2,scale=64:36", "-f", "rawvideo", "-pix_fmt", "rgb24",
                                      "-threads", "1", "-"])
                        stride = 64 * 36 * 3
                        if len(frames) < 6 * stride or not any(
                                sum(abs(a - b) > 12 for a, b in zip(frames[:stride], frames[i:i + stride]))
                                > stride // 40 for i in range(stride, len(frames), stride)):
                            raise RuntimeError("No visible scene movement in recording")
                        shutil.copyfile(video, output / "first.mp4")
                    except (OSError, sp.SubprocessError, RuntimeError) as error:
                        (output / "first.mp4").unlink(missing_ok=True)
                        detail = diagnostics.read_text(errors="replace")[-2000:].strip()
                        (output / "recording.txt").write_text(f"Could not retain the recording: {error}\n{detail}\n")
            finally:
                if recorder is not None and recorder.poll() is None:
                    recorder.kill()
                    recorder.wait()


jar = args.jar.resolve(strict=True)
installed = game / "mods" / jar.name
if list((game / "mods").glob("*.jar")) != [installed]:
    parser.error("The isolated mods directory must contain exactly the JAR under test")
digest = hashlib.sha256(jar.read_bytes()).hexdigest()
if hashlib.sha256(installed.read_bytes()).hexdigest() != digest:
    parser.error("Installed and built JAR bytes differ")
if session != "title":
    if args.server_log is None or not re.fullmatch(r"127\.0\.0\.1:\d{1,5}", args.address):
        parser.error("Supply a dedicated server log and a loopback port")
    server_start = args.server_log.stat().st_size
output.mkdir(parents=True, exist_ok=True)
if log.exists() or picture.exists():
    parser.error("Use a fresh evidence directory for each trial")

(game / "options.txt").write_text(
    "version:4790\nlang:en_us\nfullscreen:true\nguiScale:2\nrenderDistance:5\nsimulationDistance:5\n"
    "maxFps:30\nonboardAccessibility:false\ntutorialStep:none\nskipMultiplayerWarning:true\n"
    "pauseOnLostFocus:false\nrawMouseInput:false\n", encoding="utf-8")
classpath = (runtime / "classpath.txt").read_text().strip()
if not classpath or any(not Path(entry).is_file() for entry in classpath.split(os.pathsep)):
    parser.error("The verification runtime classpath must contain only existing files")
jvm_args = (runtime / "moddev/clientRunVmArgs.txt").resolve(strict=True)
mc_args = (runtime / "moddev/clientRunProgramArgs.txt").resolve(strict=True)
command = ["java", "-Xmx3g", "-XX:ActiveProcessorCount=3", "-cp", classpath, "@" + str(jvm_args),
           "net.neoforged.devlaunch.Main", "@" + str(mc_args), "--gameDir", str(game),
           "--username", name, "--uuid", str(user_id), "--width", "854", "--height", "480", "--fullscreen"]
if session != "title":
    command += ["--quickPlayMultiplayer", args.address]
with tempfile.TemporaryDirectory() as work, log.open("w", buffering=1) as stream:
    candidate = Path(work) / "candidate.png"
    stream.write(f"Trial {session} | {installed.name} | SHA-256 {digest}\n")
    client = sp.Popen(command, cwd=game, stdout=stream, stderr=sp.STDOUT,
                      env={**os.environ, "LIBGL_ALWAYS_SOFTWARE": "1", "ALSOFT_DRIVERS": "null"})
    try:
        wait_for("LifeRP in client log", lambda: marker in log.read_text(errors="replace"), 180)
        window = wait_for("Minecraft window", game_window, 100)
        run(["wmctrl", "-ia", window])
        if session == "title":
            wait_for("Minecraft title menu text", title_visible, 120)
        else:
            world_capture()
        run(["wmctrl", "-ic", game_window() or window])
        if client.wait(timeout=65) != 0:
            raise RuntimeError("Client closed abnormally")
    except Exception:
        try:
            grab(output / f"{session}-interrupted.png")
        except (OSError, sp.SubprocessError):
            pass
        raise
    finally:
        if client.poll() is None:
            client.terminate()
            try:
                client.wait(timeout=10)
            except sp.TimeoutExpired:
                client.kill()
                client.wait()
