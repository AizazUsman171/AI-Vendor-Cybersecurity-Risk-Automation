# from flask import Flask, request, jsonify, send_file, abort
# from flask_cors import CORS  # Added for CORS support
# import os
# import shutil
# import base64
# import json
# import openpyxl
# import io
# import time
# import concurrent.futures
# from threading import Lock
# import requests
# from dotenv import load_dotenv
# import sys
# import re
# import magic  # For MIME type detection

# load_dotenv()
# CORS(app, resources={r"/*": {"origins": "*"}})  # Enable CORS for all routes

# # Configuration
# app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024
# ALLOWED_EXTENSIONS = {'xlsx', 'xls'}
# PROCESSED_DIR = os.path.join('User')
# os.makedirs(PROCESSED_DIR, exist_ok=True)

# # Thread-safe lock for unanswered questions
# unanswered_lock = Lock()

# prompt_template = """
# Act as a knowledgeable contact person representing {vender}, Your task is to provide professional responses to questions about your product {assessment_name}, even if you don't have explicit knowledge of the answer.

# Question: {question}

# Instructions:
# 1. Your response must be JSON format with two keys: "Domain Control" and "Description".
# 2. For "Domain Control", select one word from here: {domain_control_choices}.
# 3. For "Description", write a concise and informative explanation in exactly 20 words.
# 4. Ensure the response is professional, aligns with the company's domain, and addresses the question effectively.

# Example Output:
#   "Domain Control": "Security",
#   "Description": "Our company specializes in advanced security solutions, ensuring robust protection for your data and systems. With cutting-edge technology and expert support, we deliver tailored security measures to meet your business needs."

# Now, answer the following question based on the above guidelines:
# Question: {question}

# Critical Requirement:
# - Output ONLY the JSON object. Do NOT include markdown, additional text, or explanations.
# - Never leave any JSON field empty. If unsure, make a professional educated guess.
# """

# xray_prompt_template = """
# Generate a Google x-ray search query to find documents (PDF, DOC, DOCX) related to the following question: {question} for the product {assessment_name} by {vender}.

# Include relevant keywords in quotes only for exact phrases. Use site-specific and filetype-specific filters properly. Use logical grouping with parentheses for OR operators.

# Only output the query string.
# """

# perplexity_search_template = """
# Find relevant documents (preferably PDF, DOC, or DOCX) that address the following query: {query}

# Please include direct download links where possible, not just document listing pages.
# Focus on publicly available PDFs from official sources or technical documentation.

# For each result, provide:
# 1. The direct URL to the document (not to a download page)
# 2. A brief description of what the document contains
# 3. The source/organization

# Prioritize results from trusted sources like Microsoft, AWS, Google Cloud, or industry standards bodies.
# """

# def allowed_file(filename):
#     return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# def save_request_json(data, directory_path):
#     filename = 'request.json'
#     file_path = os.path.join(directory_path, filename)
#     try:
#         with open(file_path, 'w') as json_file:
#             json.dump(data, json_file, indent=4)
#         print(f"Saved request JSON to {file_path}", flush=True)
#     except Exception as e:
#         print(f"Error saving request JSON: {e}", flush=True)

# def save_data_rows_json(data_rows, directory_path, filename):
#     base_filename = os.path.splitext(filename)[0]
#     json_filename = f"{base_filename}_data_rows.json"
#     json_file_path = os.path.join(directory_path, json_filename)
#     try:
#         with open(json_file_path, 'w') as json_file:
#             json.dump(data_rows, json_file, indent=4)
#         print(f"Saved data rows JSON to {json_file_path}", flush=True)
#     except Exception as e:
#         print(f"Error saving data rows JSON: {e}", flush=True)

# def create_new_processed_excel(updated_data, processed_file_path):
#     try:
#         wb = openpyxl.Workbook()
#         ws = wb.active
#         ws.title = "Processed Data"

#         # Add headers
#         headers = [
#             "Sr No.",
#             "Type",
#             "Security Service",
#             "Ques-ID",
#             "Security Mechanism",
#             "Domain Control",
#             "Description",
#             "Domain Control Choices"
#         ]
#         ws.append(headers)

