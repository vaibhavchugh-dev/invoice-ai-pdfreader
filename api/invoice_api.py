from fastapi import FastAPI, UploadFile, HTTPException
from ai_service.extract_invoice import parse_invoice
import os
import tempfile

app = FastAPI()

@app.post("/extract")
async def extract_invoice(file: UploadFile):
    """
    Extract invoice data from uploaded image or PDF file
    """
    # Validate file type
    allowed_extensions = ['.png', '.jpg', '.jpeg', '.pdf']
    file_extension = os.path.splitext(file.filename.lower())[1]

    if file_extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type. Allowed types: {', '.join(allowed_extensions)}"
        )

    # Save uploaded file to temporary location
    with tempfile.NamedTemporaryFile(delete=False, suffix=file_extension) as temp_file:
        content = await file.read()
        temp_file.write(content)
        temp_file_path = temp_file.name

    try:
        # Parse the invoice
        result = parse_invoice(temp_file_path)

        # Debug: return raw text too
        from ai_service.extract_invoice import extract_text
        raw_text = extract_text(temp_file_path)
        result['raw_text'] = raw_text[:500]  # First 500 chars

        # Debug: log the result
        print(f"DEBUG: Parsed result: {result}")

        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing invoice: {str(e)}")
    finally:
        # Clean up temporary file
        if os.path.exists(temp_file_path):
            os.unlink(temp_file_path)