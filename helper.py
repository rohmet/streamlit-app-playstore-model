import os
import re
import json
import string
import pandas as pd
import numpy as np
import joblib
import nltk
from nltk.tokenize import word_tokenize
from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
import streamlit as st

# Setup NLTK resources quietly
@st.cache_resource
def setup_nltk():
    try:
        nltk.data.find('tokenizers/punkt')
    except LookupError:
        nltk.download('punkt', quiet=True)
    try:
        nltk.data.find('tokenizers/punkt_tab')
    except LookupError:
        nltk.download('punkt_tab', quiet=True)

setup_nltk()

# Cache loading assets
@st.cache_data
def load_text_assets():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    
    # 1. Load Slang Dict
    slang_path = os.path.join(base_dir, 'data', 'combined_slang_words.txt')
    slang_dict = {}
    if os.path.exists(slang_path):
        with open(slang_path, 'r', encoding='utf-8') as f:
            try:
                slang_dict = json.load(f)
            except Exception as e:
                st.error(f"Error loading slang words: {e}")
            
    # 2. Load Stopwords
    stopwords_path = os.path.join(base_dir, 'data', 'combined_stop_words.txt')
    stopword_indo = set()
    if os.path.exists(stopwords_path):
        with open(stopwords_path, 'r', encoding='utf-8') as f:
            stopword_indo = set([line.strip() for line in f if line.strip()])
            
    # 3. Load Lexicon
    pos_path = os.path.join(base_dir, 'data', 'positive.tsv')
    neg_path = os.path.join(base_dir, 'data', 'negative.tsv')
    lexicon = {}
    if os.path.exists(pos_path) and os.path.exists(neg_path):
        try:
            pos_df = pd.read_csv(pos_path, sep='\t')
            neg_df = pd.read_csv(neg_path, sep='\t')
            # 1. Sum up duplicate weights to resolve conflict heuristic
            for _, row in pos_df.iterrows():
                w = str(row['word']).lower()
                lexicon[w] = lexicon.get(w, 0.0) + float(row['weight'])
            for _, row in neg_df.iterrows():
                w = str(row['word']).lower()
                lexicon[w] = lexicon.get(w, 0.0) + float(row['weight'])
                
            # 2. Apply domain-specific overrides for high-accuracy Kopken ABSA
            LEXICON_OVERRIDES = {
                'ramah': 5.0,
                'senyum': 3.0,
                'baik': 4.0,
                'sopan': 4.0,
                'cepat': 4.0,
                'enak': 5.0,
                'lezat': 5.0,
                'mantap': 5.0,
                'manis': 3.0,
                'murah': 3.0,
                'bersih': 4.0,
                'nyaman': 4.0,
                'cozy': 4.0,
                'adem': 3.0,
                'cocok': 4.0,
                'bagus': 4.0,
                'mahal': -3.0,
                'lambat': -3.0,
                'lama': -3.0,
                'tunggu': -1.0,
                'antri': -2.0,
                'hambar': -3.0,
                'pahit': -2.0,
                'kotor': -4.0,
                'habis': -3.0,
                'kosong': -3.0,
                'stok': -1.0,
                'kurang': -2.0,
                'kecewa': -4.0,
                'kesel': -4.0,
                'lelet': -3.0,
                'jutek': -4.0,
                'galak': -4.0,
                'cuek': -3.0,
                'jorok': -4.0
            }
            for w, val in LEXICON_OVERRIDES.items():
                lexicon[w] = val
        except Exception as e:
            st.error(f"Error loading sentiment lexicon: {e}")
            
    return slang_dict, stopword_indo, lexicon

@st.cache_resource
def load_models():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    model_path = os.path.join(base_dir, 'weights', 'aspect_classifier_svm.pkl')
    vectorizer_path = os.path.join(base_dir, 'weights', 'tfidf_vectorizer_aspect.pkl')
    
    aspect_model = None
    tfidf_vectorizer = None
    
    if os.path.exists(model_path) and os.path.exists(vectorizer_path):
        try:
            aspect_model = joblib.load(model_path)
            tfidf_vectorizer = joblib.load(vectorizer_path)
        except Exception as e:
            st.error(f"Error loading ML models: {e}")
        
    return aspect_model, tfidf_vectorizer

@st.cache_resource
def get_stemmer():
    factory = StemmerFactory()
    return factory.create_stemmer()

