import streamlit as st
import helper

# Page Configuration
st.set_page_config(
    page_title="Kopi Kenangan ABSA Dashboard",
    page_icon="☕",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Inject Custom CSS for Premium Design
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap');
    
    /* Font family overrides */
    html, body, [class*="css"], .stTextArea textarea {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
    }
    
    /* Premium Title Container */
    .title-banner {
        background: linear-gradient(135deg, #2e1a0c 0%, #170d06 100%);
        padding: 40px 30px;
        border-radius: 24px;
        color: #f7e6d4;
        margin-bottom: 30px;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.15);
        border: 1px solid rgba(255, 255, 255, 0.05);
        text-align: center;
        position: relative;
    }
    .title-banner h1 {
        font-weight: 800;
        font-size: 2.5rem;
        margin-bottom: 8px;
        letter-spacing: -0.5px;
        color: #f7e6d4;
    }
    .title-banner p {
        font-weight: 400;
        font-size: 1.1rem;
        opacity: 0.9;
        color: #dfcaa7;
    }
    
    /* Result Section Header */
    .section-header {
        font-weight: 700;
        font-size: 1.4rem;
        margin-top: 20px;
        margin-bottom: 15px;
        color: #2e1a0c;
        border-left: 4px solid #8B5A2B;
        padding-left: 10px;
    }
    
    /* Premium Cards */
    .aspect-card {
        background-color: #ffffff;
        border-radius: 16px;
        padding: 20px;
        margin-bottom: 15px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.03);
        transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1);
        border: 1px solid #f0f0f0;
    }
    .aspect-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 12px 30px rgba(0, 0, 0, 0.08);
    }
    
    /* Sentiment Border Highlighting */
    .card-detected-positive {
        border-left: 6px solid #2ecc71;
    }
    .card-detected-negative {
        border-left: 6px solid #e74c3c;
    }
    .card-detected-neutral {
        border-left: 6px solid #f1c40f;
    }
    .card-not-detected {
        border-left: 6px solid #e0e0e0;
        opacity: 0.6;
    }
    
    /* Sentiment Badges */
    .badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin-top: 5px;
    }
    .badge-positive {
        background-color: #e8f8f0;
        color: #27ae60;
    }
    .badge-negative {
        background-color: #fdeaea;
        color: #c0392b;
    }
    .badge-neutral {
        background-color: #fef9e7;
        color: #d4ac0d;
    }
    .badge-none {
        background-color: #f5f5f5;
        color: #7f8c8d;
    }
    
    /* Preprocessed output style */
    .preprocessed-container {
        background-color: #faf8f5;
        border-radius: 12px;
        padding: 15px;
        border: 1px dashed #e6dfd5;
        margin-bottom: 20px;
    }
    .preprocessed-title {
        font-size: 0.85rem;
        font-weight: 700;
        color: #8B5A2B;
        text-transform: uppercase;
        margin-bottom: 5px;
    }
    
    /* Button custom hover styling */
    div.stButton > button {
        background-color: #8B5A2B !important;
        color: white !important;
        border: none !important;
        border-radius: 10px !important;
        padding: 10px 24px !important;
        font-weight: 600 !important;
        transition: all 0.2s ease !important;
    }
    div.stButton > button:hover {
        background-color: #6e4620 !important;
        transform: scale(1.02) !important;
    }
</style>
""", unsafe_allow_html=True)

# Sidebar Design
st.sidebar.markdown("""
<div style="text-align: center; margin-bottom: 20px;">
    <h2 style="color: #2e1a0c; font-weight: 800; font-size: 1.6rem; margin-bottom: 2px;">☕ Kopken ABSA</h2>
    <p style="color: #7f8c8d; font-size: 0.9rem;">Aspect-Based Sentiment Analysis</p>
</div>
""", unsafe_allow_html=True)

st.sidebar.info("""
**Metodologi Hibrida:**
* **Klasifikasi Aspek:** Menggunakan model machine learning *Support Vector Machine* (SVM) berbasis TF-IDF.
* **Analisis Sentimen:** Menggunakan pendekatan berbasis *InSet Lexicon* pada level klausa kalimat untuk mengidentifikasi sentimen per-aspek.
""")

st.sidebar.subheader("Taksonomi & Aspek Utama")
st.sidebar.markdown("""
* 🍖 **RASA**: Kualitas produk kopi, minuman, makanan pendukung.
* 💰 **HARGA**: Nominal, promo, diskon, nilai ekonomis.
* 🤝 **PELAYANAN**: Keramahan barista, kasir, staff gerai.
* ⚡ **KECEPATAN**: Durasi pembuatan pesanan, waktu antre.
* 🧹 **KEBERSIHAN & TEMPAT**: Kenyamanan gerai, AC, kebersihan meja, fasilitas WFC.
* 📦 **STOK**: Ketersediaan produk menu, bahan baku, varian rasa.
* 📱 **APLIKASI**: Pemesanan via aplikasi, sistem pickup, kiosk.
""")

# Main Content
st.markdown("""
<div class="title-banner">
    <h1>Aspect-Based Sentiment Analysis</h1>
    <p>Uji Coba Sentimen Ulasan Kopi Kenangan Secara Real-Time & Interaktif</p>
