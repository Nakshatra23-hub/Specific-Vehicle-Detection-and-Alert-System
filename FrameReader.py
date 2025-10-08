import cv2
import numpy as np
from PIL import Image
from ultralytics import YOLO
from GemOCR import extract_plate_text  # Gemini OCR function

# Load model once globally
model = YOLO("models/bests.pt")

def detect_number_plates_from_image(image) -> list:
    """
    Detects number plates from a PIL or OpenCV image using YOLO and Gemini OCR.

    Args:
        image: Input image (OpenCV image or PIL Image).

    Returns:
        List[str]: List of recognized number plate texts.
    """
    # Convert PIL to OpenCV if needed
    if isinstance(image, Image.Image):
        image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)

    h, w = image.shape[:2]

    # Save temporarily to use with YOLO (YOLO expects a path or np.ndarray)
    results = model(image)
    result = results[0]

    number_plate_list = []

    for box in result.boxes.xyxy:
        x1, y1, x2, y2 = map(int, box[:4])
        x1, x2 = max(0, x1), min(w, x2)
        y1, y2 = max(0, y1), min(h, y2)

        plate_crop = image[y1:y2, x1:x2]
        if plate_crop.size == 0:
            continue

        plate_rgb = cv2.cvtColor(plate_crop, cv2.COLOR_BGR2RGB)
        plate_pil = Image.fromarray(plate_rgb)

        # Gemini OCR
        plate_text = extract_plate_text(plate_pil)
        if plate_text.strip():
            number_plate_list.append(plate_text.strip())

    return number_plate_list
