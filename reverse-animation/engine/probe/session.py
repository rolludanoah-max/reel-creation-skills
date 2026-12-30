"""State shared by one measuring run."""

from types import SimpleNamespace
import time
from pathlib import Path
from .toolbox import read_json, say

ses = SimpleNamespace(notes=[], started=time.time())


def recall(name):
    p = ses.cache / name
    return None if ses.opts.force else read_json(p)


def stage(name):
    say(f"[{time.time() - ses.started:6.1f}s] {name}")


FACE_MODEL = Path.home() / ".cache" / "reverse-animation" / "models" / "yunet.onnx"

FACE_MODEL_URL = "https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx"
