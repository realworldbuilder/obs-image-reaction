"""Starts OBS with the plugin installed and checks what the source draws.

Usage: python windows_obs_test.py <OBS folder> <output folder>

Needs: obsws-python, pillow
"""
import base64
import io
import json
import logging
import math
import os
import struct
import subprocess
import sys
import time
import wave
from pathlib import Path

import obsws_python
from PIL import Image, ImageChops, ImageGrab, ImageStat

OBS = Path(sys.argv[1]).resolve() / "bin/64bit/obs64.exe"
OUT = Path(sys.argv[2]).resolve()
DOCS = Path(__file__).resolve().parents[2] / "docs"
CONFIG = Path(os.environ["APPDATA"]) / "obs-studio"
STATES = ["silent", "speaking", "silent-blink", "speaking-blink"]
SIZE = (320, 320)


def write_config():
    websocket = CONFIG / "plugin_config/obs-websocket/config.json"
    websocket.parent.mkdir(parents=True, exist_ok=True)
    websocket.write_text(json.dumps({
        "first_load": False, "server_enabled": True, "server_port": 4455,
        "auth_required": False, "alerts_enabled": False}))
    # Skip the setup wizard
    for name in ("global.ini", "user.ini"):
        (CONFIG / name).write_text(
            "[General]\nFirstRun=true\nLastVersion=536870912\nEnableAutoUpdates=false\n")


def write_tone(path):
    with wave.open(str(path), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(48000)
        f.writeframes(b"".join(
            struct.pack("<h", int(16000 * math.sin(i * 2 * math.pi * 440 / 48000)))
            for i in range(48000)))


def connect(process):
    for _ in range(40):
        try:
            client = obsws_python.ReqClient(host="127.0.0.1", port=4455, timeout=10)
            client.get_scene_list()  # fails until OBS has finished loading
            return client
        except Exception as error:
            last = error
            assert process.poll() is None, "OBS closed while starting"
            time.sleep(1)
    raise RuntimeError(f"OBS did not answer: {last}")


def flatten(image):
    """Ignores the colors that transparent pixels can hide."""
    image = image.convert("RGBA")
    return Image.alpha_composite(Image.new("RGBA", image.size, "gray"), image).convert("RGB")


def shot(client):
    data = client.get_source_screenshot("Avatar", "png", None, None, -1).image_data
    return flatten(Image.open(io.BytesIO(base64.b64decode(data.split(",", 1)[1]))))


def difference(a, b):
    stat = ImageStat.Stat(ImageChops.difference(a.resize(SIZE), b.resize(SIZE)))
    return sum(stat.mean) / 3


def state_of(image, references):
    scores = {name: difference(image, ref) for name, ref in references.items()}
    best = min(scores, key=scores.get)
    assert scores[best] < 3, f"matches no image: {scores}"
    return best


def wait_for(client, references, expected, seconds=10):
    seen = set()
    end = time.time() + seconds
    while time.time() < end:
        image = shot(client)
        state = state_of(image, references)
        seen.add(state)
        difference_now = difference(image, references[state])
        if state == expected:
            image.save(OUT / f"{expected}.png")
            print(f"ok: {expected} (difference {difference_now:.2f})")
            return
        time.sleep(0.1)
    raise AssertionError(f"never showed {expected}, only {seen}")


def run(client):
    references = {s: flatten(Image.open(DOCS / f"{s}.webp")) for s in STATES}
    tone = OUT / "tone.wav"
    write_tone(tone)

    kinds = client.get_input_kind_list(False).input_kinds
    assert "image_reaction_source" in kinds, f"plugin not loaded: {kinds}"
    print("ok: plugin loaded in OBS", client.get_version().obs_version)

    scene = client.get_scene_list().current_program_scene_name
    client.create_input(scene, "Mic", "ffmpeg_source",
                        {"local_file": str(tone), "looping": True}, True)
    client.set_input_mute("Mic", True)
    client.create_input(scene, "Avatar", "image_reaction_source", {
        "file1": str(DOCS / "silent.webp"),
        "file2": str(DOCS / "speaking.webp"),
        "audio_source": "Mic"}, True)

    wait_for(client, references, "silent")
    client.set_input_mute("Mic", False)
    wait_for(client, references, "speaking")
    client.set_input_mute("Mic", True)
    wait_for(client, references, "silent")

    client.set_input_settings("Avatar", {
        "file1_blink": str(DOCS / "silent-blink.webp"),
        "file2_blink": str(DOCS / "speaking-blink.webp"),
        "blink_interval_min": 0.5, "blink_interval_max": 0.5,
        "blink_duration": 0.5}, True)
    wait_for(client, references, "silent-blink")
    wait_for(client, references, "silent")
    client.set_input_mute("Mic", False)
    wait_for(client, references, "speaking-blink")
    client.set_input_mute("Mic", True)

    plain = shot(client).size
    client.set_input_settings("Avatar", {
        "file1_blink": "", "file2_blink": "",
        "effect_1": "vibe", "effect_intensity_1": 20}, True)
    time.sleep(1)
    frames = [shot(client) for _ in range(5)]
    assert frames[0].size == (plain[0] + 40, plain[1] + 40), "no room for the effect"
    assert max(difference(frames[0], f) for f in frames[1:]) > 0.1, "effect does not move"
    print("ok: vibe effect moves")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    write_config()
    logging.disable()  # obsws logs every attempt while OBS is starting
    process = subprocess.Popen(
        [str(OBS), "--disable-updater", "--multi", "--disable-missing-files-check"],
        cwd=OBS.parent)
    try:
        run(connect(process))
        assert process.poll() is None, "OBS crashed"
    except BaseException:
        try:
            ImageGrab.grab().save(OUT / "desktop.png")
        except OSError as error:
            print("no desktop screenshot:", error)
        raise
    finally:
        process.kill()
        process.wait()
        for log in (CONFIG / "logs").glob("*.txt"):
            text = log.read_text(encoding="utf-8", errors="replace")
            (OUT / log.name).write_text(text, encoding="utf-8")
            print("\n".join(line for line in text.splitlines()
                            if "image" in line.lower() or "fail" in line.lower()
                            or "adapter" in line.lower()))


if __name__ == "__main__":
    main()
