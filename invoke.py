import boto3
import json

lambda_client = boto3.client('lambda')

request = {
    "url": "https://raw.githubusercontent.com/AlbertPKW/Vehicle-Damage-Identification/refs/heads/main/1482.jpg"
}

response = lambda_client.invoke(
    FunctionName='vehicle-prediction-docker',
    InvocationType='RequestResponse',
    Payload=json.dumps(request)
)

result = json.loads(response['Payload'].read())
print(json.dumps(result, indent=2))