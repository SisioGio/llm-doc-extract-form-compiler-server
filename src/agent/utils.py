import json
import os
import boto3
import random

from decimal import Decimal
from datetime import datetime
from pypdf import PdfReader,PdfWriter
from io import BytesIO
from pypdf.generic import NameObject
import uuid
import base64
from dotenv import load_dotenv
load_dotenv()

s3 = boto3.client('s3')
bedrock = boto3.client("bedrock-runtime")
DOCUMENTS_BUCKET = os.getenv("DOCUMENTS_BUCKET", "")


section =  {
      "section": "Dati del Titolare",
      "order": 1,
      "fields": [
        {
          "id": "undefined",
          "nome": "Cognome e Nome",
          "type": "string",
          "value": None
        },
        {
          "id": "CF1",
          "nome": "Codice Fiscale",
          "type": "string",
          "value": None
        },
        {
          "id": "undefined_2",
          "nome": "Nato/a a",
          "type": "string",
          "value": None
        },
        {
          "id": "pr1",
          "nome": "Provincia di nascita",
          "type": "string",
          "value": None,
          "length": 2,
          "comment": "Provincia di nascita in formato ISO 3166-2"
        },
        {
          "id": "undefined_3",
          "nome": "Stato di nascita",
          "type": "string",
          "value": None
        },
        {
          "id": "nato il 1",
          "nome": "Data di nascita",
          "type": "date",
          "value": None,
          "format": "dd/mm/yyyy"
        },
        {
          "id": "residente in",
          "nome": "Comune di residenza",
          "type": "string",
          "value": None
        },
        {
          "id": "pr2",
          "nome": "Provincia di residenza",
          "type": "string",
          "value": None,
          "comment": "Provincia di nascita in formato ISO 3166-2"
        },
        {
          "id": "Stato",
          "nome": "Stato di residenza",
          "type": "string",
          "value": None,
          "comment": "Nome dello stato di residenza"
        },
        {
          "id": "undefined_4",
          "nome": "Indirizzo di residenza",
          "type": "string",
          "value": None,
          "comment": "Only street name without number"
        },
        {
          "id": "n",
          "nome": "Numero civico",
          "type": "string",
          "value": None
        },
        {
          "id": "cap1",
          "nome": "Codice Postale",
          "type": "string",
          "value": None,
          "format": "#####",
          "length": 5
        },
        {
          "id": "elettronica",
          "nome": "Indirizzo di posta elettronica",
          "type": "string",
          "value": None
        },
        {
          "id": "Telefono fisso",
          "nome": "Telefono fisso",
          "type": "string",
          "value": None
        }
      ]
    }


def create_json_schema(section):
    schema = {}
    fields = ['id','nome','type','format','length','comment','value']
    for field in section.get("fields", []):
        field_description = {}
        for f in fields:
            
            if f in field and not field[f] is   None:
                field_description[f] = str(field[f]) if isinstance(field[f], (int, float, Decimal)) else field[f]
        
        field_id = field['id']
       

        schema[field_id] = field_description
    return schema
def load_file_from_s3(file_key):
    try:
        response = s3.get_object(Bucket=DOCUMENTS_BUCKET, Key=file_key)
        file_content = response['Body'].read()
        file_type = response['ContentType']
        return file_content,file_type
    except Exception as e:
        print(f"Error loading file {file_key} from S3: {e}")
        return None
    
def create_request_messages(file_keys):
    messages = []
    
    for file_key in file_keys:
        file_extension = file_key.split('.')[-1].lower()
        if file_extension in ['jpg', 'jpeg', 'png']:
            file_content,file_type = load_file_from_s3(file_key)
            encoded_image = base64.b64encode(file_content).decode('utf-8')
            print(f"Processing image file: {file_key}")
            messages.append({
                "type": "image",
                "source":{
                    "type":"base64",
                    "media_type": 'image/png',
                    "data": encoded_image,
                }
            })
            
            
        elif file_extension in ['pdf']:
            print(f"Skipping PDF file: {file_key}")
    
        elif file_extension in ['txt']:
            print(f"Skipping TXT file: {file_key}")
        elif file_extension in ['docx', 'doc']:
            print(f"Skipping DOCX/DOC file: {file_key}")
        elif file_extension in ['csv']:
            print(f"Skipping CSV file: {file_key}")
        else:
            print(f"Unsupported file type: {file_extension} for file {file_key}")
        
    return messages


def create_prompt(section):
    
    schema = create_json_schema(section)
    prompt = f"""
    You're a document parser. Your task is to extract the following fields from the given images or text. Return the result as a JSON object with each field clearly filled, or `null` if not available.
    Fields to extract and expected output format:
    {schema}    
    Answer only with the structured JSON output. Do not explain your answer.
    If the field is not available, return `null` for that field.
    If the field is not applicable, return `null` for that field.
    If the field is not relevant to the document, return `null` for that field.
    
    
    """

    print(prompt)
    
    return prompt



def analyze_document(file_keys,section):
    model_id = "anthropic.claude-3-5-sonnet-20240620-v1:0"
    media_messages = create_request_messages(file_keys)
    prompt = create_prompt(section)
    
    media_messages.append(
        {
            "type": "text",
            "text": prompt,
        }
    )
    request = {
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": 4000,
        "temperature": 0.8,
        "messages": [{"role": "user", "content": media_messages}],
    }

    request = json.dumps(request)
    response = bedrock.invoke_model(modelId=model_id, body=request)
    body = json.loads(response["body"].read().decode())
    message = body["content"][0]["text"]
    message = post_process_response(message)
    return message

def post_process_response(response):
    try:
        if isinstance(response,dict):
            return response
        # If the response is a string, parse it as JSON
        if isinstance(response, str):
            # Find index of { and } and then convert the string to a JSON object
            first_brace = response.find('{')
            last_brace = response.rfind('}')
            if first_brace != -1 and last_brace != -1:
                response = response[first_brace:last_brace + 1]
               
            else:
                print("No valid JSON found in the response.")
                return {"error": "Invalid response format"}
        result = json.loads(response)
        return result
    except json.JSONDecodeError as e:
        print(f"Error decoding JSON response: {e}")
        return {"error": "Invalid JSON response"}   


# file_keys =[
#     'attachments/Giovannini ID Front.pdf'
# ]
# print(analyze_document(file_keys,section))