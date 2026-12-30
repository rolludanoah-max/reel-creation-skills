"""Is this computer ready? Lists what is missing and the command that installs it.

Usage: python -I checkup.py [--models]        --models also downloads the models (about 3 GB)"""

import importlib
import os
import shutil
import sys
import urllib.request
from importlib import metadata
from pathlib import Path

os.environ.setdefault("HF_HUB_VERBOSITY", "error")
os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")
sys.path.insert(0, str(Path(__file__).resolve().parent))

PROGRAMS = {
    "ffmpeg": "winget install Gyan.FFmpeg | brew install ffmpeg",
    "ffprobe": "comes with ffmpeg",
    "node": "winget install OpenJS.NodeJS.LTS | brew install node",
    "npm": "comes with Node",
}
PACKAGES = {
    "numpy": "numpy",
    "scipy": "scipy",
    "PIL": "pillow",
    "cv2": "opencv-python-headless",
    "onnxruntime": "onnxruntime",
    "faster_whisper": "faster-whisper",
    "yt_dlp": "yt-dlp",
    "shapely": "shapely",
    "pyclipper": "pyclipper",
    "yaml": "pyyaml",
    "demucs": "demucs",
    "torch": "torch",
    "transformers": "transformers",
    "rapidocr_onnxruntime": "rapidocr_onnxruntime",
}
MODELS = {
    "Systran/faster-whisper-medium": "speech",
    "MIT/ast-finetuned-audioset-10-10-0.4593": "sound tags",
    "laion/larger_clap_general": "sound labels",
}


def fetch_models():
    from demucs.pretrained import get_model
    from faster_whisper import WhisperModel
    from transformers import ASTForAudioClassification, AutoFeatureExtractor, ClapModel, ClapProcessor

    from probe.session import FACE_MODEL, FACE_MODEL_URL

    ast, clap = "MIT/ast-finetuned-audioset-10-10-0.4593", "laion/larger_clap_general"
    if not FACE_MODEL.exists():
        FACE_MODEL.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(FACE_MODEL_URL, FACE_MODEL)
    WhisperModel("medium", device="cpu", compute_type="int8")
    for part, name in ((AutoFeatureExtractor, ast), (ASTForAudioClassification, ast), (ClapProcessor, clap), (ClapModel, clap)):
        part.from_pretrained(name)
    get_model("htdemucs")


def main():
    missing = []
    if sys.version_info < (3, 10):
        missing.append(("Python 3.10 or newer", "uv venv --python 3.12 .venv"))
    for name, fix in PROGRAMS.items():
        if not shutil.which(name):
            missing.append((name, fix))
    for module, package in PACKAGES.items():
        try:
            importlib.import_module(module)
        except Exception as e:
            extra = (
                "--no-deps rapidocr_onnxruntime"
                if module.startswith("rapidocr")
                else "-r engine/requirements.txt --torch-backend cpu"
            )
            missing.append((f"{package} ({type(e).__name__})", f"uv pip install {extra}"))
    names = {(d.metadata["Name"] or "").lower() for d in metadata.distributions()}
    if {"opencv-python", "opencv-python-headless"} <= names:
        missing.append(
            ("a single OpenCV (two builds clash)", "uv pip uninstall opencv-python, then reinstall opencv-python-headless")
        )
    if missing:
        print("Missing:")
        for what, fix in missing:
            print(f"- {what}\n    {fix}")
        raise SystemExit(1)
    print("Programs and packages: all there.")
    if "--models" in sys.argv:
        fetch_models()
    try:
        from huggingface_hub import scan_cache_dir

        have = {r.repo_id for r in scan_cache_dir().repos}
    except Exception:
        have = set()
    for name, job in MODELS.items():
        print(f"- {job}: {'ready' if name in have else 'downloads on first use'}")
    print("Ready.")


if __name__ == "__main__":
    main()
