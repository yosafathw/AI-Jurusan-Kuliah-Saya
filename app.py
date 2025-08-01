import streamlit as st
import fitz
import easyocr
import requests
import json
from langdetect import detect, DetectorFactory
from transformers import pipeline
from PIL import Image
import numpy as np


st.set_page_config(
    page_title="AI Jurusan Kuliah Saya",
    layout="centered"
)

if "skor_mapel" not in st.session_state:
    st.session_state.skor_mapel = {}
if "aiinput_rapor" not in st.session_state:
    st.session_state.aiinput_rapor = None
if "aiinput_suka" not in st.session_state:
    st.session_state.aiinput_suka = None
if "terjemahan" not in st.session_state:
    st.session_state.terjemahan = False
if "model_terjemah" not in st.session_state:
    st.session_state.model_terjemah = False
    st.session_state.id_to_en = None
    st.session_state.en_to_id = None
if "show_sliders" not in st.session_state:
    st.session_state.show_sliders = False
if "show_fillrapor" not in st.session_state:
    st.session_state.show_fillrapor = False
if "show_fillmanual" not in st.session_state:
    st.session_state.show_fillmanual = True
if "lines" not in st.session_state:
    st.session_state.lines = []
if "extracted_text" not in st.session_state:
    st.session_state.extracted_text = []
if "is_indonesian" not in st.session_state:
    st.session_state.is_indonesian = False
if "detected_lang" not in st.session_state:
    st.session_state.detected_lang = False

@st.cache_resource
def load_translation_models():
    id_to_en = pipeline("translation", model="Helsinki-NLP/opus-mt-id-en")
    en_to_id = pipeline("translation", model="Helsinki-NLP/opus-mt-en-id")
    st.session_state.model_terjemah = True
    st.success("Model Terjemahan Berhasil Dimuat!")
    return id_to_en, en_to_id

@st.cache_resource
def load_ocr_reader():
    with st.spinner("Memuat model OCR...."):
        return easyocr.Reader(['en', 'id'])

def get_rekomendasi(command_payload, model_name, api_key):
    if not api_key:
        st.error("API Key tidak diberikan. Masukkan di sidebar.", icon="🚨")
        return None
    try:
        response = requests.post(
            url="https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}"
            },
            data=json.dumps({
                "model": model_name,
                "messages": command_payload,
            })
        )
        response.raise_for_status()
        return response.json()['choices'][0]['message']['content']
    except requests.exceptions.RequestException as e:
        st.error(f"Gagal terhubung ke API: {e}", icon="🔥")
    except Exception as e:
        st.error(f"Terjadi kesalahan: {e}", icon="👎")
    return None

st.title("Deteksi Jurusan Kuliah Untukmu")
st.header("Selamat Datang di Aplikasi Penentuan Jurusan Kuliah dengan AI")
st.write("Nirsangkal Privasi:  Data rapor pengguna akan diproses oleh AI")

with st.sidebar:
    api_key_input = st.text_input(
            "OpenRouter API Key",
            type="password",
            placeholder="sk-or-v1-...",
            help="Dapatkan API key Anda di https://openrouter.ai/keys"
        )
uploaded_file = st.file_uploader("Unggah halaman utama rapor Anda (PDF)", type=["pdf"])
extracted_text = ""

if uploaded_file is not None:
    # Membaca PDF
    if st.button("Analisa PDF Rapor"):
        pdf_bytes = uploaded_file.read()
        with st.spinner("Mengekstrak PDF dengan OCR"):
            try:
                reader = load_ocr_reader() # Memuat model easyocr
                with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
                    for page in doc:
                        page_text = page.get_text()
                        if not page_text.strip():
                            st.info(f"Halaman {page.number + 1} tidak memiliki teks terstruktur. Melakukan OCR...")
                            pix = page.get_pixmap()
                            img_array = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
                            results = reader.readtext(img_array, detail=0) # detail=0 untuk mendapatkan list of strings
                            page_text = " ".join(results) # Gabungkan hasil menjadi satu string
                        extracted_text += page_text + "\n\n" # Tambahkan teks dari halaman ke total
            except Exception as e:
                st.error(f"Gagal memproses file. Error: {e}")
        extracted_text = ""
        st.session_state.extracted_text = extracted_text
        st.session_state.show_fillmanual = False
        st.session_state.show_fillrapor = True
else:
    st.session_state.show_fillmanual = True
    st.session_state.show_fillrapor = False

if st.session_state.show_fillmanual:
    st.markdown ("Input manual mata pelajaran dan nilai baris per baris. Contoh:'Matematika: 90' ")
    st.session_state.isi_rapor = st.text_area("Teks Mata Pelajaran")

if st.session_state.show_fillrapor:
    st.write("Pratinjau Teks Rapor yang Diekstrak:")
    st.markdown ("Hapus teks selain mata pelajaran dan nilai. Input mata pelajaran baris per baris. Contoh:'Matematika: 90' ")
    st.session_state.isi_rapor = st.text_area("Teks Rapor", value= st.session_state.extracted_text)    


