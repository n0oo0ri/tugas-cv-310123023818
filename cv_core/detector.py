from functools import lru_cache
from io import BytesIO
from pathlib import Path
from threading import Lock
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
CLASSES = {'bicycle': 1, 'person': 0, 'motorcycle': 3}
MODELS = ('yolo11n', 'yolo11s')
LOCK = Lock()
LIMIT = 10 * 1024 * 1024


def decode(data):
    if len(data) > LIMIT:
        raise ValueError('Batas ukuran 10 MB per gambar.')
    try:
        with Image.open(BytesIO(data), formats=['JPEG', 'PNG']) as im:
            if im.width * im.height > 16_000_000:
                raise ValueError('Resolusi melebihi 16 megapiksel.')
            return ImageOps.exif_transpose(im).convert('RGB')
    except (OSError, Image.DecompressionBombError, SyntaxError) as err:
        raise ValueError('Gunakan gambar JPG atau PNG yang valid.') from err


@lru_cache(maxsize=2)
def model_for(name):
    from ultralytics import YOLO
    return YOLO(str(ROOT / (name + '.pt')))


def detect(image, name, conf, classes):
    if name not in MODELS or not 0.01 <= conf <= 1:
        raise ValueError('Model atau confidence tidak valid.')
    if not classes or not set(classes) <= CLASSES.keys():
        raise ValueError('Pilih minimal satu kelas yang tersedia.')
    with LOCK:
        result = model_for(name).predict(image, classes=[CLASSES[c] for c in classes],
                                        conf=conf, imgsz=640, verbose=False, save=False)[0]
        boxes = [dict(kelas=result.names[int(b.cls.item())],
                      confidence=round(b.conf.item(), 4),
                      xyxy=[round(v) for v in b.xyxy[0].tolist()]) for b in result.boxes]
        preview = Image.fromarray(result.plot()[:, :, ::-1])
    return dict(model=name, ms=round(result.speed['inference'], 2), objek=boxes), preview
