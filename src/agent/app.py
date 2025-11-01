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
from dotenv import load_dotenv
from utils import analyze_document
load_dotenv()

# Initialize DynamoDB client
dynamodb = boto3.resource('dynamodb')
s3 = boto3.client('s3')

TEMPLATES_TABLE = os.getenv("TEMPLATES_TABLE", "")
DOCUMENTS_TABLE = os.getenv("DOCUMENTS_TABLE", "")
ATTACHMENTS_TABLE = os.getenv("ATTACHMENTS_TABLE", "")
DOCUMENTS_BUCKET = os.getenv("DOCUMENTS_BUCKET", "")
JWT_EXPIRATION = int(os.environ.get('JWT_EXPIRATION', int(3600)))
SECRET_KEY = os.environ.get("SECRET_KEY",'')


templates = dynamodb.Table(TEMPLATES_TABLE)
documents = dynamodb.Table(DOCUMENTS_TABLE)
attachments = dynamodb.Table(ATTACHMENTS_TABLE)


client = boto3.client("bedrock-runtime")


def lambda_handler(event, context):
    method = event.get("httpMethod")
    path = event.get("path")

    
    if method == 'GET' and path == '/architetto/api/templates':
        return get_templates(event)
    if method == 'POST' and path == '/architetto/api/document':
        return create_document(event)
    if method == 'GET' and path == '/architetto/api/documents':
        return get_documents(event)
    if method == 'GET' and path == '/architetto/api/upload_url':
        return get_upload_url(event)
    if method == 'POST' and path == '/architetto/api/extract':
        return extract_data_from_documents(event)
    else:
        return generate_response(400, {
            "message": "Invalid route or method",
            "method": method,
            "path": path
        })

def get_templates(event):
    try:
        queryStringParameters = event.get("queryStringParameters", {})
        template_id = queryStringParameters.get("template_id",None) if queryStringParameters else None
        if template_id:
            # Fetch a specific template by ID
            response = templates.get_item(Key={'template_id': template_id})
            item = response.get('Item')
            if not item:
                return generate_response(404, {"message": "Template not found"})
            # Convert Decimal to int/float for JSON serialization
            item = convert_decimal(item)
            return generate_response(200, item)
        
        else:
            response = templates.scan()
            items = response.get('Items', [])
            # Convert Decimal to int/float for JSON serialization
            items = convert_decimal(items)
            return generate_response(200, items)
    except Exception as e:
        return generate_response(500, {"message": "Failed to fetch templates", "error": str(e)})

def get_documents(event):
    try:
        queryStringParameters = event.get("queryStringParameters", {})
        document_id = queryStringParameters.get("document_id", None) if queryStringParameters else None
        template_id = queryStringParameters.get("template_id", None) if queryStringParameters else None
        if document_id and template_id:
            # Fetch a specific document by ID
            response = documents.get_item(Key={'document_id': document_id, 'template_id': template_id})
            item = response.get('Item')
            if not item:
                return generate_response(404, {"message": "Document not found"})
            # Convert Decimal to int/float for JSON serialization
            item = convert_decimal(item)
            return generate_response(200, item)
        else:
            response = documents.scan()
            items = response.get('Items', [])
            # Convert Decimal to int/float for JSON serialization
            items = convert_decimal(items)
            return generate_response(200, items)
    except Exception as e:
        return generate_response(500, {"message": "Failed to fetch documents", "error": str(e)})
def reconstruct_nested(flat_payload):
    nested = {}
    for key, value in flat_payload.items():
        section, field = key.split('.', 1)
        if section not in nested:
            nested[section] = {}
        nested[section][field] = {
            "value": value
        }
    return nested


def flatten_payload(payload):
    flat_payload = {}
    for section, fields in payload.items():
        for field_id, field_data in fields.items():
            value = field_data.get('value', None)

            # Only overwrite if value is not None, or the key doesn't exist yet
            if field_id not in flat_payload or (value is not None and flat_payload[field_id] in [None, ""]):
                flat_payload[field_id] = value

    return flat_payload

