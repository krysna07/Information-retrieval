"""Membangun index: membaca semua .txt di data/docs, membuat TF-IDF matrix, menyimpan vectorizer + matrix + metadata."""
import os
import json
from sklearn.feature_extraction.text import TfidfVectorizer
import joblib

BASE_DIR = os.path.dirname(__file__)
DOCS_DIR = os.path.join(BASE_DIR, 'data', 'docs')
MODELS_DIR = os.path.join(BASE_DIR, 'models')

VECTOR_PATH = os.path.join(MODELS_DIR, 'vectorizer.joblib')
MATRIX_PATH = os.path.join(MODELS_DIR, 'doc_matrix.joblib')
META_PATH = os.path.join(MODELS_DIR, 'docs_meta.json')


def read_docs(docs_dir=DOCS_DIR):
    docs = []
    meta = []
    for fname in sorted(os.listdir(docs_dir)):
        if not fname.lower().endswith('.txt'):
            continue
        path = os.path.join(docs_dir, fname)
        with open(path, 'r', encoding='utf-8') as f:
            text = f.read()
        docs.append(text)
        meta.append({'id': fname, 'path': path})
    return docs, meta


def build_and_save(docs_dir=DOCS_DIR, models_dir=MODELS_DIR):
    os.makedirs(models_dir, exist_ok=True)
    docs, meta = read_docs(docs_dir)

    if len(docs) == 0:
        print('Tidak ada dokumen di', docs_dir)
        return

    # Buat model TF-IDF
    vectorizer = TfidfVectorizer(
        max_df=0.85, min_df=1, ngram_range=(1, 2), stop_words='english'
    )
    matrix = vectorizer.fit_transform(docs)

    # Simpan hasil index
    joblib.dump(vectorizer, VECTOR_PATH)
    joblib.dump(matrix, MATRIX_PATH)
    with open(META_PATH, 'w', encoding='utf-8') as f:
        json.dump(meta, f, indent=2)

    print('Index tersimpan ke', models_dir)


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--rebuild', action='store_true', help='Rebuild index dari data/docs')
    args = parser.parse_args()

    build_and_save()
