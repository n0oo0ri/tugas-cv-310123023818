from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from api.main import app
from cv_core import logger
from cv_core.detector import decode, detect, ROOT, MODELS
from cv_core.stats import summary
from cv_core.export import to_csv


@pytest.fixture(autouse=True)
def isolate(tmp_path, monkeypatch):
    monkeypatch.setattr(logger, 'LOG', tmp_path / 'test.jsonl')


def test_invalid_image():
    with pytest.raises(ValueError):
        decode(b'not an image')


@pytest.mark.parametrize('conf,classes', [(0,['person']), (1.1,['person']), (.3,[]), (.3,['dog'])])
def test_invalid_filter(conf, classes):
    with pytest.raises(ValueError):
        detect(None, 'yolo11n', conf, classes)


def test_empty():
    row = summary('=x', dict(objek=[], ms=2, model='n'), ['person'], .25)
    assert row['total'] == row['person'] == 0 and row['rerata_conf'] is None
    assert "'=x" in to_csv([row]).decode('utf-8-sig')


def test_api():
    client = TestClient(app)
    assert client.get('/health').status_code == 200
    assert client.post('/detect', files={'file': ('bad.png', b'bad')}).status_code == 422
    data = (ROOT / 'foto/18.png').read_bytes()
    response = client.post('/detect?classes=person', files={'file': ('18.png', data)})
    assert response.status_code == 200
    assert {x['kelas'] for x in response.json()['objek']} == {'person'}
    assert '18.png' in logger.LOG.read_text()


def test_web_compare():
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(str(ROOT / 'app_gui.py'), default_timeout=180).run()
    next(r for r in at.radio if r.label == 'Model').set_value('Bandingkan keduanya').run()
    at.checkbox[0].check().run()
    at.button[0].click().run()
    assert not at.exception and not at.error, (at.exception, at.error)
    rows, previews, _ = at.session_state['output']
    assert len(rows) == len(previews) == 64
    assert {r['model'] for r in rows} == set(MODELS)
    assert all(v.startswith(b'\x89PNG') for v in previews.values())
    print('Perbandingan', {m:sum(r['total'] for r in rows if r['model']==m) for m in MODELS})