def create_document(event):
    try:
        body = json.loads(event['body'])
        template_id = body.get('template_id')
        payload = body.get('payload', {})
        payload = reconstruct_nested(payload) if isinstance(payload, dict) else payload
        

        if not template_id or not payload:
            return generate_response(400, {"message": "Missing required fields: template_id and payload"})

        queryStringParameters = event.get("queryStringParameters", {})
        document_id = queryStringParameters.get("document_id", None) if queryStringParameters else None
        
        if document_id:
            # Delete the existing document if it exists
            documents.delete_item(Key={'document_id': document_id, 'template_id': template_id})
            # Delete from S3 if necessary
            s3.delete_object(Bucket=DOCUMENTS_BUCKET, Key=document_id)
            
            
        # Fetch the template
        response = templates.get_item(Key={'template_id': template_id})
        template = response.get('Item')
        if not template:
            return generate_response(404, {"message": "Template not found"})

        template_schema = template.get('schema', [])
        
        for section in template_schema:
            section_name = section.get('section')
            payload_section = payload.get(section_name, {})

            for field in section.get('fields', []):
                field_id = field.get('id')
                if field_id and field_id in payload_section:
                    field['value'] = payload_section[field_id].get('value')
            if 'attachments' in payload_section:
                attachments = payload_section['attachments']['value']
                if isinstance(attachments, list) and len(attachments) > 0:
                    attachments_urls = []
                    for attachment in attachments:
                        if isinstance(attachment, str):
                            # Assuming attachment is a key to an S3 object
                            presigned_url = generate_presigned_url(DOCUMENTS_BUCKET, attachment)
                            if presigned_url:
                                attachments_urls.append({'url': presigned_url, 'key': attachment})
                    section['attachments'] = attachments_urls
                else:
                    section['attachments'] = []
        
        new_file_key = update_model_with_payload(template['file_key'], payload)
        # Create a new document entry
      
        # Get presigned URL for the new document
        presigned_url = generate_presigned_url(DOCUMENTS_BUCKET, new_file_key)
        document = {
            'document_id': new_file_key,
            'name': template.get('name', 'Document'),
            'description': template.get('description', ''),
            'template_id': template_id,
            'schema': template_schema,
            'file_key': new_file_key,
            'status': 'created',
            'url': presigned_url,
            'template_key': template['file_key'],
            'created_at': datetime.utcnow().isoformat()
        }

        documents.put_item(Item=document)

        return generate_response(201, {"document_id": new_file_key,'url': presigned_url, 'file_key': new_file_key})
    except Exception as e:
        return generate_response(500, {"message": "Failed to create document", "error": str(e)})
    

# Generate presigned URL for document upload
def get_upload_url(event):
    try:
        queryStringParameters = event.get("queryStringParameters", {})
        file_name = queryStringParameters.get("file_name", None) if queryStringParameters else None
        if not file_name:
            return generate_response(400, {"message": "Missing required field: file_name"})
        attachment_id = str(uuid.uuid4())
        attachment_key = f"attachments/{attachment_id}.{file_name.split('.')[-1]}" 
        presigned_url = generate_presigned_url(DOCUMENTS_BUCKET, attachment_key,action='put_object', expiration=3600)
        
        
        if not presigned_url:
            return generate_response(500, {"message": "Failed to generate presigned URL"})

        return generate_response(200, {"upload_url": presigned_url, 'attachment_key': attachment_key})
    except Exception as e:
        return generate_response(500, {"message": "Failed to get upload URL", "error": str(e)})