if st.button("Konfirmasi Mata Pelajaran dan Nilai"):
        st.session_state.aiinput_suka = {}
        st.session_state.lines = st.session_state.isi_rapor.strip().split('\n')
        skor_mapel ={}
        st.session_state.show_sliders = True

if st.session_state.show_sliders:
    st.write("Preferensi Mata Pelajaran (1 tidak disukai, 10 disukai)")
    for line in st.session_state.lines:
        if ":" in line:
            mapel = line.split(':')[0].strip()
            st.session_state.skor_mapel[mapel] = st.slider(f"Seberapa saya suka pelajaran {mapel}", 0, 10, 5,key=f"slider_{mapel.replace(' ', '_').lower()}")
    
if st.session_state.isi_rapor:
    st.session_state.detected_lang = detect(st.session_state.isi_rapor)
    st.session_state.is_indonesian = (st.session_state.detected_lang == 'id')
        
if st.session_state.is_indonesian:
    st.info("Input terdeteksi dalam Bahasa Indonesia.")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Terjemahkan ke Bahasa Inggris untuk analisis AI yang lebih baik"):
            if not st.session_state.model_terjemah:
                st.session_state.id_to_en, st.session_state.en_to_id = load_translation_models()
                with st.spinner("Menerjemahkan rapor ke Bahasa Inggris..."):
                    st.session_state.aiinput_rapor = st.session_state.id_to_en(st.session_state.isi_rapor)[0]['translation_text']
                    suka_string = ", ".join([f"{k}:{v}" for k,v in st.session_state.skor_mapel.items()])
                    st.session_state.aiinput_suka = st.session_state.id_to_en(suka_string)[0]['translation_text']
                st.success("Terjemahan selesai.")
                st.session_state.terjemahan = True
                st.text_area("Pratinjau Terjemahan (English)", st.session_state.aiinput_rapor)
                st.text_area("Pratinjau Preferensi (English)", st.session_state.aiinput_suka)
    with col2:
        if st.button ("Proses dalam Bahasa Indonesia"):
            st.info(f"Teks rapor terdeteksi dalam Bahasa Indonesia. Akan langsung digunakan untuk analisis.")
            st.session_state.aiinput_rapor = st.session_state.isi_rapor
            st.session_state.aiinput_suka = ", ".join([f"{k}: {v}" for k,v in  st.session_state.skor_mapel.items()])
            st.session_state.terjemahan = False
            st.text_area("Pratinjau Terjemahan (Indonesia)", st.session_state.aiinput_rapor)
            st.text_area("Pratinjau Preferensi (Indonesia)", st.session_state.aiinput_suka)
else:
    st.info(f"Teks rapor terdeteksi dalam Bahasa {st.session_state.detected_lang}. Akan langsung digunakan untuk analisis.")
    st.session_state.aiinput_rapor = st.session_state.isi_rapor
    st.session_state.aiinput_suka = ", ".join([f"{k}: {v}" for k,v in  st.session_state.skor_mapel.items()])
    st.session_state.terjemahan = False

if st.button("Request Rekomendasi"):
    if st.session_state.aiinput_rapor and st.session_state.aiinput_suka is not None:
        with st.spinner("Mengirim informasi ke AI dan mencari rekomendasi"):
            if st.session_state.terjemahan or st.session_state.detected_lang == ("en"):
                user_prompt= f"Hi Gemini, please recommend me three best university major, considering my academic scores are {st.session_state.aiinput_rapor} and my subject preferences (higher score means I like better) are {st.session_state.aiinput_suka}."
            else:
                user_prompt= f"Hai Gemini, tolong berikan saya tiga rekomendasi jurusan kuliah, mempertimbangkan nilai akademis saya {st.session_state.aiinput_rapor} dan preferensi subyek favorit saya (makin tinggi nilai berarti makin suka) adalah {st.session_state.aiinput_suka}."
        
        payload = [{"role":"user", "content": user_prompt}]
        hasil = get_rekomendasi(
        api_key= api_key_input,
        command_payload = payload,
        model_name= "cognitivecomputations/dolphin-mistral-24b-venice-edition:free"
        )
        
        if hasil and hasil.strip():
            if not st.session_state.model_terjemah:
                st.session_state.id_to_en, st.session_state.en_to_id = load_translation_models()
                with st.spinner("Menerjemahkan rekomendasi ke Bahasa Indonesia"):
                    terjemahan = st.session_state.en_to_id(hasil)
                    if terjemahan:
                        hasilindo = st.session_state.en_to_id([hasil])[0]['translation_text']
                        st.success("Rekomendasi berhasil didapatkan dan diterjemahkan!")
                        st.markdown("---")
                        st.subheader("Rekomendasi Jurusan Kuliah:")
                        st.markdown(hasilindo)
                    else:
                        st.error("Gagal mendapat respon dari AI")
            else:
                st.success("Rekomendasi berhasil didapatkan!")
                st.markdown("---")
                st.subheader("Rekomendasi Jurusan Kuliah:")
                st.markdown(hasil)                
        else:
            st.error("Gagal mendapatkan respons dari AI.")
    else:
        st.warning("Belum ada input Mata Pelajaran, Nilai, dan Preferensi. Silahkan input sesuai ketentuan")