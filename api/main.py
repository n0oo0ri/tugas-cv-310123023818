from typing import Literal
from fastapi import FastAPI, UploadFile, HTTPException, Query
from cv_core.detector import CLASSES, LIMIT, decode, detect
from cv_core.logger import record
from api.docs import register_docs
app = FastAPI(title='Deteksi Sepeda', version='1.0', docs_url=None)
register_docs(app)

@app.get('/health')
def health():
    return {'status': 'ok'}


@app.post('/detect')
def predict(file: UploadFile, model: Literal['yolo11n', 'yolo11s'] = 'yolo11n',
            conf: float = Query(0.25, ge=0.01, le=1),
            classes: list[str] = Query(default=list(CLASSES))):
    try:
        image = decode(file.file.read(LIMIT + 1))
        result, _ = detect(image, model, conf, classes)
    except ValueError as err:
        raise HTTPException(422, str(err)) from err
    record('api', file.filename, conf, classes, result)
    return result
