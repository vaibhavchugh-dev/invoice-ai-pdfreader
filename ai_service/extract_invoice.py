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

    print(f"DEBUG: Extracted text length: {len(text)}")
    print(f"DEBUG: Text preview: {text[:200]}...")

    vendor = detect_vendor(text)

    data = {
        "vendor": vendor,
        "invoice_number": "",
        "invoice_date": "",
        "total_amount": "",
        "raw_text": text[:500]  # Debug: include raw text
    }

    # Improved invoice number extraction
    # Look for patterns like "Invoice No:", "Invoice #", "Inv No:", etc.
    # Prioritize more specific patterns first
    invoice_patterns = [
        r"Invoice\s*Number:([A-Z0-9\-]+)",  # "Invoice Number:9245710797" (no space after colon)
        r"Invoice\s*No[:.]?\s*([A-Z0-9\-]+(?:\s*[A-Z0-9\-]+)*)(?:\s|$)",  # Must end with space or end of string
        r"Invoice\s*#[:.]?\s*([A-Z0-9\-]+(?:\s*[A-Z0-9\-]+)*)(?:\s|$)",
        r"Inv\s*No[:.]?\s*([A-Z0-9\-]+(?:\s*[A-Z0-9\-]+)*)(?:\s|$)",
        r"Invoice\s*Number[:.]?\s*([A-Z0-9\-]+(?:\s*[A-Z0-9\-]+)*)(?:\s|$)",
        r"(\b\d{10,}\b)",  # Very long numeric sequences (10+ digits) - likely invoice numbers
        r"(\b\d{7,9}\b)",  # Medium-length numeric sequences (7-9 digits) - could be invoice numbers
    ]

    for pattern in invoice_patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            data["invoice_number"] = match.group(1).strip()
            print(f"DEBUG: Invoice number matched pattern: {pattern}")
            print(f"DEBUG: Full match: '{match.group(0)}'")
            print(f"DEBUG: Captured: '{match.group(1)}'")
            break

    # Improved date extraction - look for various date formats
    date_patterns = [
        r"Invoice\s*Date[:.]?\s*(\d{1,2}[-/]\w{3}[-/]\d{4})",  # 08-Mar-2025
        r"Invoice\s*Date[:.]?\s*(\d{1,2}/\d{1,2}/\d{4})",      # 08/03/2025
        r"Date[:.]?\s*(\d{1,2}[-/]\w{3}[-/]\d{4})",            # Date: 08-Mar-2025
        r"(\d{1,2}/\d{1,2}/\d{4})",                            # 02/09/2026 anywhere
        r"(\d{1,2}[-/]\w{3}[-/]\d{4})",                        # 08-Mar-2025 anywhere
    ]

    for pattern in date_patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            data["invoice_date"] = match.group(1).strip()
            break

    # Improved amount extraction - look for total amounts
    amount_patterns = [
        r"Total\s*Amount[:.]?\s*[\$₹]?\s*([\d,]+\.?\d{0,2})",
        r"Grand\s*Total[:.]?\s*[\$₹]?\s*([\d,]+\.?\d{0,2})",
        r"Amount\s*Due[:.]?\s*[\$₹]?\s*([\d,]+\.?\d{0,2})",
        r"[\$₹]\s*([\d,]+\.?\d{0,2})",  # Just look for currency symbols with amounts
        r"(\d{1,3}(?:,\d{3})*\.\d{2})",  # Look for amounts with commas and decimals
    ]

    for pattern in amount_patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            amount = match.group(1).strip()
            # Remove commas and ensure it's a valid number
            amount = amount.replace(',', '')
            try:
                float(amount)  # Validate it's a number
                data["total_amount"] = amount
                break
            except ValueError:
                continue

    return normalize_labels(data)


if __name__ == "__main__":

    file = sys.argv[1]

    result = parse_invoice(file)

    print(json.dumps(result))