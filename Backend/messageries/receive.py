import pika
import json

from Backend.messageries.config import RabbitSettings

settings = RabbitSettings()


# Fonction de réception des notifications
def callback(ch, method, properties, body):

    notification = json.loads(body)

    sender = notification["sender"]
    id_utilisateur = notification["id_utilisateur"]
    conversation_id = notification["conversation_id"]

    if sender == "user":
        print("[x] Nouveau message pour l'administrateur")
        print(f"Utilisateur : {id_utilisateur}")

    elif sender == "admin":
        print(f"[x] Nouvelle réponse pour l'utilisateur {id_utilisateur}")

    else:
        print("[!] Expéditeur inconnu")
        ch.basic_reject(delivery_tag=method.delivery_tag, requeue=False)
        return

    print(f"Conversation : {conversation_id}")

    # Confirmation du traitement
    ch.basic_ack(delivery_tag=method.delivery_tag)


def main():

    # Connexion a mon  serveur RabbitMQ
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

        
        channel.basic_qos(prefetch_count=1)

        channel.basic_consume(
            queue=settings.rabbitmq_queue,
            on_message_callback=callback
        )

        print("[*] En attente de notifications. CTRL+C pour quitter")

        channel.start_consuming()

    except KeyboardInterrupt:
        print("Arrêt du consommateur")

    finally:
        connection.close()


if __name__ == "__main__":
    main()