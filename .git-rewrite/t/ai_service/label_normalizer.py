import difflib

STANDARD_LABELS = [
    "vendor",
    "invoice_number",
    "invoice_date",
    "total_amount"
]

def normalize_labels(data):
    """
    Normalize invoice field names
    """

    normalized = {}

    for key, value in data.items():

        match = difflib.get_close_matches(
            key,
            STANDARD_LABELS,
            n=1
        )

        if match:
            normalized[match[0]] = value
        else:
            normalized[key] = value

    return normalized