# Aspect keywords config
ASPECT_KEYWORDS = {
    'aspek_rasa': ['kopi', 'minuman', 'rasa', 'enak', 'pahit', 'manis', 'es', 'susu', 'roti', 'menu', 'cup', 'kualitas', 'asin', 'gurih', 'cokelat', 'latte', 'matcha', 'boba', 'tawar', 'encer', 'pekat', 'panas', 'dingin'],
    'aspek_harga': ['harga', 'mahal', 'murah', 'promo', 'diskon', 'cashback', 'ovo', 'gopay', 'shopeepay', 'worth', 'saku', 'pas', 'hemat', 'paket', 'pahe', 'mehong'],
    'aspek_pelayanan': ['pelayanan', 'layan', 'kasir', 'barista', 'staff', 'karyawan', 'ramah', 'sopan', 'jutek', 'galak', 'cuek', 'etika', 'respect', 'sapa', 'senyum', 'baik', 'mbak', 'mas'],
    'aspek_kecepatan': ['lama', 'cepat', 'antri', 'nunggu', 'lambat', 'tunggu', 'antrean', 'gercep', 'lelet', 'durasi', 'menit', 'jam', 'kelewat'],
    'aspek_kebersihan': ['bersih', 'kotor', 'toilet', 'tempat', 'nyaman', 'ac', 'meja', 'kursi', 'suasana', 'rapi', 'cozy', 'wfc', 'colokan', 'colok', 'sejuk', 'dingin', 'berisik', 'luas', 'sempit', 'sofa'],
    'aspek_stok': ['habis', 'stok', 'menu', 'sedia', 'kosong', 'varian', 'kehabisan', 'ready', 'sold', 'out'],
    'aspek_aplikasi': ['app', 'aplikasi', 'grab', 'gojek', 'gofood', 'grabfood', 'order', 'pesan', 'sistem', 'pickup', 'kiosk', 'kks', 'down', 'error', 'apk']
}

def clean_noise(text):
    if not isinstance(text, str):
        return ""
    text = re.sub(r'\.{2,}\s*Lainnya', '', text)
    text = re.sub(r'@[A-Za-z0-9_]+', '', text)
    text = re.sub(r'#[A-Za-z0-9_]+', '', text)
    text = re.sub(r'\bRT\b', '', text)
    text = re.sub(r'https?://\S+|www\.\S+', '', text)
    text = re.sub(r'\d+', '', text)
    text = text.replace('\n', ' ')
    text = text.encode('ascii', 'ignore').decode('ascii')
    text = text.translate(str.maketrans('', '', string.punctuation))
    text = ' '.join(text.split())
    return text.lower()

def preprocess_review(text, slang_dict, stopword_indo, stemmer):
    cleaned = clean_noise(text)
    if not cleaned:
        return ""
    tokens = word_tokenize(cleaned)
    normalized = [slang_dict.get(t, t) for t in tokens]
    filtered = [t for t in normalized if t not in stopword_indo]
    
    stemmed = []
    for t in filtered:
        if t:
            stemmed.append(stemmer.stem(t))
    return ' '.join(stemmed)

def split_into_clauses(text):
    if not isinstance(text, str):
        return []
    parts = re.split(r'[.,;!?\n]+', text)
    clauses = []
    for p in parts:
        subparts = re.split(r'\b(tapi|namun|tetapi|sedangkan|padahal|meskipun|walaupun|lalu|kemudian)\b', p, flags=re.IGNORECASE)
        clauses.extend([sp.strip() for sp in subparts if sp.strip()])
    return clauses

def get_sentiment_for_clause(clause_text, lexicon):
    words = str(clause_text).lower().split()
    score = sum(lexicon.get(w, 0.0) for w in words)
    if score > 0:
        return 'POSITIVE', score
    elif score < 0:
        return 'NEGATIVE', score
    else:
        return 'NEUTRAL', score

def predict_single_absa(raw_review):
    # Load all models and tools
    slang_dict, stopword_indo, lexicon = load_text_assets()
    aspect_model, tfidf_vectorizer = load_models()
    stemmer = get_stemmer()
    
    # Preprocess
    text_clean = preprocess_review(raw_review, slang_dict, stopword_indo, stemmer)
    
    # Check aspects
    aspect_cols = list(ASPECT_KEYWORDS.keys())
    pred_aspects = np.zeros(len(aspect_cols), dtype=int)
    
    # Use model if loaded, otherwise fallback to keyword matching
    if aspect_model is not None and tfidf_vectorizer is not None and text_clean:
        try:
            features = tfidf_vectorizer.transform([text_clean])
            pred_aspects = aspect_model.predict(features)[0]
        except Exception:
            # Fallback to keyword matching on clean text
            text_lower = text_clean.lower()
            for idx, (aspect, kws) in enumerate(ASPECT_KEYWORDS.items()):
                if any(kw in text_lower for kw in kws):
                    pred_aspects[idx] = 1
    else:
        # Fallback to keyword matching on raw review
        text_lower = raw_review.lower()
        for idx, (aspect, kws) in enumerate(ASPECT_KEYWORDS.items()):
            if any(kw in text_lower for kw in kws):
                pred_aspects[idx] = 1

    # Sentimen per-aspek
    clauses = split_into_clauses(raw_review)
    results = {}
    
    for idx, aspect in enumerate(aspect_cols):
        aspect_short = aspect.replace('aspek_', '')
        if pred_aspects[idx] == 1:
            kws = ASPECT_KEYWORDS[aspect]
            # Temukan klausa yang mengandung keyword aspek
            matched_clauses = [c for c in clauses if any(kw in c.lower() for kw in kws)]
            target_text = " ".join(matched_clauses) if matched_clauses else raw_review
            
            sentiment, score = get_sentiment_for_clause(target_text, lexicon)
            results[aspect_short] = {
                'detected': True,
                'sentiment': sentiment,
                'score': score,
                'clause': target_text
            }
        else:
            results[aspect_short] = {
                'detected': False,
                'sentiment': 'None',
                'score': 0.0,
                'clause': ''
            }
            
    return text_clean, results
