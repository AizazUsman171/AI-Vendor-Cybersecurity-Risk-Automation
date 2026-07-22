import os
import json
from flask import Flask, request, jsonify

app = Flask(__name__)

# Define the directory to save the JSON data
SAVE_DIR = "partik-Requests"
os.makedirs(SAVE_DIR, exist_ok=True)

@app.route('/receive_files', methods=['POST'])
def save_json_data():
    """
    Endpoint to accept JSON data via POST request and save it to a file.
    """
    if not request.is_json:
        return jsonify({"error": "Invalid data format. JSON expected."}), 400
    
    # Get the JSON data from the request
    json_data = request.get_json()

    # Generate a unique filename for the JSON data
    filename = os.path.join(SAVE_DIR, f"data_{len(os.listdir(SAVE_DIR)) + 1}.json")
    
    try:
        # Save the JSON data to the specified directory
        with open(filename, 'w') as json_file:
            json.dump(json_data, json_file, indent=4)
        
        return jsonify({"message": "Data saved successfully!", "filename": filename}), 201
    except Exception as e:
        return jsonify({"error": f"Failed to save data: {str(e)}"}), 500


if __name__ == "__main__":
    # Run the Flask app
    app.run(debug=True, host="0.0.0.0", port=5002)
