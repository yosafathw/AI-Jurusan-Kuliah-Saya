# AI Jurusan Kuliah Saya

![Aplikasi AI Jurusan Kuliah Saya]

Aplikasi berbasis web ini dirancang untuk membantu siswa dan orang tua menemukan rekomendasi jurusan kuliah yang paling sesuai, dengan memanfaatkan kekuatan AI generatif. Aplikasi ini menganalisis nilai rapor dan preferensi mata pelajaran, lalu memberikan rekomendasi jurusan yang relevan.

## Fitur Utama

- **Ekstraksi PDF Pintar:** Unggah halaman utama rapor dalam format PDF (baik teks maupun hasil pindaian), dan aplikasi akan mengekstrak data nilai mata pelajaran secara otomatis menggunakan teknologi **OCR**.
- **Analisis Mendalam:** Aplikasi akan memproses data nilai akademis dan preferensi pribadi Anda (seberapa suka Anda pada setiap mata pelajaran).
- **Rekomendasi AI Cerdas:** Menggunakan model bahasa besar (LLM) untuk menganalisis data Anda dan memberikan rekomendasi jurusan yang spesifik.
- **Antarmuka Pengguna Sederhana:** Aplikasi dibuat dengan Streamlit, memastikan pengalaman pengguna yang intuitif dan mudah digunakan.
- **Pilihan Bahasa:** Analisis AI dapat menggunakan bahasa Inggris (diterjemahkan dari dan ke bahasa Indonesia oleh sistem) atau bahasa Indonesia.

## Cara Menggunakan

1.  **Siapkan OpenRouter API Key**: Aplikasi ini menggunakan layanan OpenRouter. Anda perlu mendapatkan API Key di [https://openrouter.ai/keys](https://openrouter.ai/keys).
2.  **Jalankan Aplikasi**: Setelah instalasi selesai, buka terminal Anda di folder proyek dan jalankan perintah:
    ```bash
    streamlit run app.py
    ```
3.  **Unggah Rapor**: Unggah file PDF rapor Anda atau masukkan data nilai secara manual. Pastikan formatnya `Mata Pelajaran: Nilai`.
4.  **Opsi Lain**: Bisa juga dengan memasukkan nilai secara manual di kolom input
5.  **Atur Preferensi**: Gunakan *slider* yang disediakan untuk menunjukkan seberapa besar minat Anda pada setiap mata pelajaran (skala 1-10).
6.  **Dapatkan Rekomendasi**: Klik tombol "Request Rekomendasi" dan AI akan memberikan tiga pilihan jurusan terbaik untuk Anda.

## Instalasi

### Persyaratan

Pastikan Anda telah menginstal [Python 3.11](https://www.python.org/downloads/) atau versi yang lebih baru.

### Langkah-langkah

1.  **Klon Repositori** (jika ada, kalau belum ada, abaikan)
    ```bash
    git clone [https://github.com/yosafathw/AI-Jurusan-Kuliah-Saya/]
    cd [NAMA_FOLDER_PROYEK]
    ```

2.  **Instal Dependensi**
    Pastikan Anda memiliki file `requirements.txt` yang berisi daftar pustaka di atas. Lalu, jalankan perintah ini di terminal:
    ```bash
    pip install -r requirements.txt
    ```

## Tentang Pengembang: Yosafat Hans Wijaya

Aplikasi ini dibuat sebagai bagian dari proyek akhir untuk kursus UI/UX Python di Ruangguru Skill Academy.