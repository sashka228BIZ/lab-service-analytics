import json
import time
import pika
from .app import URL, QUEUE

def received(channel, method, properties, body):
    data = json.loads(body)
    print(f"Получено {data['event_type']}, заявка №{data['request_id']}",flush=True)
    channel.basic_ack(method.delivery_tag)

if __name__ == "__main__":
    while True:
        try:
            with pika.BlockingConnection(pika.URLParameters(URL)) as connection:
                channel = connection.channel()
                channel.queue_declare(queue=QUEUE,durable=True)
                channel.basic_consume(queue=QUEUE,on_message_callback=received)
                channel.start_consuming()
        except pika.exceptions.AMQPConnectionError:
            time.sleep(2)
