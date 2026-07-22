# #  working code
# import os
# import json
# import base64
# import pandas as pd
# from jinja2 import Template
# from flask import Flask, render_template, request, redirect, url_for
# from werkzeug.utils import secure_filename
# import io
# from watchdog.observers import Observer
# from watchdog.events import FileSystemEventHandler
# import time
# import smtplib
# from email.mime.text import MIMEText
# from email.mime.multipart import MIMEMultipart

# class FolderHandler(FileSystemEventHandler):
#     def on_created(self, event):
#         if event.is_directory:
#             print(f"New folder detected: {event.src_path}")
#             directory = event.src_path
#             process_directory(directory)

# app = Flask(__name__)
# app.config['UPLOAD_FOLDER'] = 'uploads/'
# os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# def generate_html_form(directory, user_id):
#     excel_file = os.path.join(directory, 'empty.xlsx')
    
#     while not os.path.exists(excel_file):
#         print(f"Waiting for 'empty.xlsx' to be added to the directory: {directory}")
#         time.sleep(5)

#     print(f"'empty.xlsx' file found in the directory: {directory}")
    
#     try:
#         df = pd.read_excel(excel_file)
#     except Exception as e:
#         print(f"Error reading the Excel file: {e}")
#         return
    
#     # Handle NaN values by converting them to empty strings
#     df = df.fillna('')
    
# html_template = """
#     <!DOCTYPE html>
#     <html lang="en">
#     <head>
#         <meta charset="UTF-8">
#         <meta name="viewport" content="width=device-width, initial-scale=1.0">
#         <title>Security Mechanism Form</title>
#         <style>
#             /* Add your CSS styles here */
#             * {
#                 margin: 0;
#                 padding: 0;
#                 box-sizing: border-box;
#                 font-family: 'Arial', sans-serif;
#             }

#             body {
#                 background: #f5f7fa;
#                 padding: 20px;
#                 line-height: 1.6;
#             }

#             .container {
#                 max-width: 1200px;
#                 margin: 0 auto;
#                 background: white;
#                 padding: 30px;
#                 border-radius: 10px;
#                 box-shadow: 0 0 20px rgba(0, 0, 0, 0.1);
#             }

#             h1 {
#                 color: #2c3e50;
#                 text-align: center;
#                 margin-bottom: 30px;
#             }

#             form {
#                 display: flex;
#                 flex-direction: column;
#                 gap: 25px;
#                 background: #ffffff;
#             }

#             .question-card {
#                 padding: 20px;
#                 background: #ffffff;
#                 border-radius: 8px;
#                 box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
#             }

#             h3 {
#                 color: #34495e;
#                 margin-bottom: 10px;
#             }

#             .description {
#                 color: #7f8c8d;
#                 font-size: 0.9em;
#                 margin-bottom: 15px;
#             }

#             .form-group {
#                 margin-top: 15px;
#             }

#             label {
#                 display: block;
#                 margin-bottom: 8px;
#                 font-weight: 500;
#                 color: #2c3e50;
#             }

#             select {
#                 width: 100%;
#                 padding: 8px 12px;
#                 border: 1px solid #bdc3c7;
#                 border-radius: 4px;
#                 font-size: 14px;
#             }

#             textarea {
#                 width: 100%;
#                 padding: 12px 12px;
#                 border: 1px solid #bdc3c7;
#                 border-radius: 4px;
#                 resize: vertical;
#                 min-height: 100px;
#             }

#             input[type="file"] {
#                 color: #34495e;
#                 border: 1px solid #bdc3c7;
#                 padding: 8px 12px;
#                 font-size: 14px;
#                 background: #ecf0f1;
#                 border-radius: 4px;
#             }

#             input[type="submit"] {
#                 background: #3498db;
#                 color: white;
#                 padding: 12px 20px;
#                 border: none;
#                 border-radius: 4px;
#                 cursor: pointer;
#                 font-size: 16px;
#                 font-weight: bold;
#                 transition: background 0.3s ease;
#             }

#             input[type="submit"]:hover {
#                 background: #2980b9;
#             }

