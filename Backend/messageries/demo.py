import os

import uvicorn


if __name__ == "__main__":
    os.environ["MESSAGERIE_DEMO"] = "true"
    os.environ["DATABASE_URL"] = "sqlite://"
    os.environ["RABBITMQ_QUEUE"] = "notifications_demo"
    uvicorn.run("Backend.messageries.main:app", host="127.0.0.1", port=8002)
