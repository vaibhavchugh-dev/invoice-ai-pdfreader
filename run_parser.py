from ai_service.invoice_parser import parse_invoice
import json

file = "dataset/invoices/sample_invoice.txt"

result = parse_invoice(file)

print(json.dumps(result, indent=2))