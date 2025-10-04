AI-Powered Appointment Scheduler Assistant
This project is a backend service that parses natural language or document-based appointment requests and converts them into structured JSON data. The service is built with Python, Flask, and uses spaCy for NLP and Tesseract for OCR.

Architecture
The service follows a simple pipeline architecture:

API Endpoint (Flask): A single endpoint at /schedule accepts POST requests with either a JSON payload (for text) or a multipart/form-data payload (for image uploads).

OCR (Tesseract): If an image is provided, Tesseract OCR is used to extract the raw text from it.

Entity Extraction (spaCy): The raw text is processed by a spaCy pipeline to identify and isolate the department and the relevant date/time phrases.

Normalization (dateparser): The extracted date/time phrase is parsed by the dateparser library, which converts it into a standardized ISO 8601 format (YYYY-MM-DD, HH:MM) for the Asia/Kolkata timezone.

JSON Response: The final structured data is returned as a JSON object with a status of ok, or needs_clarification if the input was ambiguous.

Setup Instructions
Clone the repository:

git clone <your-repo-link>
cd <your-repo-folder>

Install Tesseract OCR:

Download and install the Tesseract engine for your operating system. For Windows, use the installer from UB-Mannheim.

Important: Make sure to add the Tesseract installation folder (e.g., C:\Program Files\Tesseract-OCR) to your system's PATH environment variable.

Create a Python virtual environment:

# For Windows
py -m venv .venv
.\.venv\Scripts\activate

Install Python dependencies:

pip install -r requirements.txt

(Note: You'll need to create a requirements.txt file by running pip freeze > requirements.txt)

Download the spaCy model:

python -m spacy download en_core_web_sm

Run the API server:

python api.py

The server will be running at http://127.0.0.1:5000.

Making the API Public with ngrok (Optional)
To allow others to test your API while it's running on your local machine, you can use ngrok to create a secure public URL.

Download ngrok: Get the ngrok.exe file from the official website and place it in your project folder.

Add Your Authtoken: This is a one-time setup step to link ngrok to your account. Run the following command in your terminal:

.\ngrok.exe config add-authtoken 2fE2i4aU9Bd2zXJNBouEXJAYleg_2njY6M396SdGsBe6kMqY4

Start ngrok: After your API server is running (python api.py), open a second, new terminal and run this command:

.\ngrok.exe http 5000

Get Your Public URL: ngrok will display a "Forwarding" URL that looks like https://<random-string>.ngrok-free.app. This is your public URL. Anyone can send requests to this address to reach your local server.

API Usage Examples
The API has a single endpoint: POST /schedule.

Note: For public testing, replace the local URL http://127.0.0.1:5000 with your public ngrok Forwarding URL.

1. Schedule via JSON (Text)
Send a POST request with a JSON body.

Sample curl command (using the public ngrok URL):

# Replace <your-ngrok-url> with the URL from your ngrok terminal
curl.exe -X POST -H "Content-Type: application/json" -d "{\"request_text\": \"Book a cardiology appointment for this Wednesday at 11am\"}" https://<your-ngrok-url>.ngrok-free.app/schedule

Successful Response:

{
  "appointment": {
    "date": "2025-10-08",
    "department": "Cardiology",
    "time": "11:00",
    "tz": "Asia/Kolkata"
  },
  "status": "ok"
}

2. Schedule via Image Upload
Send a POST request with multipart/form-data.

Sample curl command (using the public ngrok URL):

# Replace <your-ngrok-url> with the URL from your ngrok terminal
curl.exe -X POST -F "file=@test_note.png" https://b8801c88d6ba.ngrok-free.app/schedule



Successful Response:

{
  "appointment": {
    "date": "2025-10-14",
    "department": "Dentist",
    "time": "16:00",
    "tz": "Asia/Kolkata"
  },
  "status": "ok"
}


# Sample curl command (using curl.exe on Windows):for running backened server with public url

curl.exe -X POST -F "file=@C:\Users\salon\OneDrive\Desktop\AI_Powered\test_request.png" https://c2d6038de1f3.ngrok-free.app/schedule 
