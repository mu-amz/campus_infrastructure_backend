import google.generativeai as genai
from PIL import Image
import os

genai.configure(api_key="AIzaSyBs_2ywdzcZhjDe1mY4NW0DTWyCeepd0CY")

model = genai.GenerativeModel("gemini-2.5-flash")

CATEGORY_MAP = {
    "fan": "Electrician",
    "light": "Electrician",
    "bulb": "Electrician",
    "switch": "Electrician",
    "ac": "Electrician",
    "air conditioner": "Electrician",

    "toilet": "Plumber",
    "sink": "Plumber",
    "tap": "Plumber",
    "pipe": "Plumber",

    "chair": "Carpenter",
    "table": "Carpenter",
    "bench": "Carpenter",

    "garbage": "Cleaning",
    "trash": "Cleaning",

    "plant": "Gardener",
    "tree": "Gardener"
}

def analyze_image_with_gemini(image_field):
    """
    Returns (category, detected_object)
    """

    if not image_field:
        return None, None

    try:
        img = Image.open(image_field.path)

        response = model.generate_content(
            [
                "Identify the main physical object in this image. "
                "Answer with a single noun only.",
                img
            ]
        )

        detected_object = response.text.strip().lower()

        for key, category in CATEGORY_MAP.items():
            if key in detected_object:
                return category, detected_object

    except Exception as e:
        print("Gemini Vision error:", e)

    return None, None
