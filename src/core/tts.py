import subprocess
import os
import tempfile
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from ..config import settings
from ..utils.exceptions import TTSGenerationError

# ----------------------------
# GLOBAL FIXES FOR WINDOWS PIPER
# ----------------------------
os.environ["PYTHONIOENCODING"] = "utf-8"
os.environ["PYTHONUTF8"] = "1"

# IMPORTANT — update this to your real espeak-ng folder
os.environ["ESPEAK_DATA_PATH"] = r"C:\Program Files\eSpeak NG\espeak-ng-data"


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=1, max=10),
    retry=retry_if_exception_type(TTSGenerationError),
)
def generate_tts_audio(text: str, speed: float = 1.0) -> bytes:
    """
    Generates TTS audio bytes using Piper.
    - Forces UTF-8 for Windows espeak-ng
    - Sends clean UTF-8 bytes to stdin
    - Uses a temp WAV file
    """

    PIPER_PATH = settings.piper_path
    MODEL_PATH = settings.model_path
    CONFIG_PATH = settings.config_path

    # Validate paths
    for path, name in [(PIPER_PATH, "Piper exe"), (MODEL_PATH, "Model"), (CONFIG_PATH, "Config")]:
        if not os.path.exists(path):
            raise FileNotFoundError(f"{name} not found: {path}")

    temp_output = None

    try:
        # Create a temporary output WAV file
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_file:
            temp_output = temp_file.name

        # Build Piper command
        cmd = [
            PIPER_PATH,
            "--model", MODEL_PATH,
            "--config", CONFIG_PATH,
            "--output_file", temp_output,
        ]

        if speed != 1.0:
            cmd.extend(["--length_scale", str(speed)])

        # Start Piper (NO text=True → stdin is BYTES)
        process = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=os.environ,   # use our UTF-8 + espeak config
        )

        # Ensure clean UTF-8 input with newline
        stdin_bytes = (text + "\n").encode("utf-8", errors="strict")

        # Send bytes to Piper
        stdout, stderr = process.communicate(input=stdin_bytes)

        if process.returncode != 0:
            message = stderr.decode("utf-8", errors="replace")
            raise TTSGenerationError(f"TTS failed (exit {process.returncode}): {message}")

        # Read output audio
        if os.path.exists(temp_output) and os.path.getsize(temp_output) > 0:
            with open(temp_output, "rb") as f:
                return f.read()

        raise ValueError("No audio generated (empty file).")

    except subprocess.TimeoutExpired:
        raise TimeoutError("TTS generation timed out")

    except Exception as e:
        raise TTSGenerationError(f"TTS error: {str(e)}")

    finally:
        if temp_output and os.path.exists(temp_output):
            try:
                os.unlink(temp_output)
            except:
                pass