</div>
""", unsafe_allow_html=True)

# Initial Session State for Text Input Examples
if 'review_input' not in st.session_state:
    st.session_state['review_input'] = ""

# Callback helper for buttons
def set_example_review(text):
    st.session_state['review_input'] = text
    st.session_state['review_area'] = text


# Main Text Area
review_text = st.text_area(
    "Masukkan Teks Ulasan Pelanggan:",
    value=st.session_state['review_input'],
    placeholder="Tulis ulasan tentang Kopi Kenangan di sini...",
    height=150,
    key="review_area"
)

# Update session state with the current text area value
st.session_state['review_input'] = review_text

if st.button("Analisis Sentimen Aspek", key="btn_analyze"):
    if review_text.strip() == "":
        st.warning("Mohon masukkan teks ulasan terlebih dahulu sebelum menekan tombol analisis.")
    else:
        with st.spinner("Sedang memproses teks ulasan..."):
            # Run inference
            text_clean, results = helper.predict_single_absa(review_text)
            
            # Displays original & processed text
            st.markdown(f"""
            <div class="preprocessed-container">
                <div class="preprocessed-title">Hasil Preprocessing (Pembersihan Teks)</div>
                <div style="font-family: monospace; color: #555;">{text_clean if text_clean else '[Teks menjadi kosong/hanya berisi stopword]'}</div>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown('<div class="section-header">Hasil Sentimen Aspek Terdeteksi</div>', unsafe_allow_html=True)
            
            # Count detected aspects
            detected_count = sum(1 for res in results.values() if res['detected'])
            
            if detected_count == 0:
                st.info("Tidak ada aspek khusus yang terdeteksi dalam ulasan ini berdasarkan kata kunci atau model klasifikasi kami.")
            else:
                # Prepare cards grid (2 columns layout)
                col_res1, col_res2 = st.columns(2)
                
                # Layout distribution for grid
                aspects_keys = list(results.keys())
                
                for idx, aspect_key in enumerate(aspects_keys):
                    res = results[aspect_key]
                    aspect_title = aspect_key.upper()
                    
                    # Choose correct column
                    active_col = col_res1 if idx % 2 == 0 else col_res2
                    
                    # Icons mapping
                    icons = {
                        'RASA': '🍖', 'HARGA': '💰', 'PELAYANAN': '🤝',
                        'KECEPATAN': '⚡', 'KEBERSIHAN': '🧹', 'STOK': '📦', 'APLIKASI': '📱'
                    }
                    icon = icons.get(aspect_title, '📍')
                    
                    if res['detected']:
                        sent = res['sentiment']
                        score = res['score']
                        clause = res['clause']
                        
                        card_class = f"card-detected-{sent.lower()}"
                        badge_class = f"badge-{sent.lower()}"
                        
                        active_col.markdown(f"""
                        <div class="aspect-card {card_class}">
                            <div style="display: flex; justify-content: space-between; align-items: center;">
                                <span style="font-weight: 800; font-size: 1.15rem; color: #2e1a0c;">{icon} Aspek {aspect_title}</span>
                                <span class="badge {badge_class}">{sent} ({score:.1f})</span>
                            </div>
                            <p style="margin-top: 12px; font-size: 0.95rem; color: #555555; font-style: italic; border-left: 2px solid #e0e0e0; padding-left: 10px;">
                                Clause: "{clause}"
                            </p>
                        </div>
                        """, unsafe_allow_html=True)
                    else:
                        active_col.markdown(f"""
                        <div class="aspect-card card-not-detected">
                            <div style="display: flex; justify-content: space-between; align-items: center;">
                                <span style="font-weight: 700; font-size: 1.1rem; color: #7f8c8d;">{icon} Aspek {aspect_title}</span>
                                <span class="badge badge-none">Tidak Terdeteksi</span>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                        
st.markdown("---")
st.caption("Aplikasi Sistem Inferensi ABSA - Capstone Project Kelompok.")
