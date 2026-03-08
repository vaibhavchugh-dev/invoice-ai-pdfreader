from fastapi import FastAPI, UploadFile
from ai_service.extract_invoice import parse_invoice
from ai_service.pdf_converter import pdf_to_images
import os
import tempfile

app = FastAPI()

@app.get("/")
def home():
    return {"message": "Invoice AI Server Running"}

@app.post("/extract")
async def extract(file: UploadFile):
    temp_dir = None
    pdf_path = None
    try:
        # Check if it's a PDF file
        if file.filename.lower().endswith('.pdf'):
            # Save PDF temporarily
            pdf_path = f"temp_{file.filename}"
            with open(pdf_path, "wb") as f:
                f.write(await file.read())

            # Convert PDF to images
            images = pdf_to_images(pdf_path)

            if not images:
                return {"error": "No pages found in PDF or PDF processing failed"}

            # Process the first page
            temp_dir = tempfile.mkdtemp()
            first_page_path = os.path.join(temp_dir, "page_1.png")
            images[0].save(first_page_path, "PNG")

            result = parse_invoice(first_page_path)

        else:
            # Handle image files as before
            path = f"temp_{file.filename}"
            with open(path, "wb") as f:
                f.write(await file.read())

            result = parse_invoice(path)

            # Clean up image file immediately
            if os.path.exists(path):
                os.remove(path)

        return result

    except Exception as e:
        error_msg = str(e)
        # Provide more helpful error messages
        if "pageCount" in error_msg:
            error_msg = "PDF processing failed. Please ensure the PDF is not corrupted and try with an image file instead."
        elif "No such file" in error_msg:
            error_msg = "File processing failed. Please check the uploaded file."
        return {"error": error_msg}
    finally:
        # Clean up temporary files
        if pdf_path and os.path.exists(pdf_path):
            os.remove(pdf_path)
        if temp_dir and os.path.exists(temp_dir):
            import shutil
            shutil.rmtree(temp_dir)