def extract_data_from_documents(event):
    try:
        body = json.loads(event['body'])
        document_id = body.get('document_id')
        template_id = body.get('template_id')
        section = body.get('section', None)
        if not section:
            return generate_response(400, {"message": "Missing required field: section"})
        if not template_id and not document_id:
            return generate_response(400, {"message": "Missing required fields: template_id or document_id"})
        
        
        # response = documents.get_item(Key={'document_id': document_id,'template_id': template_id})
        # item = response.get('Item')
        # if not item:
        #     return generate_response(404, {"message": "Document not found"})
        if template_id:
            response = templates.get_item(Key={'template_id': template_id})
            item = response.get('Item')
            if not item:
                return generate_response(404, {"message": "Template not found"})
        
            
        current_schema = item.get('schema', None)
        if not current_schema:
            return generate_response(400, {"message": "Missing required field: schema"})
        # Get section from current_schema if section matches one of the element section
        
        
        section =next((section for section in current_schema if section.get('section') == body.get('section', None)),None) 
        if not section:
            return generate_response(400, {"message": f"Section {body.get('section', None)} not found in template schema"})
        
        
        files = body.get('files', [])
        if not files or len(files) == 0:
            return generate_response(400, {"message": "Missing required field: files"})
        
        response = analyze_document(files,section)
        if not response:
            return generate_response(500, {"message": "Failed to analyze document"})

        # Save attacchments to DynamoDB
        response['attachments'] = files
        return generate_response(200, {"extracted_data": response})
    except Exception as e:
        return generate_response(500, {"message": "Failed to extract data from documents", "error": str(e)})






def update_model_with_payload(template_key, payload):
    flattened_payload = flatten_payload(payload)
    template_file_content = get_file_from_bucket('moduli-edilizia',template_key)
    reader = PdfReader(BytesIO(template_file_content))
    writer = PdfWriter()
    writer.clone_reader_document_root(reader)



    for index,page in enumerate(writer.pages):
        writer.update_page_form_field_values(
        writer.pages[index],    
        flattened_payload
    )
    # Write the updated PDF to s3 bucket
    # Create a BytesIO stream to hold the PDF content
    output_stream = BytesIO()
    writer.write(output_stream)
    output_stream.seek(0)  # Reset the stream position to the beginning
    # Upload the PDF to S3
    template_name = template_key.split(".")[0]
    object_key = f"{template_name}-{generate_4_digit_code()}.pdf"
    upload_document_to_s3(document_id=object_key, file_content=output_stream.getvalue())
    return object_key

def upload_document_to_s3(document_id, file_content):
    try:
        object_key = f"{document_id}"
        s3.put_object(Bucket=DOCUMENTS_BUCKET, Key=object_key, Body=file_content)
        print(f"Document {document_id} uploaded successfully to {DOCUMENTS_BUCKET}/{object_key}")
        return object_key
    except Exception as e:
        print(f"Error uploading document: {e}")
        return None
   

def generate_4_digit_code():
    return f"{random.randint(0, 9999):04d}"

def generate_presigned_url(bucket_name, object_key,action='get_object', expiration=3600):
    try:
        response = s3.generate_presigned_url(action,
                                              Params={'Bucket': bucket_name, 'Key': object_key},
                                              ExpiresIn=expiration)
        return response
    except Exception as e:
        print(f"Error generating presigned URL: {e}")
        return None
    
def get_file_from_bucket(bucket_name, object_key):
    try:
        content = s3.get_object(Bucket=bucket_name, Key=object_key)['Body'].read()
        
        print(f"File content downloaded successfully")
        return content
        
    except Exception as e:
        print(f"Error downloading file: {e}")

    
# def generate_jwt(token_payload) -> str:
#     """Generate a JWT for either 'confirm' or 'reset' mode."""
    
#     token_payload['mode'] = 'documents_upload'
    
#     token = jwt.encode(token_payload, SECRET_KEY, algorithm="HS256")
#     return token

# def get_booking_by_id(apartment_id,booking_id):
#     item = bookings.get_item(Key={'apartment_id':apartment_id,'booking_id':booking_id}).get('Item')
#     return item



