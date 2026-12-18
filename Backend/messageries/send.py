import pika
import json
from uuid import uuid4

from Backend.messageries.config import RabbitSettings
from Backend.messageries.models import Message

settings = RabbitSettings()


def envoyer_notification(message: Message):

    # Connexion avec mon serveur RabbitMQ
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(
            host=settings.rabbitmq_host,
            port=settings.rabbitmq_port
        )
    )

    try:
        channel = connection.channel()

        
        channel.queue_declare(
            queue=settings.rabbitmq_queue,
            durable=True
        )

        
        notification = {
            "event_id": str(uuid4()),
            "type": "message.created",
            "id_message": message.id_message,
            "id_utilisateur": message.id_utilisateur,
            "conversation_id": message.conversation_id,
            "sender": message.sender.value
        }


        channel.basic_publish(
            exchange="",
            routing_key=settings.rabbitmq_queue,
            body=json.dumps(notification),
            properties=pika.BasicProperties(
                delivery_mode=2,
                content_type="application/json"
            )
        )

        print("[x] Notification envoyée")

    finally:
        connection.close()