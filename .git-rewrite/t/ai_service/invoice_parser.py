from .pdf_converter import pdf_to_images
from .ocr_engine import run_ocr
from .field_extractor import extract_fields
import cv2


def parse_invoice(file):

    images = []

    if file.lower().endswith(".pdf"):
        images = pdf_to_images(file)

    else:
        img = cv2.imread(file)
        images = [img]

    full_text = ""

    for img in images:
        text = run_ocr(img)
        full_text += text

    fields = extract_fields(full_text)

    return fields