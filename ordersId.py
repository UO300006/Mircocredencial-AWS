import json
import boto3
import os
import time

dynamodb = boto3.resource('dynamodb')
sns = boto3.client('sns')

TABLE_NAME = os.environ['DYNAMODB_TABLE']
SNS_TOPIC_ARN = os.environ['SNS_TOPIC_ARN']

table = dynamodb.Table(TABLE_NAME)

def lambda_handler(event, context):
    for record in event['Records']:
        body = json.loads(record['body'])
        order = json.loads(body['detail'])

        order_id = order['id']

        # Actualizar estado
        table.update_item(
            Key={'id': order_id},
            UpdateExpression="SET #s = :s",
            ExpressionAttributeNames={'#s': 'status'},
            ExpressionAttributeValues={':s': 'COMPLETED'}
        )

        # Enviar notificación
        sns.publish(
    TopicArn=SNS_TOPIC_ARN,
    Message=f'Pedido {order_id} completado',
    Subject='Pedido completado',
    MessageGroupId=order_id,
    MessageDeduplicationId=str(time.time())  # o uuid
)

        return {
    'statusCode': 200,
    'body': json.dumps('Order processed successfully')
}