#             @media (max-width: 768px) {
#                 .container {
#                     padding: 15px;
#                 }
#                 form {
#                     gap: 15px;
#                 }
#             }
#         </style>
#     </head>
# <body>
#     <div class="container">
#         <h1>Security Mechanism Form</h1>
#         <form action="/submit/{{ user_id }}" method="post" enctype="multipart/form-data">
#             {% for index, row in data.iterrows() %}
#                 <div class="question-card">
#                     <h3>{{ row['Security Mechanism'] }}</h3>
#                     {% if row['Description'] %}
#                         <div class="description">{{ row['Description'] }}</div>
#                     {% endif %}
#                     <input type="hidden" name="sr_no_{{ index }}" value="{{ row['Ques-ID'] }}">
#                     <div class="form-group">
#                         <label for="domain_control_{{ index }}">Domain Control:</label>
#                         <select id="domain_control_{{ index }}" name="domain_control_{{ index }}">
#                             {% for choice in row['Domain Control Choices'].split(', ') %}
#                                 {% if choice.strip() != '' %}
#                                     <option value="{{ choice }}">{{ choice }}</option>
#                                 {% endif %}
#                             {% endfor %}
#                         </select>
#                     </div>
#                     <div class="form-group">
#                         <label for="description_{{ index }}">Provide a Description:</label>
#                         <textarea 
#                             id="description_{{ index }}" 
#                             name="description_{{ index }}" 
#                             placeholder="Enter your description here..."></textarea>
#                     </div>
#                     <div class="form-group">
#                         <label for="file_{{ index }}">Upload Image:</label>
#                         <input type="file" id="file_{{ index }}" name="file_{{ index }}">
#                     </div>
#                 </div>
#             {% endfor %}
#             <input type="submit" value="Submit">
#         </form>
#     </div>

#     <!-- Add JavaScript to handle the placeholder -->
#     <script>
#         document.addEventListener("DOMContentLoaded", function() {
#             // Wait for the DOM to fully load
#             const selects = document.querySelectorAll('select');
            
#             // Add the "Select" placeholder to each dropdown
#             selects.forEach(select => {
#                 // Create a new option element for "Select"
#                 const placeholder = document.createElement('option');
#                 placeholder.value = '';
#                 placeholder.textContent = 'Select';
#                 placeholder.selected = true;  // Make it the default selected option
#                 placeholder.disabled = true; // Disable it to prevent selection
#                 placeholder.hidden = true;   // Hide it from the dropdown list

#                 // Insert the placeholder as the first option
#                 select.insertBefore(placeholder, select.firstChild);
#             });

#             // Add form submission validation
#             const form = document.querySelector('form');
#             form.addEventListener('submit', function(e) {
#                 // Check each dropdown for the placeholder selection
#                 let isValid = true;
#                 selects.forEach(select => {
#                     if (select.options[0].value === '' && select.options[0].selected) {
#                         isValid = false;
#                     }
#                 });
                
#                 if (!isValid) {
#                     e.preventDefault();
#                     alert('Please select an option for all dropdowns before submitting.');
#                 } else {
#                     // Remove the placeholder selected attribute if still present
#                     selects.forEach(select => {
#                         const placeholder = select.options[0];
#                         if (placeholder.value === '' && placeholder.selected) {
#                             placeholder.selected = false;
#                         }
#                     });
#                 }
#             });
#         });
#     </script>

# </body>
#     </html>
#     """
    
#     template = Template(html_template)
#     html_content = template.render(data=df, user_id=user_id)
    
#     output_file = os.path.join(directory, 'index.html')
#     with open(output_file, 'w') as file:
#         file.write(html_content)
    
#     print(f"HTML form generated and saved as {output_file}")
    
#     return output_file

# def find_json_file(directory):
#     for filename in os.listdir(directory):
#         if filename.endswith('.json'):
#             return os.path.join(directory, filename)
#     return None

# def decode_base64_email(encoded_email):
#     return base64.b64decode(encoded_email).decode('utf-8')

