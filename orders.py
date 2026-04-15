import json
import boto3
import os
import uuid
from datetime import datetime

# AWS clients
dynamodb = boto3.resource('dynamodb')
eventbridge = boto3.client('events')

# Env vars
TABLE_NAME = os.environ['DYNAMODB_TABLE']
EVENT_BUS_NAME = os.environ.get('EVENT_BUS_NAME', 'default')

table = dynamodb.Table(TABLE_NAME)


def lambda_handler(event, context):
    http_method = event['httpMethod']
    path = event['path']

    # GET /orders/{id}
    if http_method == 'GET' and path.endswith('/orders/{id}'):
        order_id = path.split('/')[-1]
        return get_order(order_id)

    # POST /orders
    if http_method == 'POST' and path.endswith('/orders'):
        return create_order(event)

    return {
        'statusCode': 404,
        'body': json.dumps({'message': 'Not Found'})
    }


def create_order(event):
    body = json.loads(event['body'])

    order_id = str(uuid.uuid4())
    now = datetime.utcnow().isoformat()

    item = {
        'id': order_id,
        'status': 'CREATED',
        'created_at': now,
        'details': body
    }

    # Save in DynamoDB
    table.put_item(Item=item)

    # Send event to EventBridge
    eventbridge.put_events(
        Entries=[
            {
                'Source': 'orders.service',
                'DetailType': 'OrderCreated',
                'Detail': json.dumps(item),
                'EventBusName': EVENT_BUS_NAME
            }
        ]
    )

    return {
        'statusCode': 201,
        'body': json.dumps({
            'order_id': order_id,
            'status': 'CREATED'
        })
    }


def get_order(order_id):
    response = table.get_item(Key={'id': order_id})

    if 'Item' not in response:
        return {
            'statusCode': 404,
            'body': json.dumps({'message': 'Order not found'})
        }

    return {
        'statusCode': 200,
        'body': json.dumps(response['Item'])
    }