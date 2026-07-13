import subprocess
import os
os.environ["PYTHONIOENCODING"] = "utf-8"
os.environ["PYTHONUTF8"] = "1"
os.environ["ESPEAK_DATA_PATH"] = r"C:\Program Files\eSpeak NG\espeak-ng-data"


PIPER_PATH = r"C:\ProgramData\anaconda3\envs\TTS\Scripts\piper.exe"
MODEL_PATH = r"C:\Users\Administrator\source\repos\TTS\piper_fa_ganji_assets\epoch=5719-step=2609600-ganji.onnx"
CONFIG_PATH = r"C:\Users\Administrator\source\repos\TTS\piper_fa_ganji_assets\epoch=5719-step=2609600-ganji.onnx.json"

OUTPUT_FILE = "output_audio.wav"


def clean_utf8(s: str) -> str:
    return s.encode('utf-8', errors='ignore').decode('utf-8', errors='ignore')


TEXT_TO_SAY = clean_utf8("سلام و درود بر همه فارسی زبانان")

try:
    process = subprocess.Popen(
        [
            PIPER_PATH,
            "--model", MODEL_PATH,
            "--config", CONFIG_PATH,
            "--output_file", OUTPUT_FILE
        ],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=os.environ  # <--- USE CUSTOM ENVIRONMENT
    )

    print("INPUT:", repr(TEXT_TO_SAY))

    stdout, stderr = process.communicate(
        input=(TEXT_TO_SAY + "\n").encode("utf-8")  # newline required
    )

    if process.returncode == 0:
        print("✅ Successfully generated:", OUTPUT_FILE)
    else:
        print("❌ Piper error:")
        print(stderr.decode("utf-8", errors="replace"))

except Exception as e:
    print("❌ Unexpected error:", e)
