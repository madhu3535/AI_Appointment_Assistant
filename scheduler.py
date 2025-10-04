import spacy
import dateparser
from datetime import datetime
import pytz
import pprint
import re
import calendar
import parsedatetime  # new: better fuzzy date parsing

# --- IMPORTS for OCR ---
import pytesseract
from PIL import Image

# Optional: set Tesseract path manually if needed (Windows only)
# pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# --- Load the spaCy model ---
nlp = spacy.load("en_core_web_sm")

# List of known departments you can expand later
KNOWN_DEPARTMENTS = ["dentist", "cardiology", "optometry", "dermatology", "neurology", "orthopedics"]


# -------------------------------------------------
# STEP 1: OCR EXTRACTION
# -------------------------------------------------
def get_text_from_image(image_path):
    """Uses Tesseract OCR to extract text from an image file."""
    try:
        text = pytesseract.image_to_string(Image.open(image_path))
        return text.strip()
    except FileNotFoundError:
        return "Error: Image file not found."
    except Exception as e:
        return f"An error occurred: {e}"


# -------------------------------------------------
# STEP 2: ENTITY EXTRACTION
# -------------------------------------------------
def extract_entities(text):
    """Extract department, date, and time entities using spaCy and regex fallback."""
    doc = nlp(text.lower())
    department = None

    # Try to find department name
    for token in doc:
        if token.text in KNOWN_DEPARTMENTS:
            department = token.text
            break

    # Fallback: manually search department keywords
    if not department:
        for dep in KNOWN_DEPARTMENTS:
            if dep in text.lower():
                department = dep
                break

    # Extract DATE/TIME entities recognized by spaCy
    datetime_parts = []
    for ent in doc.ents:
        if ent.label_ in ["DATE", "TIME"]:
            datetime_parts.append(ent.text)

    datetime_phrase = " ".join(datetime_parts).strip()

    # Fallback regex if spaCy missed date/time
    if not datetime_phrase:
        match = re.search(
            r"(next\s+\w+\s*(at\s+\d{1,2}(am|pm)?)?)|"
            r"(\b(?:tomorrow|today|tonight|morning|evening|afternoon|upcoming|weekend)\b.*\d{1,2}?(am|pm)?)|"
            r"(\b\d{1,2}(am|pm)\b)",
            text,
            re.IGNORECASE
        )
        if match:
            datetime_phrase = match.group(0)
        else:
            datetime_phrase = text  # fallback to full text if nothing found

    return {
        "department": department,
        "datetime_phrase": datetime_phrase
    }


# -------------------------------------------------
# STEP 3: NORMALIZATION (to ISO Date/Time)
# -------------------------------------------------
def normalize_data(department, datetime_phrase):
    """Normalize date/time phrases into standard ISO format."""
    if not department or not datetime_phrase:
        return {
            "status": "needs_clarification",
            "message": "Ambiguous request. Missing department or date/time information."
        }

    clean_phrase = " ".join(datetime_phrase.split()).lower()

    # --- Fix: Normalize vague date/time language ---
    replacements = {
        r"\bthis next week\b": "next week",
        r"\bthis week\b": "today",
        r"\bthis weekend\b": "next saturday",
        r"\bthis evening\b": "today evening",
        r"\bthis morning\b": "today morning",
        r"\bupcoming\b": "next",
        r"\bnext week\s+(monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b": r"next \1",
        r"\bnext week\b": "next friday",
    }
    for pattern, repl in replacements.items():
        clean_phrase = re.sub(pattern, repl, clean_phrase)

    # Capitalize weekday names for better parsing
    for day in calendar.day_name:
        clean_phrase = re.sub(rf"\b{day.lower()}\b", day, clean_phrase, flags=re.IGNORECASE)

    tz = pytz.timezone('Asia/Kolkata')
    now = datetime.now(tz)

    # --- Attempt parsing with dateparser ---
    parsed_datetime = dateparser.parse(
        clean_phrase,
        settings={
            'PREFER_DATES_FROM': 'future',
            'TIMEZONE': 'Asia/Kolkata',
            'RETURN_AS_TIMEZONE_AWARE': True,
            'RELATIVE_BASE': now
        }
    )

    # --- Fallback: try parsedatetime if dateparser failed ---
    if parsed_datetime is None:
        cal = parsedatetime.Calendar()
        time_struct, parse_status = cal.parse(clean_phrase)
        if parse_status != 0:
            parsed_datetime = datetime(*time_struct[:6], tzinfo=tz)

    # If still no success → ask for clarification
    if parsed_datetime is None:
        return {
            "status": "needs_clarification",
            "message": f"Could not understand date/time from the phrase: '{clean_phrase}'"
        }

    normalized = {
        "date": parsed_datetime.strftime("%Y-%m-%d"),
        "time": parsed_datetime.strftime("%H:%M"),
        "tz": "Asia/Kolkata"
    }

    return {
        "department": department.capitalize(),
        "normalized": normalized
    }


# -------------------------------------------------
# STEP 4: PIPELINE
# -------------------------------------------------
def process_text_request(text):
    """Full pipeline: extract → normalize → structure JSON."""
    entities = extract_entities(text)
    normalized_result = normalize_data(
        entities["department"],
        entities["datetime_phrase"]
    )

    if normalized_result.get("status") == "needs_clarification":
        return normalized_result

    return {
        "appointment": {
            "department": normalized_result["department"],
            "date": normalized_result["normalized"]["date"],
            "time": normalized_result["normalized"]["time"],
            "tz": normalized_result["normalized"]["tz"]
        },
        "status": "ok"
    }


# -------------------------------------------------
# STEP 5: LOCAL TESTING (Text + Image)
# -------------------------------------------------
if __name__ == "__main__":
    print("\n🧪 TEXT TESTING ----------------------------------\n")
    test_requests = [
        "Book appointment with dentist this next week at 3 pm",
        "I need a cardiology appointment for next Tuesday at 4pm",
        "Can I see an optometry professional on October 20th around 11 am",
        "dermatology tomorrow morning",
        "need dentist today evening",
        "book cardiology upcoming Monday 10am"
    ]

    for request in test_requests:
        print(f"--- Processing: '{request}' ---")
        result = process_text_request(request)
        pprint.pprint(result)
        print("\n" + "=" * 40 + "\n")

    print("\n🧪 IMAGE TESTING ----------------------------------\n")
    # Test OCR with an example image file (replace with your image path)
    image_path = "test_request.png"  # Example: image containing text like "Book a dentist appointment next Tuesday at 4pm"

    extracted_text = get_text_from_image(image_path)
    print(f"Extracted Text from Image:\n{extracted_text}\n")

    if "error" not in extracted_text.lower():
        image_result = process_text_request(extracted_text)
        print("Processed Result from Image:")
        pprint.pprint(image_result)
    else:
        print("⚠️ Could not read image properly.")