#         # Add data rows
#         for row_data in updated_data:
#             ws.append([
#                 row_data.get("sr no", ""),
#                 row_data.get("type", ""),
#                 row_data.get("Security Service", ""),
#                 row_data.get("question_id", ""),
#                 row_data.get("question", ""),
#                 row_data.get("domain_control", ""),
#                 row_data.get("description", ""),
#                 row_data.get("domain_control_choices", "")
#             ])

#         wb.save(processed_file_path)
#         print(f"Created new processed Excel at {processed_file_path}", flush=True)
#         return True
#     except Exception as e:
#         print(f"Error creating new processed Excel: {e}", flush=True)
#         return False

# def get_perplexity_response(question, domain_control_choices, vender, assessment_name):
#     max_retries = 1
#     retry_delay = 1
    
#     if isinstance(domain_control_choices, str):
#         domain_control_choices_list = [choice.strip() for choice in domain_control_choices.split(',')]
#     else:
#         domain_control_choices_list = domain_control_choices

#     for attempt in range(max_retries):
#         try:
#             # Format the prompt with the template
#             formatted_prompt = prompt_template.format(
#                 vender=vender,
#                 assessment_name=assessment_name,
#                 question=question,
#                 domain_control_choices=domain_control_choices
#             )
            
#             # Use direct API call
#             url = "https://api.perplexity.ai/chat/completions"
#             payload = {
#                 "model": "sonar-pro",
#                 "messages": [
#                     {"role": "system", "content": "Use up-to-date information. Prioritize recent and current information in your answers."},
#                     {"role": "user", "content": formatted_prompt}
#                 ]
#             }
#             headers = {
#                 "Authorization": f"Bearer {os.getenv('PPLX_API_KEY')}",
#                 "Content-Type": "application/json"
#             }
            
#             response = requests.post(url, json=payload, headers=headers)
#             response_data = response.json()
            
#             # Extract the content from the response
#             response_content = response_data['choices'][0]['message']['content']
            
#             # Clean up the response content
#             response_content = response_content.strip()
#             # Remove any markdown code block indicators if present
#             if response_content.startswith("```json"):
#                 response_content = response_content.strip("```json").strip()
#             elif response_content.startswith("```"):
#                 response_content = response_content.strip("```").strip()
                
#             response_json = json.loads(response_content)
            
#             domain_control = response_json.get("Domain Control", "").strip()
#             description = response_json.get("Description", "").strip()
            
#             if domain_control != "" and description != "" and domain_control in domain_control_choices_list:
#                 print(f"Valid response for '{question}': {response_json}", flush=True)
#                 return response_json
#             print(f"Empty/invalid response for '{question}', retrying... (Attempt {attempt + 1}/{max_retries})", flush=True)
#         except json.JSONDecodeError:
#             print(f"Invalid JSON response for '{question}', retrying... (Attempt {attempt + 1}/{max_retries})", flush=True)
#         except Exception as e:
#             print(f"API error for '{question}': {str(e)}, retrying... (Attempt {attempt + 1}/{max_retries})", flush=True)
#         time.sleep(retry_delay)

#     print(f"Max retries reached for question: {question}", flush=True)
#     return {'Domain Control': '', 'Description': ''}

# def get_xray_query(question, vender, assessment_name):
#     url = "https://api.perplexity.ai/chat/completions"
#     formatted_prompt = xray_prompt_template.format(
#         vender=vender, 
#         question=question, 
#         assessment_name=assessment_name
#     )
    
#     payload = {
#         "model": "sonar",
#         "messages": [
#             {"role": "user", "content": formatted_prompt}
#         ]
#     }
#     headers = {
#         "Authorization": f"Bearer {os.getenv('PPLX_API_KEY')}",
#         "Content-Type": "application/json"
#     }
    
#     response = requests.post(url, json=payload, headers=headers)
#     response_data = response.json()
#     return response_data['choices'][0]['message']['content'].strip()

# def search_perplexity(query):
#     """
#     Search using Perplexity AI with improved document URL extraction
#     """
#     try:
#         url = "https://api.perplexity.ai/chat/completions"
#         formatted_prompt = perplexity_search_template.format(query=query)
        
