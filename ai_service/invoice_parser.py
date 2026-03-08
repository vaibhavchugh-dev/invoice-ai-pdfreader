from .field_extractor import extract_fields

def parse_invoice(file):
    with open(file, "r") as f:
        text = f.read()

    fields = extract_fields(text)
    return fields