import json
import boto3
import hashlib
import base64
import time
import os
from datetime import datetime, timedelta

# Get table name from environment variable
TABLE_NAME = os.environ.get('TABLE_NAME', 'url-shortener')
dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table(TABLE_NAME)

def generate_short_code(url, length=6):
    """Generate a short code from the URL"""
    hash_object = hashlib.md5(url.encode() + str(time.time()).encode())
    encoded = base64.urlsafe_b64encode(hash_object.digest()).decode()
    return encoded[:length]

def lambda_handler(event, context):
    # Log the incoming event for debugging
    print(f"Received event: {json.dumps(event)}")
    
    # CORS headers
    headers = {
        'Content-Type': 'application/json',
        'Access-Control-Allow-Origin': '*',
        'Access-Control-Allow-Headers': 'Content-Type,X-Amz-Date,Authorization,X-Api-Key,X-Amz-Security-Token',
        'Access-Control-Allow-Methods': 'POST,OPTIONS'
    }
    
    try:
        # Handle OPTIONS request for CORS
        if event.get('httpMethod') == 'OPTIONS':
            return {
                'statusCode': 200,
                'headers': headers,
                'body': ''
            }
        
        body = json.loads(event['body'])
        original_url = body.get('url')
        
        print(f"Processing URL: {original_url}")
       
        if not original_url:
            return {
                'statusCode': 400,
                'headers': headers,
                'body': json.dumps({'message': 'URL is required'})
            }
       
        # Generate short code
        short_code = generate_short_code(original_url)
        print(f"Generated short code: {short_code}")
       
        # Store in DynamoDB
        item = {
            'short_code': short_code,
            'original_url': original_url,
            'created_at': datetime.utcnow().isoformat(),
            'visit_count': 0,
            'expires_at': int((datetime.utcnow() + timedelta(days=365)).timestamp())
        }
       
        table.put_item(Item=item)
        print(f"Item stored in DynamoDB: {short_code}")
       
        return {
            'statusCode': 200,
            'headers': headers,
            'body': json.dumps({
                'short_code': short_code,
                'original_url': original_url,
                'message': 'URL shortened successfully'
            })
        }
       
    except Exception as e:
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()
        
        return {
            'statusCode': 500,
            'headers': headers,
            'body': json.dumps({'message': f'Internal server error: {str(e)}'})
        }