#         payload = {
#             "model": "sonar",
#             "messages": [
#                 {"role": "user", "content": formatted_prompt}
#             ]
#         }
#         headers = {
#             "Authorization": f"Bearer {os.getenv('PPLX_API_KEY')}",
#             "Content-Type": "application/json"
#         }
        
#         response = requests.post(url, json=payload, headers=headers)
#         response_data = response.json()
#         response_content = response_data['choices'][0]['message']['content']
        
#         # Prioritize URLs by likelihood of being direct document links
#         # First look for direct PDF links
#         pdf_urls = re.findall(r'https?://[^\s)]+\.pdf', response_content, re.IGNORECASE)
#         if pdf_urls:
#             print(f"Found direct PDF URL: {pdf_urls[0]}", flush=True)
#             return pdf_urls[0]
            
#         # Then look for documents with other common extensions
#         document_extensions = ['.doc', '.docx', '.xlsx', '.ppt', '.pptx']
#         for ext in document_extensions:
#             urls = re.findall(r'https?://[^\s)]+' + ext, response_content, re.IGNORECASE)
#             if urls:
#                 print(f"Found document URL: {urls[0]}", flush=True)
#                 return urls[0]
        
#         # Try to find URLs associated with specific patterns suggesting a document link
#         document_indicators = [
#             r'https?://[^\s)]+download[^\s)]+',
#             r'https?://[^\s)]+/doc[^\s)]+',
#             r'https?://[^\s)]+/documentation[^\s)]+',
#             r'https?://[^\s)]+/papers[^\s)]+',
#             r'https?://[^\s)]+/publications[^\s)]+',
#             r'https?://[^\s)]+/resources[^\s)]+',
#         ]
        
#         for pattern in document_indicators:
#             urls = re.findall(pattern, response_content, re.IGNORECASE)
#             if urls:
#                 print(f"Found potential document URL from pattern: {urls[0]}", flush=True)
#                 return urls[0]
                
#         # If no document URLs found, try to extract any URL from citations
#         urls = re.findall(r'https?://[^\s)]+', response_content)
#         if urls:
#             # Filter out common non-document websites
#             filtered_urls = [url for url in urls if not any(domain in url.lower() for domain in 
#                             ['twitter.com', 'facebook.com', 'youtube.com', 'instagram.com'])]
#             if filtered_urls:
#                 print(f"Found URL in response: {filtered_urls[0]}", flush=True)
#                 return filtered_urls[0]
        
#         print(f"No URLs found in response for query: '{query}'", flush=True)
#         return None
#     except Exception as e:
#         print(f"Error searching for query '{query}': {str(e)}", flush=True)
#         return None

# def is_valid_pdf(content):
#     """
#     More flexible PDF validation checking for common signatures
#     """
#     # Look for PDF signature anywhere in the first 1024 bytes
#     if b'%PDF-' in content[:1024]:
#         return True
#     # Some PDFs might have whitespace before the signature
#     if b'PDF-' in content[:1024]:
#         return True
#     return False

# def download_document(url, save_path):
#     try:
#         # Comprehensive browser emulation headers
#         headers = {
#             'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
#             'Accept': 'application/pdf,text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
#             'Accept-Language': 'en-US,en;q=0.9',
#             'Accept-Encoding': 'gzip, deflate, br',
#             'Connection': 'keep-alive',
#             'Upgrade-Insecure-Requests': '1',
#             'Sec-Fetch-Site': 'none',
#             'Sec-Fetch-Mode': 'navigate',
#             'Sec-Fetch-User': '?1',
#             'Sec-Fetch-Dest': 'document',
#             'Pragma': 'no-cache',
#             'Cache-Control': 'no-cache',
#         }
        
#         # First get the URL without streaming to check redirects and headers
#         head_response = requests.head(url, headers=headers, allow_redirects=True, timeout=10)
#         final_url = head_response.url
#         content_type = head_response.headers.get('Content-Type', '').lower()
#         print(f"Final URL after redirects: {final_url}, Content-Type: {content_type}", flush=True)
        
