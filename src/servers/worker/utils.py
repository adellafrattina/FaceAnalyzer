import time

import redis
import pika # For Rabbit MQ

RDB_IMAGE_FILTER = "image"
RDB_RESULT_FILTER = "result"
RDB_RESULT_TTL = 100 # As seconds

# All possible network exceptions
NETWORK_ERRORS = (
	pika.exceptions.AMQPConnectionError,
	pika.exceptions.StreamLostError,
	pika.exceptions.AMQPChannelError,
	ConnectionResetError,
	BrokenPipeError
)

# Connect to Redis database
def connect_to_redis(rdb_host):
	while True:
		try:
			print(f"Connecting to Redis DB ({rdb_host})... ")
			rdb = redis.Redis(
				host=rdb_host,
				port=6379,
				decode_responses=False,
				socket_connect_timeout=5,
				socket_timeout=5
			)
			rdb.ping() # Test connection
			print("Done!")
			return rdb
		except Exception as e:
			print(f"Failed to connect to Redis DB: {e}\n")

# Connect to Rabbit MQ
def connect_to_rabbitmq(rmq_host, rmq_queue_name):
	delay = 5.0

	while True:
		try:
			print(f"Connecting to Rabbit MQ ({rmq_host})... ")
			rmq = pika.BlockingConnection(
				pika.ConnectionParameters(
					host=rmq_host,
					heartbeat=5,
					socket_timeout=5,
					stack_timeout=5,
					retry_delay=2,
					credentials=pika.PlainCredentials("user", "password"))
			)
			print("Done!")

			rmq_channel = rmq.channel()
			rmq_channel.queue_declare(queue=rmq_queue_name, durable=True)
			rmq_channel.basic_qos(prefetch_count=1)
			return rmq, rmq_channel
		except Exception as e:
			print(f"Failed to connect to Rabbit MQ: {type(e).__name__} - {e.args}\n")
			time.sleep(delay)

import numpy as np
from PIL import Image
import io
import os
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"
print("Initializing tensorflow...")
import tensorflow as tf
tf.get_logger().setLevel("ERROR")
from deepface import DeepFace
print("Done!")

# Analyze image with deepface
def analyze_image(image_bytes):
	image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
	image_np = np.array(image)
	return DeepFace.analyze(img_path=image_np, actions=["age", "gender", "emotion", "race"], enforce_detection=False)

# Convert numpy types to native Python types recursively (or else, the deep face result cannot be converted to json format)
def convert_to_serializable(obj):
	if isinstance(obj, dict):
		return {k: convert_to_serializable(v) for k, v in obj.items()}
	elif isinstance(obj, list):
		return [convert_to_serializable(v) for v in obj]
	elif isinstance(obj, np.generic):
		return obj.item()  # Convert float32/int64 into float/int
	else:
		return obj
