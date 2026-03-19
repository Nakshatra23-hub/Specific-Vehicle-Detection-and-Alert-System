import cv2
import numpy as np
from PIL import Image
from ultralytics import YOLO
from GemOCR import extract_plate_text
import streamlit as st


@st.cache_resource
def load_model():
    """Load YOLO model once and cache it across all Streamlit reruns."""
    return YOLO("model/license_plate_detector.pt")


def detect_number_plates_from_image(image) -> list:
    try:
        model = load_model()

        # Convert PIL → OpenCV
        if isinstance(image, Image.Image):
            image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)

        results = model(image)

        number_plate_list = []

        for result in results:
            if result.boxes is None:
                continue

            boxes = result.boxes.xyxy
            confs = result.boxes.conf

            for i, box in enumerate(boxes):
                confidence = float(confs[i]) if confs is not None else 1.0

                # Ignore low confidence detections
                if confidence < 0.3:
                    continue

                x1, y1, x2, y2 = map(int, box[:4])
                plate_crop = image[y1:y2, x1:x2]

                if plate_crop.size == 0:
                    continue

                # Convert to PIL for OCR
                plate_rgb = cv2.cvtColor(plate_crop, cv2.COLOR_BGR2RGB)
                plate_pil = Image.fromarray(plate_rgb)

                # OCR via Gemini
                plate_text = extract_plate_text(plate_pil)
                print("OCR RAW:", plate_text)

                if plate_text:
                    clean_text = plate_text.upper().replace(" ", "").replace("\n", "").replace("-", "")
                    print("OCR CLEAN:", clean_text)

                    if len(clean_text) >= 6:
                        number_plate_list.append(clean_text)

        if not number_plate_list:
            return ["❌ No number plate detected"]

        return number_plate_list

    except Exception as e:
        return [f"❌ Detection Error: {e}"]