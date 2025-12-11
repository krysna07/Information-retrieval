import os
import uuid
from PyPDF2 import PdfReader

BASE_DIR = os.path.dirname(__file__)
DOCS_DIR = os.path.join(BASE_DIR, 'data', 'docs')


def extract_text_from_pdf(pdf_path):
    """Ekstrak teks dari file PDF."""
    text = ""
    try:
        reader = PdfReader(pdf_path)
        for page in reader.pages:
            text += page.extract_text() or ""
    except Exception as e:
        print(f"Gagal membaca PDF {pdf_path}: {e}")
    return text


def save_uploaded_file(file_storage, target_dir=DOCS_DIR):
    os.makedirs(target_dir, exist_ok=True)
    filename = file_storage.filename.lower()

    # buat nama unik agar tidak overwrite
    uid = uuid.uuid4().hex[:8]
    safe_name = f"{uid}_{filename}"
    save_path = os.path.join(target_dir, safe_name)
    file_storage.save(save_path)

    # Jika PDF → ekstrak teks ke file .txt
    if filename.endswith(".pdf"):
        text = extract_text_from_pdf(save_path)
        txt_path = save_path.replace(".pdf", ".txt")
        with open(txt_path, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"PDF dikonversi menjadi teks: {txt_path}")
        return txt_path  # gunakan file teks untuk indexing
    else:
        return save_path
