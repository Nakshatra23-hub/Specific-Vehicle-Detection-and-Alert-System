import os
import google.generativeai as genai
from PIL import Image
from dotenv import load_dotenv
 
load_dotenv()
 
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
if not GOOGLE_API_KEY:
    raise EnvironmentError("GOOGLE_API_KEY is not set. Please add it to your .env file.")
 
genai.configure(api_key=GOOGLE_API_KEY)
 
model = genai.GenerativeModel('gemini-1.5-flash')
 
def extract_plate_text(image: Image.Image) -> str:
    """
    Sends a cropped number plate PIL image to Gemini and returns the extracted number string.
    """
    prompt = "Extract and return only the vehicle number plate text from this image. Return only the plate text, nothing else."
    try:
        response = model.generate_content([prompt, image])
        return response.text.strip()
    except Exception as e:
        print(f"❌ OCR failed: {e}")
        return ""
 