# def send_email(static_email_address,vendor_email, subject, body):
#     sender_email = "laura.ai@cetbix.com"
#     sender_password = "mf#!TKKSuBF/(MYKaeddFs52!)"
#     smtp_server = "smtp.cetbix.com"
#     smtp_port = 587

#     # Create the email message
#     message = MIMEMultipart()
#     message['From'] = static_email_address
#     message['Sender'] = sender_email
#     message['To'] = vendor_email
#     message['Subject'] = subject
#     message.attach(MIMEText(body, 'plain', 'utf-8'))  # Explicitly set encoding to UTF-8

#     try:
#         # Connect to the SMTP server
#         server = smtplib.SMTP(smtp_server, smtp_port)
#         server.set_debuglevel(1)  # Enable debug output
#         server.starttls()

#         # Login to the SMTP server
#         server.login(sender_email, sender_password)
#         server.sendmail(sender_email, vendor_email, message.as_string())
#         server.quit()
#         print(f"Email sent to {vendor_email}")
#     except UnicodeEncodeError as e:
#         print(f"Unicode encoding error: {e}")
#     except Exception as e:
#         print(f"Failed to send email: {e}")

# def process_directory(directory):
#     user_id = os.path.basename(directory)
#     output_file = generate_html_form(directory, user_id)
#     json_file = find_json_file(directory)
#     if json_file:
#         with open(json_file, 'r') as file:
#             data = json.load(file)
#         vendor_email = decode_base64_email(data['vendorEmail'])
#         static_email_address = decode_base64_email(data['staticEmailAddress'])
#         url = f"https://fcf1-2a01-4f8-c2c-afe2-00-1.ngrok-free.app/form/{user_id}"
#         subject = "Action Required: Security Mechanism Form Link"
#         body = (
#             f"Dear Sir/Madam,\n\n"
#             f"I hope this email finds you well. As part of Cetbix's security process, "
#             f"we kindly request you to complete the Security Mechanism Form using the link below:\n\n"
#             f"{url}\n\n"
#             f"Please ensure the form is completed at your earliest convenience. If you have any questions "
#             f"or require assistance, feel free to reach out to us.\n\n"
#             f"Best regards,\n"
#             f"Security Team\n"
#             f"Cetbix\n"
#         )
#         send_email(static_email_address,vendor_email, subject, body)
#     else:
#         print(f"No .json file found in {directory}")

# if __name__ == "__main__":
#     path = "User"
#     observer = Observer()
#     event_handler = FolderHandler()
#     observer.schedule(event_handler, path, recursive=False)
#     observer.start()
#     print(f"Monitoring directory: {path}")
#     try:
#         while True:
#             time.sleep(1)
#     except KeyboardInterrupt:
#         observer.stop()
#     observer.join()


# ---------------------------------------------------------
# parallel updated code

import os
import json
import base64
import pandas as pd
from jinja2 import Template
from flask import Flask, render_template, request, redirect, url_for
from werkzeug.utils import secure_filename
import io
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import time
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import threading

class FolderHandler(FileSystemEventHandler):
    def on_created(self, event):
        if event.is_directory:
            print(f"New folder detected: {event.src_path}")
            directory = event.src_path
            # Start a new thread to process the directory
            threading.Thread(target=process_directory, args=(directory,)).start()

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads/'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