#         # Check for common error status codes
#         if head_response.status_code in [403, 404, 500]:
#             print(f"Server returned status {head_response.status_code} for {final_url}", flush=True)
#             return False, f"Server error: HTTP {head_response.status_code}"
        
#         # Now stream the response to handle large files
#         response = requests.get(final_url, headers=headers, stream=True, timeout=30)
        
#         if response.status_code == 200:
#             # Check content type and URL
#             content_type = response.headers.get('Content-Type', '').lower()
#             is_pdf_url = final_url.lower().endswith('.pdf')
            
#             # Download a small portion first to check if it's a PDF
#             content_preview = next(response.iter_content(chunk_size=1024))
            
#             # More flexible PDF detection
#             is_likely_pdf = (
#                 is_valid_pdf(content_preview) or 
#                 ('pdf' in content_type) or 
#                 is_pdf_url or
#                 (b'%PDF' in content_preview)
#             )
            
#             if is_likely_pdf:
#                 # It's likely a PDF, download the full content
#                 with open(save_path, 'wb') as f:
#                     f.write(content_preview)  # Write the preview we already downloaded
#                     # Continue downloading the rest
#                     for chunk in response.iter_content(chunk_size=8192):
#                         if chunk:
#                             f.write(chunk)
                
#                 # Verify the downloaded file is actually a PDF
#                 try:
#                     file_size = os.path.getsize(save_path)
#                     if file_size > 1000:  # At least 1KB in size
#                         print(f"Downloaded valid PDF to {save_path}, size: {file_size} bytes", flush=True)
#                         return True, None
#                     else:
#                         print(f"Downloaded file is too small: {file_size} bytes", flush=True)
#                         if os.path.exists(save_path):
#                             os.remove(save_path)
#                         return False, "Downloaded file is too small or invalid"
#                 except Exception as e:
#                     print(f"Error verifying PDF: {e}", flush=True)
#                     if os.path.exists(save_path):
#                         os.remove(save_path)
#                     return False, f"PDF verification failed: {str(e)}"
#             else:
#                 print(f"Content is not a PDF. Content-Type: {content_type}, URL: {final_url}", flush=True)
#                 return False, "Content is not a valid PDF"
        
#         print(f"Failed to download document from {final_url}: Status {response.status_code}", flush=True)
#         return False, f"Server returned status {response.status_code}"
#     except requests.exceptions.Timeout:
#         print(f"Timeout downloading document from {url}", flush=True)
#         return False, "Request timed out"
#     except requests.exceptions.ConnectionError:
#         print(f"Connection error downloading document from {url}", flush=True)
#         return False, "Connection error"
#     except Exception as e:
#         print(f"Error downloading document from {url}: {e}", flush=True)
#         return False, f"Unexpected error: {str(e)}"

# def try_alternative_download_methods(url, save_path):
#     """
#     Try multiple methods to download a valid PDF document
#     """
#     # Method 1: Direct download
#     success, error_msg = download_document(url, save_path)
#     if success:
#         return True, None
    
#     print(f"Direct download failed: {error_msg}", flush=True)
    
#     # Method 2: Try with different User-Agent
#     try:
#         headers = {
#             'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.0 Safari/605.1.15',
#             'Accept': 'application/pdf,*/*;q=0.8',
#             'Referer': 'https://www.google.com/',
#         }
#         head_response = requests.head(url, headers=headers, allow_redirects=True, timeout=10)
#         if head_response.status_code in [403, 404, 500]:
#             print(f"Alternative User-Agent failed: HTTP {head_response.status_code}", flush=True)
#             return False, f"Server error: HTTP {head_response.status_code}"
        
