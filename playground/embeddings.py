import boto3

import json

# Initialize the Bedrock runtime client
client = boto3.client("bedrock-runtime", region_name="eu-central-1")  # Region must support Titan

# Input text
text_input = "Machine"

# Prepare the payload
payload = {
    "inputText": text_input
}

# Invoke the model

response = client.invoke_model(
    modelId="amazon.titan-embed-text-v2:0",
    contentType="application/json",
    accept="application/json",
    body=json.dumps(payload)
)

# Parse response
result = json.loads(response['body'].read())
embedding = result['embedding']

print("Vector size:", len(embedding))
print("First 10 values:", embedding)