def generate_html_form(directory, user_id, timeout=360):
    excel_file = os.path.join(directory, 'empty.xlsx')
    start_time = time.time()
    
    while not os.path.exists(excel_file):
        elapsed_time = time.time() - start_time
        if elapsed_time > timeout:
            print(f"Timeout reached for directory: {directory}. Stopping monitoring.")
            return None
        print(f"Waiting for 'empty.xlsx' to be added to the directory: {directory} ({elapsed_time:.2f}/{timeout} seconds)")
        time.sleep(5)

    print(f"'empty.xlsx' file found in the directory: {directory}")
    
    try:
        df = pd.read_excel(excel_file)
    except Exception as e:
        print(f"Error reading the Excel file: {e}")
        return
    
    # Handle NaN values by converting them to empty strings
    df = df.fillna('')
    
    html_template = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Security Mechanism Form</title>
        <style>
            /* Add your CSS styles here */
            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
                font-family: 'Arial', sans-serif;
            }

            body {
                background: #f5f7fa;
                padding: 20px;
                line-height: 1.6;
            }

            .container {
                max-width: 1200px;
                margin: 0 auto;
                background: white;
                padding: 30px;
                border-radius: 10px;
                box-shadow: 0 0 20px rgba(0, 0, 0, 0.1);
            }

            h1 {
                color: #2c3e50;
                text-align: center;
                margin-bottom: 30px;
            }

            form {
                display: flex;
                flex-direction: column;
                gap: 25px;
                background: #ffffff;
            }

            .question-card {
                padding: 20px;
                background: #ffffff;
                border-radius: 8px;
                box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
            }

            h3 {
                color: #34495e;
                margin-bottom: 10px;
            }

            .description {
                color: #7f8c8d;
                font-size: 0.9em;
                margin-bottom: 15px;
            }

            .form-group {
                margin-top: 15px;
            }

            label {
                display: block;
                margin-bottom: 8px;
                font-weight: 500;
                color: #2c3e50;
            }

            select {
                width: 100%;
                padding: 8px 12px;
                border: 1px solid #bdc3c7;
                border-radius: 4px;
                font-size: 14px;
            }

            textarea {
                width: 100%;
                padding: 12px 12px;
                border: 1px solid #bdc3c7;
                border-radius: 4px;
                resize: vertical;
                min-height: 100px;
            }

            input[type="file"] {
                color: #34495e;
                border: 1px solid #bdc3c7;
                padding: 8px 12px;
                font-size: 14px;
                background: #ecf0f1;
                border-radius: 4px;
            }

            input[type="submit"] {
                background: #3498db;
                color: white;
                padding: 12px 20px;
                border: none;
                border-radius: 4px;
                cursor: pointer;
                font-size: 16px;
                font-weight: bold;
                transition: background 0.3s ease;
            }

            input[type="submit"]:hover {
                background: #2980b9;
            }

            @media (max-width: 768px) {
                .container {
                    padding: 15px;
                }
                form {
                    gap: 15px;
                }
            }
        </style>
    </head>
<body>
    <div class="container">
        <h1>Security Mechanism Form</h1>
        <form action="/submit/{{ user_id }}" method="post" enctype="multipart/form-data">
            {% for index, row in data.iterrows() %}
                <div class="question-card">
                    <h3>{{ row['Security Mechanism'] }}</h3>
                    {% if row['Description'] %}
                        <div class="description">{{ row['Description'] }}</div>
                    {% endif %}
                    <input type="hidden" name="sr_no_{{ index }}" value="{{ row['Ques-ID'] }}">
                    <div class="form-group">
                        <label for="domain_control_{{ index }}">Domain Control:</label>
                        <select id="domain_control_{{ index }}" name="domain_control_{{ index }}">
                            {% for choice in row['Domain Control Choices'].split(', ') %}
                                {% if choice.strip() != '' %}
                                    <option value="{{ choice }}">{{ choice }}</option>
                                {% endif %}
                            {% endfor %}
                        </select>
                    </div>
                    <div class="form-group">
                        <label for="description_{{ index }}">Provide a Description:</label>
                        <textarea 
                            id="description_{{ index }}" 
                            name="description_{{ index }}" 
                            placeholder="Enter your description here..."></textarea>
                    </div>
                    <div class="form-group">
                        <label for="file_{{ index }}">Upload Image:</label>
                        <input type="file" id="file_{{ index }}" name="file_{{ index }}">
                    </div>
                </div>
            {% endfor %}
            <input type="submit" value="Submit">
        </form>
    </div>

    <!-- Add JavaScript to handle the placeholder -->
    <script>
        document.addEventListener("DOMContentLoaded", function() {
            // Wait for the DOM to fully load
            const selects = document.querySelectorAll('select');
            
            // Add the "Select" placeholder to each dropdown
            selects.forEach(select => {
                // Create a new option element for "Select"
                const placeholder = document.createElement('option');
                placeholder.value = '';
                placeholder.textContent = 'Select';
                placeholder.selected = true;  // Make it the default selected option
                placeholder.disabled = true; // Disable it to prevent selection
                placeholder.hidden = true;   // Hide it from the dropdown list

                // Insert the placeholder as the first option
                select.insertBefore(placeholder, select.firstChild);
            });

            // Add form submission validation
            const form = document.querySelector('form');
            form.addEventListener('submit', function(e) {
                // Check each dropdown for the placeholder selection
                let isValid = true;
                selects.forEach(select => {
                    if (select.options[0].value === '' && select.options[0].selected) {
                        isValid = false;
                    }
                });
                
                if (!isValid) {
                    e.preventDefault();
                    alert('Please select an option for all dropdowns before submitting.');
                } else {
                    // Remove the placeholder selected attribute if still present
                    selects.forEach(select => {
                        const placeholder = select.options[0];
                        if (placeholder.value === '' && placeholder.selected) {
                            placeholder.selected = false;
                        }
                    });
                }
            });
        });
    </script>

