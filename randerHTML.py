from flask import Flask, render_template, request, abort, jsonify
import os
import json
import base64
import pandas as pd
from werkzeug.utils import secure_filename
import requests
import shutil

# Initialize the Flask app
app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads/'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

@app.route('/form/<user_id>', methods=['GET'])
def form(user_id):
    directory = os.path.join('User', user_id)

    if not os.path.exists(directory):
        abort(404, description=f"User directory '{user_id}' does not exist.")

    html_file = os.path.join(directory, 'index.html')

    if not os.path.exists(html_file):
        abort(404, description=f"HTML file for user '{user_id}' does not exist.")

    with open(html_file, 'r') as f:
        html_content = f.read()

    return html_content

@app.route('/submit/<userId>', methods=['POST'])
def submit(userId):
    directory = os.path.join('User', userId)
    response_directory = os.path.join('response')

    print(f"Processing submission for user: {directory}")
    
    # Create response directory if it doesn't exist
    if not os.path.exists(response_directory):
        os.makedirs(response_directory)
    
    if not os.path.exists(directory):
        abort(404, description=f"User directory '{userId}' does not exist.")

    form_data = request.form.to_dict()
    uploaded_files = request.files

    # Prepare the transformed response
    transformed_response = {
        "documents": False,  # Default to False
        "uniqueId": userId,
        "questions": [],
        "Image_Questions": []
    }

    # Process form data and files
    file_encodings = {}
    for key, file in uploaded_files.items():
        if file:
            filename = secure_filename(file.filename)
            file_path = os.path.join(directory, filename)
            file.save(file_path)

            with open(file_path, 'rb') as f:
                file_content = f.read()
                encoded_file = base64.b64encode(file_content).decode('utf-8')
                file_encodings[key] = encoded_file

    # Process questions and image questions
    for key, value in form_data.items():
        if key.startswith('sr_no_'):
            sr_no_index = key.split('_')[-1]
            ques_id = value
            
            question = {
                "Ques-Id": ques_id,
                "domain_control": form_data.get(f'domain_control_{sr_no_index}', ''),
                "description": form_data.get(f'description_{sr_no_index}', '')
            }
            transformed_response["questions"].append(question)

            # Check for corresponding image file
            image_key = f'file_{sr_no_index}'
            if image_key in file_encodings:
                transformed_response["documents"] = True  # Set to true if there's an image
                image_question = {
                    "Ques-Id": ques_id,
                    "encoded_image": file_encodings[image_key]
                }
                transformed_response["Image_Questions"].append(image_question)

    # If no image questions but there are questions, documents remains False
    if not transformed_response["Image_Questions"] and transformed_response["questions"]:
        transformed_response["documents"] = False

    # Handle Excel files (keeping your original functionality)
    updated_files = []
    for file_name in os.listdir(directory):
        if file_name.endswith('.xlsx'):
            excel_file = os.path.join(directory, file_name)
            df = pd.read_excel(excel_file)

            if 'Domain Control' in df.columns and 'Description' in df.columns:
                df[['Domain Control', 'Description']] = df[['Domain Control', 'Description']].astype('object')

            if 'Ques-ID' in df.columns:
                for key, value in form_data.items():
                    if key.startswith('sr_no_'):
                        sr_no_index = key.split('_')[-1]
                        domain_control = form_data.get(f'domain_control_{sr_no_index}', '')
                        description = form_data.get(f'description_{sr_no_index}', '')
                        mask = df['Ques-ID'] == int(value)
                        if domain_control:
                            df.loc[mask, 'Domain Control'] = domain_control
                        if description:
                            df.loc[mask, 'Description'] = description

                updated_excel_file = os.path.join(directory, f'updated_{file_name}')
                df.to_excel(updated_excel_file, index=False)
                updated_files.append(updated_excel_file)

    # Handle request.json if it exists
    request_json_path = os.path.join(directory, 'request.json')
    if os.path.exists(request_json_path):
        with open(request_json_path, 'r') as request_file:
            request_data = json.load(request_file)

        for updated_file in updated_files:
            file_name = os.path.basename(updated_file).replace("updated_", "")
            with open(updated_file, 'rb') as f:
                file_content = f.read()
                encoded_file = base64.b64encode(file_content).decode('utf-8')

            for file_entry in request_data.get('files', []):
                if file_entry['filename'] == file_name:
                    file_entry['data'] = encoded_file

    # Store the transformed response in response folder
    response_filename = f'response_{userId}.json'
    response_path = os.path.join(response_directory, response_filename)
    with open(response_path, 'w') as response_file:
        json.dump(transformed_response, response_file, indent=4)
    print(f"Transformed response stored in {response_path}")

    # Send to external API and cleanup
    try:
        response = requests.post(
            "https://www.cetbix.com/ai-vendor-docs/receive-docs/received_files.php",
            json=transformed_response
        )

        # Delete the user directory after successful processing
        shutil.rmtree(directory)

        if response.status_code == 200:
            print(f"Response successfully sent for {userId}")
        else:
            print(f"Failed to send response. Status code: {response.status_code}, Response: {response.text}")

    except Exception as e:
        print(f"Error processing request for {userId}: {str(e)}")

    return jsonify({
        'message': 'Thanks for Submitting this form'
    }), 200

if __name__ == "__main__":
    app.run( port=5004)