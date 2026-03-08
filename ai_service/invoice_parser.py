from pdf_converter import pdf_to_images
from ocr_engine import run_ocr
from field_extractor import extract_fields
from table_extractor import extract_line_items

def parse_invoice(file):

    images = pdf_to_images(file)

    full_text = ""

    for img in images:

        text = run_ocr(img)

        full_text += text

    fields = extract_fields(full_text)

    items = extract_line_items(full_text)

    fields["line_items"] = items

    return fields