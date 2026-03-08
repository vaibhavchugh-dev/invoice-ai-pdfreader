from fastapi import FastAPI, UploadFile
from ai_service.extract_invoice import parse_invoice

app = FastAPI()

@app.get("/")
def home():
    return {"message": "Invoice AI Server Running"}

@app.post("/extract")
async def extract(file: UploadFile):
    path = f"temp_{file.filename}"
    try:
        with open(path, "wb") as f:
            f.write(await file.read())

        result = parse_invoice(path)
        return result
    except Exception as e:
        return {"error": str(e)}
    finally:
        # Clean up temporary file
        import os
        if os.path.exists(path):
            os.remove(path)