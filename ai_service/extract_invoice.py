import sys
import json
import re
import os

# Disable oneDNN to avoid compatibility issues
os.environ['PADDLE_DISABLE_FAST_OPS'] = '1'
os.environ['FLAGS_new_executor_use_inplace'] = '0'

from paddleocr import PaddleOCR
from .vendor_detector import detect_vendor
from .label_normalizer import normalize_labels

try:
    ocr = PaddleOCR(use_angle_cls=True, lang="en")
except Exception as e:
    # Fallback if initialization fails
    print(f"OCR initialization failed: {e}")
    ocr = PaddleOCR(use_angle_cls=True, lang="en")


def extract_text(file):

    result = ocr.ocr(file)

    text = []

    for line in result:
        for word in line:
            text.append(word[1][0])

    return " ".join(text)


def parse_invoice(file):

    text = extract_text(file)

    vendor = detect_vendor(text)

    data = {
        "vendor": vendor,
        "invoice_number": "",
        "invoice_date": "",
        "total_amount": ""
    }

    tokens = text.split()

    for i, token in enumerate(tokens):

        if token.lower() == "invoice" and i + 1 < len(tokens):
            data["invoice_number"] = tokens[i + 1]

    date_match = re.search(r"\d{2}/\d{2}/\d{4}", text)

    if date_match:
        data["invoice_date"] = date_match.group()

    amount_match = re.search(r"\$[0-9]+\.[0-9]{2}", text)

    if amount_match:
        data["total_amount"] = amount_match.group().replace("$", "")

    return normalize_labels(data)


if __name__ == "__main__":

    file = sys.argv[1]

    result = parse_invoice(file)

    print(json.dumps(result))