# ☕ Panduan Deployment Kopi Kenangan ABSA Dashboard

Repository ini berisi kode aplikasi dashboard analisis sentimen berbasis aspek (**Aspect-Based Sentiment Analysis - ABSA**) untuk ulasan Kopi Kenangan. Folder ini dirancang agar **mandiri** dan **siap dideploy** langsung ke **Streamlit Community Cloud**.

---

## 📂 Struktur Folder Aplikasi
```text
streamlit_deploy/
├── .streamlit/
│   └── config.toml          # Konfigurasi tema premium (warna & font)
├── data/
│   ├── combined_slang_words.txt
│   ├── combined_stop_words.txt
│   ├── positive.tsv
│   └── negative.tsv
├── weights/
│   ├── aspect_classifier_svm.pkl
│   └── tfidf_vectorizer_aspect.pkl
├── app.py                   # File utama aplikasi Streamlit
├── helper.py                # Modul pemrosesan NLP & Inferensi ABSA
├── requirements.txt         # Daftar pustaka (dependencies) Python
└── README.md                # Panduan deployment ini
```

---

## 🛠️ Uji Coba Secara Lokal (Local Development)

Sebelum melakukan deployment ke internet, pastikan Anda telah mencoba menjalankan aplikasi secara lokal dengan langkah-langkah berikut:

1. **Buka Terminal** dan arahkan ke direktori ini:
   ```bash
   cd "streamlit_deploy"
   ```
2. **Pasang Dependensi:**
   ```bash
   pip install -r requirements.txt
   ```
3. **Jalankan Aplikasi Streamlit:**
   ```bash
   streamlit run app.py
   ```
4. Aplikasi akan otomatis terbuka di browser Anda pada alamat `http://localhost:8501`.

---

## 🚀 Langkah-Langkah Deploy ke Streamlit Community Cloud

Streamlit Community Cloud memungkinkan Anda meng-host aplikasi Streamlit secara gratis langsung dari repositori GitHub.

### Langkah 1: Buat Repositori GitHub Baru
1. Buat repositori baru di GitHub (misal: `kopken-absa-dashboard`).
2. Inisialisasi git di dalam folder **`streamlit_deploy`** (bukan folder project utama, agar folder ini menjadi root repositori Anda):
   ```bash
   git init
   git add .
   git commit -m "Initial commit for Streamlit deployment"
   ```
3. Hubungkan ke repositori GitHub Anda dan unggah kodenya:
   ```bash
   git remote add origin https://github.com/<username-github>/kopken-absa-dashboard.git
   git branch -M main
   git push -u origin main
   ```

### Langkah 2: Deploy di Streamlit Community Cloud
1. Kunjungi [share.streamlit.io](https://share.streamlit.io/) dan masuk menggunakan akun GitHub Anda.
2. Klik tombol **"Create app"** di pojok kanan atas.
3. Di formulir **"Deploy an app"**, isi detail berikut:
   - **Repository:** Pilih repositori yang baru Anda buat (contoh: `<username-github>/kopken-absa-dashboard`).
   - **Branch:** Pilih `main`.
   - **Main file path:** Isi dengan `app.py` (karena `app.py` berada di tingkat paling atas repositori Anda).
4. Klik tombol **"Deploy!"**.

### Langkah 3: Tunggu Proses Instalasi Selesai
Streamlit akan menyiapkan mesin virtual, membaca berkas `requirements.txt`, menginstal pustaka-pustaka seperti `Sastrawi`, `nltk`, `scikit-learn`, dll., lalu meluncurkan aplikasi Anda secara otomatis. Proses ini biasanya memakan waktu 2–5 menit pada peluncuran pertama.

---

## 💡 Keunggulan Desain & Fitur
- **Tombol Contoh Interaktif:** Memudahkan pengujian instan dengan sekali klik untuk berbagai skenario aspek (Rasa, Pelayanan, Harga, Kecepatan, Stok, dan Aplikasi).
- **Aesthetic Kopi Premium:** Tema warna diselaraskan secara dinamis menggunakan `.streamlit/config.toml` dengan sentuhan warna cokelat kopi hangat (*warm coffee*) dan beige.
- **Hybrid Inference:** Menggunakan SVM untuk klasifikasi aspek dan Lexicon Sastrawi/InSet untuk deteksi sentimen level klausa.
