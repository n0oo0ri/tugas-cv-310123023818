from io import BytesIO
from datetime import datetime
import pandas as pd
import streamlit as st
from cv_core.detector import CLASSES, MODELS, ROOT, decode, detect
from cv_core.export import to_csv
from cv_core.logger import record
from cv_core.stats import summary

st.set_page_config(page_title='Deteksi Sepeda', layout='wide')
st.caption('COMPUTER VISION   /   STUDI KASUS 17   /   310123023818')
st.title('Deteksi sepeda')
st.write('Bandingkan sepeda yang diparkir dan dikendarai dari berbagai sudut.')
with st.sidebar:
    st.subheader('Pengaturan')
    choice = st.radio('Model', ['YOLO11n', 'YOLO11s', 'Bandingkan keduanya'])
    models = MODELS if choice.startswith('Bandingkan') else [choice.lower()]
    conf = st.slider('Confidence minimum', 0.01, 1.0, 0.25, 0.01)
    classes = st.multiselect('Kelas objek', list(CLASSES), default=list(CLASSES))
    st.caption('Grafik menghitung kotak deteksi. Jumlah kotak tidak menunjukkan akurasi model.')

source = st.radio('Sumber gambar', ['Foto proyek', 'Unggah gambar'], horizontal=True)
if source == 'Foto proyek':
    options = sorted(p.name for p in (ROOT / 'foto').glob('*.png'))
    all_files = st.checkbox('Pakai semua foto', value=False)
    names = options if all_files else st.multiselect('Pilih foto', options, default=[n for n in ['18.png'] if n in options])
    inputs = [(n, ROOT / 'foto' / n) for n in names]
else:
    uploads = st.file_uploader('JPG atau PNG, maksimal 10 MB per foto', type=['png','jpg','jpeg'], accept_multiple_files=True)
    inputs = [(u.name, u) for u in uploads]

signature = (source, [(n, getattr(p, 'file_id', None)) for n,p in inputs], choice, conf, classes)
if st.session_state.get('signature') != signature:
    st.session_state.pop('output', None)
if not classes or not inputs:
    st.info('Pilih setidaknya satu gambar dan satu kelas.')
if st.button('Mulai deteksi', type='primary', disabled=not (classes and inputs)):
    st.session_state.pop('output', None)
    rows, previews = [], {}
    start = datetime.now().strftime('%d-%m-%Y %H:%M:%S')
    bar = st.progress(0, text='Menyiapkan model…')
    try:
        for i, (name, item) in enumerate(inputs):
            image = decode(item.read_bytes() if source == 'Foto proyek' else item.getvalue())
            for model in models:
                result, annotated = detect(image, model, conf, classes)
                record('web', name, conf, classes, result)
                rows.append(summary(name, result, classes, conf))
                buf = BytesIO()
                annotated.save(buf, format='PNG')
                previews[i, model] = buf.getvalue()
                bar.progress(len(rows)/(len(inputs)*len(models)), text=f'{name} · {model}')
    except Exception as err:
        st.error(f'Gagal memproses {name}. {err}')
    else:
        st.session_state.output = rows, previews, start
        st.session_state.signature = signature
    finally:
        bar.empty()

if 'output' in st.session_state:
    rows, previews, start = st.session_state.output
    st.caption(f'NIM 310123023818  ·  {start}  ·  {len(inputs)} foto')
    idx = st.selectbox('Tinjau foto', range(len(inputs)), format_func=lambda j: inputs[j][0])
    name, item = inputs[idx]
    cols = st.columns(len(models)+1)
    cols[0].image(decode(item.read_bytes() if source == 'Foto proyek' else item.getvalue()), caption='Asli', width='stretch')
    for col, model in zip(cols[1:], models):
        col.image(previews[idx, model], caption=model.upper(), width='stretch')
        col.download_button('Unduh PNG', previews[idx, model], f'{model}_{idx+1}.png', 'image/png')
    frame = pd.DataFrame(rows)
    st.subheader('Ringkasan deteksi')
    chart, table = st.columns(2)
    chart.bar_chart(frame.groupby('model')[classes].sum().T, stack=False, height=230)
    table.dataframe(frame.groupby('model').agg(kotak=('total','sum'), rata_ms=('inferensi_ms','mean')).round(2))
    table.caption('Waktu rata-rata inferensi per gambar dalam milidetik, di luar pemuatan model.')
    st.dataframe(frame, hide_index=True, width='stretch')
    st.download_button('Unduh rekap CSV', to_csv(rows), 'rekap_eksperimen.csv', 'text/csv')