#         response = requests.get(url, headers=headers, stream=True, timeout=30)
#         if response.status_code == 200:
#             content_preview = next(response.iter_content(chunk_size=1024))
#             if is_valid_pdf(content_preview) or b'%PDF' in content_preview:
#                 with open(save_path, 'wb') as f:
#                     f.write(content_preview)
#                     for chunk in response.iter_content(chunk_size=8192):
#                         if chunk:
#                             f.write(chunk)
#                 file_size = os.path.getsize(save_path)
#                 if file_size > 1000:
#                     print(f"Downloaded valid PDF using alternative User-Agent to {save_path}", flush=True)
#                     return True, None
#                 else:
#                     print(f"Alternative User-Agent file too small: {file_size} bytes", flush=True)
#                     if os.path.exists(save_path):
#                         os.remove(save_path)
#                     return False, "Downloaded file is too small"
#     except Exception as e:
#         print(f"Alternative User-Agent download failed: {e}", flush=True)
#         return False, f"Alternative User-Agent failed: {str(e)}"
    
#     # Method 3: Try to follow internal redirects and find actual document URL
#     try:
#         # For sites like Scribd, Microsoft, etc. that have download pages
#         if "scribd.com" in url or "microsoft.com" in url or "download" in url:
#             headers = {
#                 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
#             }
#             response = requests.get(url, headers=headers, timeout=30)
#             if response.status_code == 200:
#                 # Try to find PDF links in the HTML
#                 html_content = response.text
#                 pdf_links = re.findall(r'href=[\'"]?([^\'" >]+\.pdf)', html_content)
#                 for pdf_link in pdf_links:
#                     # Convert relative to absolute URL if needed
#                     if not pdf_link.startswith('http'):
#                         if pdf_link.startswith('/'):
#                             base_url = '/'.join(url.split('/')[:3])  # http(s)://domain.com
#                             pdf_link = base_url + pdf_link
#                         else:
#                             pdf_link = url.rsplit('/', 1)[0] + '/' + pdf_link
                    
#                     print(f"Found PDF link in page: {pdf_link}", flush=True)
#                     success, error_msg = download_document(pdf_link, save_path)
#                     if success:
#                         return True, None
#                     print(f"Failed to download embedded PDF link: {error_msg}", flush=True)
#     except Exception as e:
#         print(f"Failed to find PDF links in download page: {e}", flush=True)
#         return False, f"Embedded link parsing failed: {str(e)}"
    
#     print(f"All download methods failed for URL: {url}", flush=True)
#     return False, "All download methods failed"

# def process_excel_data(data, vender, unique_id, filename, file_data, assessment_name):
#     empty_rows = []
#     updated_data = []
#     unanswered_questions = []
#     downloaded_documents = []
#     count = 0

#     for idx, row in enumerate(data, start=2):
#         question_id = row.get("question_id")
#         question = row.get("question")

#         domain_control_choices = row.get("domain_control_choices")
#         if domain_control_choices is None:  # Set default if it's None
#             domain_control_choices = "Yes, No, N/A"

#         response_json = get_perplexity_response(question, domain_control_choices, vender, assessment_name)

#         updated_data.append({
#             "sr no": row.get("sr no"),
#             "type": row.get("type"),
#             "Security Service": row.get("Security Service"),
#             "question_id": question_id,
#             "question": question,
#             "domain_control": response_json.get("Domain Control"),
#             "description": response_json.get("Description"),
#             "domain_control_choices": domain_control_choices
#         })

#         if response_json.get("Domain Control", "") == "" or response_json.get("Description", "") == "":
#             print(f"Adding to unanswered_questions: {question_id} - {question}", flush=True)
#             unanswered_questions.append({
#                 "question_id": question_id,
#                 "filename": filename,
#                 "unique_id": unique_id,
#                 "question": question,
#                 "domain_control_choices": domain_control_choices,
#                 "file_data": file_data
#             })
#             empty_rows.append(row)

#         if "attach" in question.lower():
#             count += 1
#             xray_query = get_xray_query(question, vender, assessment_name)
            
#             # Use Perplexity for search instead of Google
#             document_url = search_perplexity(xray_query)
            
#             if document_url:
#                 directory_path = os.path.join(PROCESSED_DIR, unique_id)
#                 os.makedirs(directory_path, exist_ok=True)
#                 save_path = os.path.join(directory_path, f"question_{question_id}_document.pdf")
                
