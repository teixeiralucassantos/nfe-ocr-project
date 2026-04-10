from __future__ import annotations

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

APP_NAME = os.getenv("APP_NAME", "OCR e Extração Estruturada de NF-e Públicas")
APP_ENV = os.getenv("APP_ENV", "development")
API_HOST = os.getenv("API_HOST", "0.0.0.0")
API_PORT = int(os.getenv("API_PORT", "8000"))

DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{(BASE_DIR / 'nfe.db').as_posix()}")
OCR_PROVIDER = os.getenv("OCR_PROVIDER", "tesseract").lower()
TESSERACT_CMD = os.getenv("TESSERACT_CMD", "tesseract")

INPUT_XML_DIR = Path(os.getenv("INPUT_XML_DIR", BASE_DIR / "data/raw/xml"))
INPUT_PDF_DIR = Path(os.getenv("INPUT_PDF_DIR", BASE_DIR / "data/raw/pdfs"))
INPUT_IMAGE_DIR = Path(os.getenv("INPUT_IMAGE_DIR", BASE_DIR / "data/raw/images"))
INTERIM_DIR = Path(os.getenv("INTERIM_DIR", BASE_DIR / "data/interim"))
OUTPUT_DIR = Path(os.getenv("OUTPUT_DIR", BASE_DIR / "data/processed"))
LOG_DIR = Path(os.getenv("LOG_DIR", BASE_DIR / "logs"))

SUPPORTED_IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp"}
SUPPORTED_OCR_EXTENSIONS = {".pdf"} | SUPPORTED_IMAGE_EXTENSIONS
SUPPORTED_XML_EXTENSIONS = {".xml"}


def ensure_directories() -> None:
    for directory in [INPUT_XML_DIR, INPUT_PDF_DIR, INPUT_IMAGE_DIR, INTERIM_DIR, OUTPUT_DIR, LOG_DIR]:
        directory.mkdir(parents=True, exist_ok=True)