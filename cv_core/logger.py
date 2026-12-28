import json
from datetime import datetime
from cv_core.detector import ROOT

LOG = ROOT / 'eksperimen' / 'riwayat.jsonl'


def record(source, filename, conf, classes, result):
    LOG.parent.mkdir(exist_ok=True)
    entry = dict(waktu=datetime.now().astimezone().isoformat(timespec='seconds'),
                 asal=source, foto=filename, ambang=conf, filter=classes, **result)
    with LOG.open('a', encoding='utf8') as out:
        out.write(json.dumps(entry) + '\n')