</body>
    </html>
    """
    
    template = Template(html_template)
    html_content = template.render(data=df, user_id=user_id)
    
    output_file = os.path.join(directory, 'index.html')
    with open(output_file, 'w') as file:
        file.write(html_content)
    
    print(f"HTML form generated and saved as {output_file}")
    
    return output_file

def find_json_file(directory):
    for filename in os.listdir(directory):
        if filename.endswith('.json'):
            return os.path.join(directory, filename)
    return None

def decode_base64_email(encoded_email):
    return base64.b64decode(encoded_email).decode('utf-8')

def send_email(static_email_address, vendor_email, subject, body):
    sender_email = "laura.ai@cetbix.com"
    sender_password = "mf#!TKKSuBF/(MYKaeddFs52!)"
    smtp_server = "smtp.cetbix.com"
    smtp_port = 587

    # Create the email message
    message = MIMEMultipart()
    message['From'] = static_email_address
    message['Sender'] = sender_email
    message['To'] = vendor_email
    message['Subject'] = subject
    message.attach(MIMEText(body, 'plain', 'utf-8'))  # Explicitly set encoding to UTF-8

    try:
        # Connect to the SMTP server
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.set_debuglevel(1)  # Enable debug output
        server.starttls()

        # Login to the SMTP server
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, vendor_email, message.as_string())
        server.quit()
        print(f"Email sent to {vendor_email}")
    except UnicodeEncodeError as e:
        print(f"Unicode encoding error: {e}")
    except Exception as e:
        print(f"Failed to send email: {e}")

def process_directory(directory):
    user_id = os.path.basename(directory)
    output_file = generate_html_form(directory, user_id)
    if output_file is None:
        return  # Stop processing if the timeout is reached
    
    json_file = find_json_file(directory)
    if json_file:
        with open(json_file, 'r') as file:
            data = json.load(file)
        vendor_email = decode_base64_email(data['vendorEmail'])
        static_email_address = decode_base64_email(data['staticEmailAddress'])
        url = f"https://e949-2a01-4f8-c2c-afe2-00-1.ngrok-free.app/form/{user_id}"
        subject = "Action Required: Security Mechanism Form Link"
        body = (
            f"Dear Sir/Madam,\n\n"
            f"I hope this email finds you well. As part of Cetbix's security process, "
            f"we kindly request you to complete the Security Mechanism Form using the link below:\n\n"
            f"{url}\n\n"
            f"Please ensure the form is completed at your earliest convenience. If you have any questions "
            f"or require assistance, feel free to reach out to us.\n\n"
            f"Best,\n"
            f"Security Team\n"
            f"Cetbix\n"
        )
        send_email(static_email_address, vendor_email, subject, body)
    else:
        print(f"No .json file found in {directory}")

if __name__ == "__main__":
    path = "User"
    observer = Observer()
    event_handler = FolderHandler()
    observer.schedule(event_handler, path, recursive=False)
    observer.start()
    print(f"Monitoring directory: {path}")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()