# def add_booking(event):
#     try:
#         body = json.loads(event['body'])

#         required = ['apartment_id', 'booking_id',  'checkin', 'checkout', 'days', 'number_of_guests','guest_phone_number','guest_email','host_phone_number','host_email']
#         for field in required:
#             if field not in body:
#                 return generate_response(400, {"message": f"Missing required field: {field}"})
#         apartment = apartments.get_item(Key={'apartment_id': body['apartment_id']}).get('Item')
#         if not apartment:
#             return generate_response(403, {"message": "Unauthorized or not found apartment"})
        
#         booking_id = body.get("booking_id")
#         if get_booking_by_id(body['apartment_id'],booking_id):
#             return generate_response(400,{"message":"Booking already exists"})
#         guest_email = body.get("guest_email",'alessiogiovannini23@gmail.com')
#         guest_phone_number = body.get("guest_phone_number",'alessiogiovannini23@gmail.com')
#         host_email = apartment.get("host_email",'alessiogiovannini23@gmail.com')
#         host_phone_number = apartment.get("host_phone_number",'alessiogiovannini23@gmail.com')
        
#         pin = generate_4_digit_code()
#         date_only = datetime.strptime(body['checkin'], "%Y-%m-%d")
#         expiration = datetime.combine(date_only.date(), time(hour=13, minute=0))
#         print(expiration)
#         token_payload = {
#             'apartment_id':body['apartment_id'],
#             'booking_id':body['booking_id'],
#             'checkin': body['checkin'],
#             'exp':int(expiration.timestamp()),
#             'checkout': body['checkout'],
#             'number_of_guests': int(body['number_of_guests']),
#             'guest_email':guest_email,
#             'guest_phone_number':guest_phone_number,
#             'host_email':host_email,
#             'host_phone_number':host_phone_number
#         }
#         booking_token = generate_jwt(token_payload)
#         checkin_link = f'https://airbnb.finbotix.de/checkin?token={booking_token}'
        
#         checkin_str = body['checkin']
#         checkin_date = datetime.strptime(checkin_str, "%Y-%m-%d")

#         year = checkin_date.year
#         month = checkin_date.month
#         week = checkin_date.isocalendar()[1]
#         booking = {
#             'booking_id': body['booking_id'],
#             'apartment_id': body['apartment_id'],
#             'token':booking_token,
#             'documents_deadline':str(expiration),
#             'pin': str(pin),
#             'link':checkin_link,
#             'checkin': body['checkin'],
#             'checkout': body['checkout'],
#             'days': int(body['days']),
#             'number_of_guests': int(body['number_of_guests']),
#             'notes': body.get('notes', ''),
#             'guest_phone_number': guest_phone_number,
#             'guest_email':guest_email,
#             'host_phone_number':host_phone_number,
#             'host_email':host_email,
#             'doc_uploaded': body.get('doc_uploaded', False),
#             'created_at': datetime.utcnow().isoformat(),
#             'year': year,
#             'month': month,
#             'week': week
#         }

#         bookings.put_item(Item=booking)
#         return generate_response(201, booking)

#     except Exception as e:
#         return generate_response(500, {"message": "Failed to add booking", "error": str(e)})


def convert_decimal(obj):
    if isinstance(obj, list):
        return [convert_decimal(i) for i in obj]
    elif isinstance(obj, dict):
        return {k: convert_decimal(v) for k, v in obj.items()}
    elif isinstance(obj, Decimal):
        return int(obj) if obj % 1 == 0 else float(obj)
    else:
        return obj



def generate_response(status_code, body):
    return {
        "statusCode": status_code,
        "headers": {
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "GET,POST,OPTIONS,PUT",
            "Access-Control-Allow-Headers": "Content-Type,X-Amz-Date,Authorization,X-Api-Key,X-Amz-Security-Token",
        },
        "body": json.dumps(body),
    }