#                 # Try downloading with enhanced methods
#                 success, error_msg = try_alternative_download_methods(document_url, save_path)
#                 if success:
#                     # Verify the file is not empty and is actually a PDF
#                     if os.path.exists(save_path) and os.path.getsize(save_path) > 1000:
#                         with open(save_path, 'rb') as f:
#                             document_data = base64.b64encode(f.read()).decode('utf-8')
#                         downloaded_documents.append({
#                             "Ques-Id": question_id,
#                             "encoded_image": document_data
#                         })
#                         print(f"Successfully processed document for question {question_id}", flush=True)
#                     else:
#                         print(f"Downloaded file is invalid for question {question_id}", flush=True)
#                         unanswered_questions.append({
#                             "question_id": question_id,
#                             "filename": filename,
#                             "unique_id": unique_id,
#                             "question": question,
#                             "domain_control_choices": domain_control_choices,
#                             "file_data": file_data,
#                             "error": "Downloaded file is too small or invalid"
#                         })
#                 else:
#                     print(f"Download failed for question {question_id}: {error_msg}", flush=True)
#                     unanswered_questions.append({
#                         "question_id": question_id,
#                         "filename": filename,
#                         "unique_id": unique_id,
#                         "question": question,
#                         "domain_control_choices": domain_control_choices,
#                         "file_data": file_data,
#                         "error": error_msg
#                     })
#             else:
#                 unanswered_questions.append({
#                     "question_id": question_id,
#                     "filename": filename,
#                     "unique_id": unique_id,
#                     "question": question,
#                     "domain_control_choices": domain_control_choices,
#                     "file_data": file_data,
#                     "error": "No document URL found"
#                 })
#                 print(f"No document found for question {question_id}", flush=True)

#     return updated_data, empty_rows, unanswered_questions, downloaded_documents, count

# def encode_base64(data):
#     if isinstance(data, str):
#         data = data.encode("utf-8")
#     return base64.b64encode(data).decode("utf-8")

# def save_unanswered_questions(unanswered_questions, directory_path):
#     if not unanswered_questions:
#         print("No unanswered questions to save.", flush=True)
#         return

#     unanswered_file_path = os.path.join(directory_path, "empty.xlsx")
#     print(f"Starting save_unanswered_questions: {len(unanswered_questions)} questions to process", flush=True)
#     try:
#         wb = openpyxl.Workbook()
#         ws = wb.active
#         ws.title = "Unanswered Questions"

#         first_question = unanswered_questions[0]
#         print(f"Loading original workbook for question ID: {first_question['question_id']}", flush=True)
#         original_wb = openpyxl.load_workbook(io.BytesIO(base64.b64decode(first_question["file_data"])))
#         original_ws = original_wb.active
#         headers = [cell.value for cell in original_ws[1]]
#         ws.append(headers)
#         print(f"Headers: {headers}", flush=True)

#         for question in unanswered_questions:
#             print(f"Processing question: {question['question_id']} - {question['question']}", flush=True)
#             original_wb = openpyxl.load_workbook(io.BytesIO(base64.b64decode(question["file_data"])))
#             original_ws = original_wb.active
#             found = False
#             for row in original_ws.iter_rows(min_row=2, values_only=True):
#                 if row[4] == question["question"]:
#                     ws.append(row)
#                     print(f"Added row for question ID: {question['question_id']}", flush=True)
#                     found = True
#                     break
#             if not found:
#                 print(f"No matching row found for question ID: {question['question_id']}", flush=True)

#         print(f"Saving to {unanswered_file_path}", flush=True)
#         wb.save(unanswered_file_path)
#         print(f"Saved successfully. File exists: {os.path.exists(unanswered_file_path)}", flush=True)
#     except Exception as e:
#         print(f"Failed to save unanswered questions: {str(e)}", flush=True)
#         raise

# def process_single_file(file_obj, vendor_contact_person, assessment_name, unique_id, index):
#     errors = []
#     unanswered_questions = []
#     processed_file_entry = None
#     has_empty_rows = False
#     downloaded_documents = []

#     filename = file_obj.get('filename')
#     file_data = file_obj.get('data')

#     if not filename or not file_data:
#         return {
#             'index': index,
#             'processed_file_entry': None,
#             'errors': [f"File at index {index} is missing 'filename' or 'data'."],
#             'unanswered_questions': [],
#             'has_empty_rows': False,
#             'downloaded_documents': []
#         }

