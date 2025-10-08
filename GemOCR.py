# GenAiOCR.py

import google.generativeai as genai
from PIL import Image

# Configure API key
GOOGLE_API_KEY = "<enter your key here>"  
genai.configure(api_key=GOOGLE_API_KEY)

# Use the recommended Gemini model
model = genai.GenerativeModel('gemini-1.5-flash')

def extract_plate_text(image: Image.Image) -> str:
    """
    Sends a cropped number plate PIL image to Gemini and returns the extracted number string.
    """
    prompt = "Extract and return only the vehicle number plate text from this image."
    
    try:
        response = model.generate_content([prompt, image])
        return response.text.strip()
    except Exception as e:
        print(f"❌ OCR failed: {e}")
        return "Unknown"
    
# import easyocr
# from PIL import Image, ImageEnhance
# import numpy as np
# import re

# # Initialize EasyOCR reader
# reader = easyocr.Reader(['en'], gpu=False)

# def extract_plate_text(image: Image.Image) -> str:
#     """
#     Uses EasyOCR to extract raw vehicle number plate text from a PIL image.
#     Returns lowercase, alphanumeric-only cleaned text.
#     """
#     try:
#         # Enhance contrast
#         image = ImageEnhance.Contrast(image).enhance(2.0)

#         # Convert image to NumPy array
#         image_np = np.array(image)
#         results = reader.readtext(image_np)

#         print(f"🔍 OCR raw results: {results}")

#         if not results:
#             print("⚠️ No text detected by EasyOCR.")
#             return "no text detected"

#         # Combine all detected text blocks
#         raw_text = ' '.join([res[1] for res in results]).strip()
#         print(f"📝 OCR Raw Text: {raw_text}")

#         # Clean: lowercase and remove non-alphanumeric characters
#         cleaned_text = re.sub(r'[^a-z0-9]', '', raw_text.lower())
#         print(f"✅ Cleaned Plate Text: {cleaned_text}")

#         return cleaned_text if cleaned_text else "no text detected"

#     except Exception as e:
#         print(f"❌ OCR failed: {e}")
#         return "ocr failed"
