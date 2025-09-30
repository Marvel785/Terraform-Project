import json
import boto3
import os

# Get table name from environment variable
TABLE_NAME = os.environ.get('TABLE_NAME', 'url-shortener')
dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table(TABLE_NAME)

def lambda_handler(event, context):
    # Log the incoming event for debugging
    print(f"Received event: {json.dumps(event)}")
    
    # CORS headers
    headers = {
        'Content-Type': 'application/json',
        'Access-Control-Allow-Origin': '*',
        'Access-Control-Allow-Headers': 'Content-Type,X-Amz-Date,Authorization,X-Api-Key,X-Amz-Security-Token',
        'Access-Control-Allow-Methods': 'GET,OPTIONS'
    }
    
    try:
        # Handle OPTIONS request for CORS
        if event.get('httpMethod') == 'OPTIONS':
            return {
                'statusCode': 200,
                'headers': headers,
                'body': ''
            }
        
        short_code = event['pathParameters']['short_code']
        print(f"Looking up short code: {short_code}")
       
        # Get item from DynamoDB
        response = table.get_item(Key={'short_code': short_code})
       
        if 'Item' not in response:
            print(f"Short code not found: {short_code}")
            return {
                'statusCode': 404,
                'headers': headers,
                'body': json.dumps({'message': 'Short URL not found'})
            }
       
        item = response['Item']
        original_url = item['original_url']
        print(f"Redirecting to: {original_url}")
       
        # Increment visit count
        table.update_item(
            Key={'short_code': short_code},
            UpdateExpression='SET visit_count = if_not_exists(visit_count, :start) + :inc',
            ExpressionAttributeValues={
                ':start': 0,
                ':inc': 1
            }
        )
       
        # Redirect to original URL
        return {
            'statusCode': 302,
            'headers': {
                'Location': original_url,
                'Access-Control-Allow-Origin': '*'
            },
            'body': ''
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