#     if not allowed_file(filename):
#         return {
#             'index': index,
#             'processed_file_entry': None,
#             'errors': [f"File '{filename}' has an unsupported file extension."],
#             'unanswered_questions': [],
#             'has_empty_rows': False,
#             'downloaded_documents': []
#         }

#     try:
#         decoded_bytes = base64.b64decode(file_data)
#         wb = openpyxl.load_workbook(io.BytesIO(decoded_bytes))
#         ws = wb.active
#         data_rows = []

#         for row in ws.iter_rows(min_row=2, values_only=True):
#             if len(row) < 8:
#                 continue
#             data_rows.append({
#                 "sr no": row[0],
#                 "type": row[1],
#                 "Security Service": row[2],
#                 "question_id": row[3],
#                 "question": row[4],
#                 "domain_control_choices": row[7]
#             })

#         directory_path = os.path.join(PROCESSED_DIR, unique_id)
        
#         updated_data, empty_rows, file_unanswered_questions, downloaded_documents, count = process_excel_data(
#             data_rows, vender=vendor_contact_person, 
#             unique_id=unique_id, filename=filename, file_data=file_data, assessment_name=assessment_name
#         )
#         has_empty_rows = bool(empty_rows)
#         with unanswered_lock:
#             unanswered_questions.extend(file_unanswered_questions)
#             print(f"Added {len(file_unanswered_questions)} unanswered questions from {filename}: {file_unanswered_questions}", flush=True)
        
#         os.makedirs(directory_path, exist_ok=True)
#         save_data_rows_json(updated_data, directory_path, filename)

#         base_filename = os.path.splitext(filename)[0]
#         processed_filename = f"{base_filename}_processed.xlsx"
#         processed_file_path = os.path.join(directory_path, processed_filename)
#         if create_new_processed_excel(updated_data, processed_file_path):
#             with open(processed_file_path, 'rb') as f:
#                 processed_file_base64 = base64.b64encode(f.read()).decode('utf-8')

#             processed_file_entry = {
#                 "filename": processed_filename,
#                 "processed_file": processed_file_base64
#             }
#         else:
#             errors.append(f"Failed to create processed Excel file for {filename}")

#     except base64.binascii.Error:
#         errors.append(f"File '{filename}' contains invalid Base64 data.")
#     except Exception as e:
#         errors.append(f"Failed to process '{filename}': {str(e)}")

#     return {
#         'index': index,
#         'processed_file_entry': processed_file_entry,
#         'errors': errors,
#         'unanswered_questions': unanswered_questions,
#         'has_empty_rows': has_empty_rows,
#         'downloaded_documents': downloaded_documents,
#         'count': count
#     }

# @app.route('/cdd', methods=['POST'])
# def upload_files():
#     if not request.is_json:
#         return jsonify({"error": "Invalid Content-Type. Expected application/json"}), 400

#     try:
#         data = request.get_json()
#     except:
#         return jsonify({"error": "Failed to parse JSON"}), 400

#     try:
#         # Use vendor_contact_person for contact_person_name, fallback to decoded vendorContactPerson
#         vendor_contact_person = data.get('vendor_contact_person', '')
#         if not vendor_contact_person and 'vendorContactPerson' in data:
#             vendor_contact_person = base64.b64decode(data['vendorContactPerson']).decode('utf-8')
#         vendor_name = data['vendor']
#         vendor_email = base64.b64decode(data['vendorEmail']).decode('utf-8')
#         assessment_name = data['assessment_name']
#     except KeyError:
#         return jsonify({"error": "Missing required fields"}), 400
#     except Exception as e:
#         return jsonify({"error": f"Error decoding base64 fields: {str(e)}"}), 400

#     unique_id = data.get('uniqueId')
#     if not unique_id:
#         return jsonify({"error": "Missing 'uniqueId' in payload."}), 400

#     directory_path = os.path.join(PROCESSED_DIR, unique_id)
#     os.makedirs(directory_path, exist_ok=True)
#     save_request_json(data, directory_path)

