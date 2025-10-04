# Import necessary libraries from Flask
from flask import Flask, request, jsonify

# Import the functions from your existing scheduler.py file
# We will use these to process the requests.
from scheduler import get_text_from_image, process_text_request

# Initialize the Flask application
app = Flask(__name__)

# Define the API endpoint. 
# It will be accessible at http://127.0.0.1:5000/schedule
# We specify methods=['POST'] because the client will be sending data to the server.
@app.route("/schedule", methods=["POST"])
def handle_schedule_request():
    """
    This function handles incoming requests to the /schedule endpoint.
    It can process both JSON text requests and image file uploads.
    """
    
    # --- Case 1: Handle JSON text request ---
    # request.is_json checks if the request has the 'Content-Type' header set to 'application/json'.
    if request.is_json:
        data = request.get_json() # Get the JSON data from the request body
        text = data.get("request_text") # Safely get the 'request_text' field

        # Guardrail: Check if the text field is provided
        if not text:
            return jsonify({"status": "error", "message": "Missing 'request_text' in JSON payload"}), 400

        # Process the text using the function from scheduler.py
        result = process_text_request(text)
        return jsonify(result) # Return the result as a JSON response

    # --- Case 2: Handle image file upload ---
    # 'file' is the key we will use when uploading the image.
    elif 'file' in request.files:
        image_file = request.files['file']

        # Guardrail: Check if a file was actually uploaded
        if image_file.filename == '':
            return jsonify({"status": "error", "message": "No file selected"}), 400

        # Save the uploaded file temporarily so Tesseract can read it
        temp_image_path = "temp_image.png"
        image_file.save(temp_image_path)
        
        # Use our OCR function from scheduler.py to get text from the saved image
        extracted_text = get_text_from_image(temp_image_path)

        # Process the extracted text using the function from scheduler.py
        result = process_text_request(extracted_text)
        return jsonify(result) # Return the result as a JSON response

    # --- Case 3: Handle invalid request ---
    else:
        return jsonify({"status": "error", "message": "Invalid request. Must be JSON or file upload."}), 400

# This block allows you to run the Flask app directly
if __name__ == "__main__":
    # app.run(debug=True) is great for development as it automatically reloads
    # the server when you make code changes.
    app.run(debug=True)