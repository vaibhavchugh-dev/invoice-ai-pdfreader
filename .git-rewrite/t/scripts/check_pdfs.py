import os
import sys
import json

# make sure workspace root is on path for imports
sys.path.append(os.getcwd())

from ai_service.invoice_parser import parse_invoice

pdf_dir = os.path.join(os.getcwd(), "dataset")

for root, dirs, fns in os.walk(pdf_dir):
    for f in fns:
        if f.lower().endswith('.pdf'):
            path = os.path.join(root, f)
            print(f"Processing {path}")
            try:
                res = parse_invoice(path)
                print(json.dumps(res, indent=2))
            except Exception as e:
                print(f"Error parsing {path}: {e}")
