import os
import json
import joblib
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from PyPDF2 import PdfReader
from docx import Document  # untuk membaca .docx


class Searcher:
    def __init__(self, models_dir="models", docs_dir="data/docs"):
        self.models_dir = models_dir
        self.docs_dir = docs_dir
        os.makedirs(self.models_dir, exist_ok=True)
        os.makedirs(self.docs_dir, exist_ok=True)

        self.vectorizer_path = os.path.join(self.models_dir, "vectorizer.joblib")
        self.matrix_path = os.path.join(self.models_dir, "doc_matrix.joblib")
        self.meta_path = os.path.join(self.models_dir, "docs_meta.json")

        # Muat model jika sudah ada, jika belum buat baru
        if (
            os.path.exists(self.vectorizer_path)
            and os.path.exists(self.matrix_path)
            and os.path.exists(self.meta_path)
        ):
            self.vectorizer = joblib.load(self.vectorizer_path)
            self.doc_matrix = joblib.load(self.matrix_path)
            self.docs_meta = json.load(open(self.meta_path, "r", encoding="utf-8"))
        else:
            print("⚠️ Index belum ada, membuat dari awal...")
            self.rebuild_index()

    # ==============================
    # Membaca berbagai jenis file
    # ==============================
    def _read_file(self, filepath):
        ext = filepath.lower().split(".")[-1]
        text = ""

        try:
            if ext == "pdf":
                reader = PdfReader(filepath)
                for page in reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + " "

            elif ext == "docx":
                doc = Document(filepath)
                for para in doc.paragraphs:
                    text += para.text + " "

            elif ext == "doc":
                # DOC lama dibaca via antiword (jika tersedia)
                try:
                    import subprocess
                    output = subprocess.check_output(["antiword", filepath])
                    text = output.decode("utf-8", errors="ignore")
                except Exception:
                    print(f"⚠️ Gagal membaca DOC: {filepath}")

            elif ext in ["txt", "pcr", "emc", "ooc", "tcp"]:
                with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                    text = f.read()

            else:
                print(f"❌ Format {ext} tidak dikenali, dilewati.")
                return ""

        except Exception as e:
            print(f"❌ Gagal membaca {filepath}: {e}")

        return text.strip()

    # ==============================
    # Membangun index TF-IDF
    # ==============================
    def rebuild_index(self):
        print("🔄 Membangun ulang index...")
        docs, meta = [], []

        for fname in sorted(os.listdir(self.docs_dir)):
            path = os.path.join(self.docs_dir, fname)
            if os.path.isfile(path):
                content = self._read_file(path)
                if content:
                    combined_text = f"{fname.replace('_', ' ')} {content}"
                    docs.append(combined_text)
                    meta.append({"id": fname, "path": path})

        if not docs:
            print("⚠️ Tidak ada dokumen untuk diindeks.")
            return

        self.vectorizer = TfidfVectorizer(
            lowercase=True,
            ngram_range=(1, 2),
            max_df=0.95
        )
        self.doc_matrix = self.vectorizer.fit_transform(docs)
        self.docs_meta = meta

        joblib.dump(self.vectorizer, self.vectorizer_path)
        joblib.dump(self.doc_matrix, self.matrix_path)
        json.dump(self.docs_meta, open(self.meta_path, "w", encoding="utf-8"), indent=2)

        print(f"✅ Index selesai dibuat ({len(docs)} dokumen).")

    # ==============================
    # Fungsi pencarian
    # ==============================
    def search(self, query, top_k=10, min_score=0.01):
        if not hasattr(self, "vectorizer") or not hasattr(self, "doc_matrix"):
            print("❌ Index belum siap.")
            return []

        query_vec = self.vectorizer.transform([query])
        scores = cosine_similarity(query_vec, self.doc_matrix).flatten()
        ranked = np.argsort(scores)[::-1]

        results = []
        for idx in ranked[:top_k]:
            score = float(scores[idx])
            if score >= min_score:
                results.append({
                    "id": self.docs_meta[idx]["id"],
                    "path": self.docs_meta[idx]["path"],
                    "score": round(score, 4)
                })

        print(f"🔍 Ditemukan {len(results)} hasil relevan.")
        return results
