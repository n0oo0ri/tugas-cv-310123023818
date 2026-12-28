def summary(filename, result, classes, conf):
    boxes = result['objek']
    return {'foto': filename, 'model': result['model'], 'ambang': conf,
            **{c: sum(b['kelas'] == c for b in boxes) for c in classes},
            'total': len(boxes), 'inferensi_ms': result['ms'],
            'rerata_conf': round(sum(b['confidence'] for b in boxes) / len(boxes), 4) if boxes else None}
