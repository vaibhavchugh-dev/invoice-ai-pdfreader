import re

def extract_fields(text):

    data = {}

    invoice_number = re.search(r"INV[- ]?[0-9]+", text)
    date = re.search(r"\d{2}/\d{2}/\d{4}", text)
    total = re.search(r"\$[0-9]+\.[0-9]{2}", text)

    if invoice_number:
        data["invoice_number"] = invoice_number.group()

    if date:
        data["invoice_date"] = date.group()

    if total:
        data["total_amount"] = total.group()

    return data