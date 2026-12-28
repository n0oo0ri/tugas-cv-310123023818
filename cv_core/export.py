import csv
from io import StringIO


def to_csv(rows):
    stream = StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
    writer.writeheader()
    for row in rows:
        safe = dict(row)
        if safe['foto'].lstrip().startswith(('=', '+', '-', '@')):
            safe['foto'] = "'" + safe['foto']
        writer.writerow(safe)
    return stream.getvalue().encode('utf-8-sig')
