# OCR module using PaddleOCR
# This implementation wraps the PaddleOCR library to extract text

import cv2
import numpy as np
from paddleocr import PaddleOCR

# create a global OCR instance (loads models on first use)
_ocr = PaddleOCR(use_angle_cls=True, lang='en')


def run_ocr(image):
    """Perform OCR on the given image.

    Args:
        image: either a numpy array (OpenCV/BGR) or a PIL Image.

    Returns:
        Detected text as a single string (lines separated by newlines).
    """

    # convert PIL to numpy BGR if needed
    if not isinstance(image, np.ndarray):
        # assume PIL Image
        image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)

    # perform OCR; results is a list of lists: [[(box), (text, confidence)], ...]
    results = _ocr.ocr(image, cls=True)
    lines = []
    for page in results:
        for line in page:
            text = line[-1][0]
            lines.append(text)

    return "\n".join(lines)
