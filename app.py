from flask import Flask, render_template, request, redirect, url_for, flash, send_from_directory
from searcher import Searcher
from utils import save_uploaded_file
import os

# ==============================
#   KONFIGURASI DASAR
# ==============================
app = Flask(__name__)
app.secret_key = "replace-with-a-secure-secret"

BASE_DIR = os.path.dirname(__file__)
DOCS_DIR = os.path.join(BASE_DIR, "data", "docs")
MODELS_DIR = os.path.join(BASE_DIR, "models")

# Pastikan folder ada
os.makedirs(DOCS_DIR, exist_ok=True)
os.makedirs(MODELS_DIR, exist_ok=True)

# Inisialisasi Searcher
searcher = Searcher(models_dir=MODELS_DIR, docs_dir=DOCS_DIR)

# ==============================
#   ROUTES
# ==============================

@app.route("/")
def index():
    """Halaman utama — form pencarian."""
    return render_template("index.html")


@app.route("/search", methods=["GET", "POST"])
def search():
    """Melakukan pencarian dokumen"""
    q = request.values.get("q", "").strip()
    if not q:
        flash("Masukkan query terlebih dahulu", "warning")
        return redirect(url_for("index"))

    results = searcher.search(q, top_k=20)

    if not results:
        flash("Tidak ditemukan dokumen yang sesuai.", "info")

    return render_template("results.html", query=q, results=results)



@app.route("/upload", methods=["GET", "POST"])
def upload():
    """Unggah dokumen baru dan rebuild index."""
    if request.method == "POST":
        f = request.files.get("file")
        if not f:
            flash("Tidak ada file yang diunggah.", "danger")
            return redirect(request.url)

        filename = f.filename.lower()
        if not (filename.endswith(".txt") or filename.endswith(".pdf")):
            flash("Hanya mendukung file .txt dan .pdf", "danger")
            return redirect(request.url)

        # Simpan dan rebuild index
        saved_path = save_uploaded_file(f, DOCS_DIR)
        flash(f"File '{os.path.basename(saved_path)}' berhasil diunggah.", "success")
        searcher.rebuild_index()
        return redirect(url_for("index"))

    return render_template("upload.html")


@app.route("/reindex")
def reindex():
    """Bangun ulang seluruh index dokumen."""
    searcher.rebuild_index()
    flash("Index berhasil diperbarui.", "info")
    return redirect(url_for("index"))


@app.route("/docs")
def list_docs():
    """Tampilkan semua dokumen."""
    files = []
    for fname in sorted(os.listdir(DOCS_DIR)):
        if fname.lower().endswith((".txt", ".pdf")):
            files.append(fname)
    return render_template("docs.html", files=files)


@app.route("/docs/<path:filename>")
def serve_doc(filename):
    """Kirim file ke browser (download atau tampil)."""
    file_path = os.path.join(DOCS_DIR, filename)
    if not os.path.exists(file_path):
        flash("Dokumen tidak ditemukan.", "danger")
        return redirect(url_for("list_docs"))
    return send_from_directory(DOCS_DIR, filename)


# ==============================
#   FITUR BARU — LIHAT DOKUMEN
# ==============================
@app.route("/view/<path:filename>")
def view_doc(filename):
    """Menampilkan isi dokumen"""
    file_path = os.path.join(DOCS_DIR, filename)
    if not os.path.exists(file_path):
        flash("Dokumen tidak ditemukan.", "danger")
        return redirect(url_for("index"))

    if filename.lower().endswith(".pdf"):
        return send_from_directory(DOCS_DIR, filename)
    elif filename.lower().endswith(".txt"):
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
        return render_template("view_text.html", filename=filename, content=content)

    flash("Format file tidak didukung.", "warning")
    return redirect(url_for("index"))



# ==============================
#   MAIN PROGRAM
# ==============================
if __name__ == "__main__":
    app.run(debug=True)
