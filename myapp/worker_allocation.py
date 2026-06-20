import re
from .image_ai import analyze_image_with_gemini

FAILURE_WORDS = [
    "not working", "broken", "no power",
    "damaged", "issue", "problem"
]

import re

PLACE_KEYWORDS = [
    "canteen", "hostel", "hall", "room",
    "block", "lab", "classroom", "library", "office" ,"class"
]


def extract_place_from_text(text):
    if not text:
        return "Not Specified"

    text_lower = text.lower()

    for word in PLACE_KEYWORDS:
        # This regex looks for:
        # 1. Any word before the keyword (like 'Computer' or 'Chemistry')
        # 2. The keyword itself (like 'Lab')
        # 3. Optional letters/numbers after it (like 'Lab B' or 'Room 101')
        pattern = rf"(\w*\s?{word}\s?\w*)"
        match = re.search(pattern, text_lower)

        if match:
            # Extract the specific match and clean it up
            result = match.group(1).strip()
            return result.title()

    return "Not Specified"


# --- Test Cases ---
# "not working in computer lab" -> "Computer Lab"
# "fan issue in hostel block"  -> "Hostel Block"
# "leakage in chemistry lab"   -> "Chemistry Lab"
# "broken chair in room 404"   -> "Room 404"

def analyze_complaint(complaint_text, image):
    text_lower = complaint_text.lower()

    # 1️⃣ Gemini Vision (IMAGE FIRST)
    img_category, detected_object = analyze_image_with_gemini(image)

    # 2️⃣ If image detected object, enhance text
    if detected_object and detected_object not in text_lower:
        complaint_text = f"{detected_object.capitalize()} issue - {complaint_text}"

    # 3️⃣ Decide category
    if img_category:
        category = img_category
    elif any(word in text_lower for word in FAILURE_WORDS):
        category = "Electrician"
    else:
        category = "Cleaning"

    place = extract_place_from_text(complaint_text)

    return category, place, complaint_text
