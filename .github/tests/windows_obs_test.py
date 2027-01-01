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
from PIL import Image, ImageGrab

OBS = Path(sys.argv[1]).resolve() / "bin/64bit/obs64.exe"
OUT = Path(sys.argv[2]).resolve()
CONFIG = Path(os.environ["APPDATA"]) / "obs-studio"
# One plain color per picture, so that a screenshot shows which one is drawn
STATES = {"silent": (255, 0, 0), "speaking": (0, 255, 0),
          "silent-blink": (0, 0, 255), "speaking-blink": (255, 255, 0)}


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


def shot(client):
    data = client.get_source_screenshot("Avatar", "png", None, None, -1).image_data
    return Image.open(io.BytesIO(base64.b64decode(data.split(",", 1)[1]))).convert("RGB")


def state_of(image):
    color = image.getpixel((image.width // 2, image.height // 2))
    for state, expected in STATES.items():
        if max(abs(a - b) for a, b in zip(color, expected)) < 8:
            return state
    raise AssertionError(f"matches no image: {color}")


def wait_for(client, expected, seconds=10):
    seen = set()
    end = time.time() + seconds
    while time.time() < end:
        image = shot(client)
        state = state_of(image)
        seen.add(state)
        if state == expected:
            print(f"ok: {expected}")
            return
        time.sleep(0.1)
    raise AssertionError(f"never showed {expected}, only {seen}")


def run(client):
    for state, color in STATES.items():
        Image.new("RGB", (200, 200), color).save(OUT / f"{state}.png")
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
        "file1": str(OUT / "silent.png"),
        "file2": str(OUT / "speaking.png"),
        "audio_source": "Mic"}, True)

    wait_for(client, "silent")
    client.set_input_mute("Mic", False)
    wait_for(client, "speaking")
    client.set_input_mute("Mic", True)
    wait_for(client, "silent")

    client.set_input_settings("Avatar", {
        "file1_blink": str(OUT / "silent-blink.png"),
        "file2_blink": str(OUT / "speaking-blink.png"),
        "blink_interval_min": 0.5, "blink_interval_max": 0.5,
        "blink_duration": 0.5}, True)
    wait_for(client, "silent-blink")
    wait_for(client, "silent")
    client.set_input_mute("Mic", False)
    wait_for(client, "speaking-blink")
    client.set_input_mute("Mic", True)

    plain = shot(client).size
    client.set_input_settings("Avatar", {
        "file1_blink": "", "file2_blink": "",
        "effect_1": "vibe", "effect_intensity_1": 20}, True)
    time.sleep(1)
    frames = []
    for _ in range(5):  # apart, or they can all be of the same video frame
        frames.append(shot(client))
        time.sleep(0.15)
    assert frames[0].size == (plain[0] + 40, plain[1] + 40), "no room for the effect"
    assert any(f.tobytes() != frames[0].tobytes() for f in frames), "effect does not move"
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
