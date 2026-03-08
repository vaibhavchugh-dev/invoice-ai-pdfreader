from ai_service.invoice_parser import parse_invoice
import json

invoice_file = "dataset/invoices/invoice1.pdf"

result = parse_invoice(invoice_file)

print(json.dumps(result, indent=2))