#     files = data.get('files')
#     if not files or not isinstance(files, list):
#         return jsonify({"error": "Invalid JSON structure. 'files' must be a list"}), 400

#     processed_files = []
#     errors = []
#     all_unanswered_questions = []
#     empty_flag = False
#     all_downloaded_documents = []
#     total_sum = 0

#     try:
#         with concurrent.futures.ThreadPoolExecutor() as executor:
#             futures = []
#             for index, file_obj in enumerate(files):
#                 futures.append(
#                     executor.submit(
#                         process_single_file,
#                         file_obj,
#                         vendor_contact_person,
#                         assessment_name,
#                         unique_id,
#                         index
#                     )
#                 )

#             results = []
#             for future in concurrent.futures.as_completed(futures):
#                 results.append(future.result())

#             results.sort(key=lambda x: x['index'])

#             for result in results:
#                 total_sum += result.get('count', 0)
#                 if result['processed_file_entry']:
#                     processed_files.append(result['processed_file_entry'])
#                 errors.extend(result['errors'])
#                 with unanswered_lock:
#                     all_unanswered_questions.extend(result['unanswered_questions'])
#                 if result['has_empty_rows']:
#                     empty_flag = True
#                 all_downloaded_documents.extend(result['downloaded_documents'])

#         print(f"Total sum of attach: {total_sum}", flush=True)  
#         print(f"\nall_unanswered_questions after processing: {all_unanswered_questions}\n", flush=True)

#         # Extract unanswered question IDs
#         unanswered_question_ids = [q['question_id'] for q in all_unanswered_questions]

#         if all_unanswered_questions:
#             print("Proceeding to save unanswered questions", flush=True)
#             save_unanswered_questions(all_unanswered_questions, directory_path)
#             empty_file_path = os.path.join(directory_path, "empty.xlsx")
#             if os.path.exists(empty_file_path):
#                 print(f"Confirmed: empty.xlsx exists at {empty_file_path}", flush=True)
#             else:
#                 print(f"Error: empty.xlsx was not created at {empty_file_path}", flush=True)

#         response_data = {
#             "documentRequestedToVendor": empty_flag or bool(all_unanswered_questions),
#             "documents": bool(all_downloaded_documents),
#             "contact_person_name": vendor_contact_person,
#             "vendor": vendor_name,
#             "vendorEmail": vendor_email,
#             "assessment_name": data.get('assessment_name'),
#             "uniqueId": unique_id,
#             "files": processed_files,
#             "Image_Questions": all_downloaded_documents,
#             "unanswered_question_ids": unanswered_question_ids,
#             "pdf_error_message": "If PDFs fail to load, ensure your browser allows cross-origin requests, check network/firewall settings, or try a different browser."
#         }

#         if empty_flag or all_unanswered_questions:
#             response_data["message"] = "Email is being sent to the vendor. Please wait for their response."

#         initial_response_dir = os.path.join(os.getcwd(), "Initial_responses")
#         os.makedirs(initial_response_dir, exist_ok=True)
#         response_filename = os.path.join(initial_response_dir, f"{unique_id}_response.json")
#         with open(response_filename, 'w') as f:
#             json.dump(response_data, f, indent=4, ensure_ascii=False)
#         print(f"Saved response to {response_filename}", flush=True)

#         status_code = 200 if not errors else 207
        
#         # Send response
#         response = jsonify(response_data)
        
#         # # Clean up directory after sending response
#         # if os.path.exists(directory_path):
#         #     shutil.rmtree(directory_path)
#         #     print(f"Cleaned up directory: {directory_path}", flush=True)

#         return response, status_code

#     except Exception as e:
#         print(f"Error in /cdd endpoint: {str(e)}", flush=True)
#         return jsonify({"error": f"Server error: {str(e)}"}), 500

# @app.route('/download/<path:filename>', methods=['GET'])
# def download_file(filename):
#     file_path = os.path.join(PROCESSED_DIR, filename)
#     if not os.path.exists(file_path):
#         abort(404)
#     return send_file(file_path, as_attachment=True, mimetype='application/pdf')

# if __name__ == '__main__':
#     app.run(host='0.0.0.0', port=5004)
