FROM deepface-models:latest

WORKDIR /app

ENV TF_CPP_MIN_LOG_LEVEL=3
ENV TF_ENABLE_ONEDNN_OPTS=0

RUN pip install redis pika

CMD ["python", "worker.py"]
