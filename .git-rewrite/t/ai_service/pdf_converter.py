import fitz  # PyMuPDF
import os
import tempfile
import numpy as np
from PIL import Image


def pdf_to_images(pdf_path, dpi=300):
    """
    Convert PDF pages to PIL Images using PyMuPDF
    """
    doc = fitz.open(pdf_path)
    images = []

    for page_num in range(len(doc)):
        page = doc.load_page(page_num)

        # Convert to pixmap
        pix = page.get_pixmap(dpi=dpi)

        # Convert to PIL Image
        img_data = pix.tobytes("png")
        from io import BytesIO
        img = Image.open(BytesIO(img_data))
        images.append(img)

    doc.close()
    return images


def pdf_to_image_files(pdf_path, output_dir=None, dpi=300):
    """
    Convert PDF to image files and return file paths
    """
    if output_dir is None:
        output_dir = tempfile.mkdtemp()

    images = pdf_to_images(pdf_path, dpi=dpi)
    image_paths = []

    for i, img in enumerate(images):
        img_path = os.path.join(output_dir, f"page_{i+1}.png")
        img.save(img_path, "PNG")
        image_paths.append(img_path)

    return image_paths


def pdf_page_to_numpy(pdf_path, page_num=0, dpi=300):
    """
    Convert a specific PDF page to numpy array (for OpenCV compatibility)
    """
    doc = fitz.open(pdf_path)
    page = doc.load_page(page_num)

    pix = page.get_pixmap(dpi=dpi)

    # Convert to numpy array
    img_array = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)

    # Convert RGB to BGR for OpenCV if needed
    if pix.n == 3:
        img_array = np.ascontiguousarray(img_array[:, :, ::-1])

    doc.close()
    return img_array