import sys
import json
import threading
import queue

# Import deepface functionalities
from utils import analyze_image, convert_to_serializable

import redis
import pika # for Rabbit MQ

# Import redis and rabbitmq
from utils import connect_to_redis, connect_to_rabbitmq, RDB_IMAGE_FILTER, RDB_RESULT_FILTER, RDB_RESULT_TTL, NETWORK_ERRORS

# Read from command line arguments the redis and rabbit mq host
rdb_host = sys.argv[1] if len(sys.argv) > 1 else "192.168.1.81"
rmq_host = sys.argv[2] if len(sys.argv) > 2 else "192.168.1.81"

# The work queue used to schedule work on threads
work_queue = queue.Queue()

# Main worker function that analyzes an image with DeepFace (runs on a separate thread)
def worker():
	rdb = None
	image_id = None
	while True:
		(
			channel,
			connection,
			delivery_tag,
			body
		) = work_queue.get()

		try:

			if rdb is None:
				# Connect to Redis database
				rdb = connect_to_redis(rdb_host)

			image_id = body.decode()
			print(f"Processing request from user id: {image_id}")

			# Get image from Redis
			image_bytes = rdb.get(f"{RDB_IMAGE_FILTER}:{image_id}")
			if image_bytes is None:
				raise Exception("Image is not present on database. This error could be caused by the TTL of the image being too low (check inside producer code)")

			# Deepface analyze
			result = convert_to_serializable(analyze_image(image_bytes))

			# Set the result on redis db
			rdb.set(f"{RDB_RESULT_FILTER}:{image_id}", json.dumps(result), ex=RDB_RESULT_TTL)
			connection.add_callback_threadsafe(
				lambda: channel.basic_ack(
					delivery_tag=delivery_tag
				)
			)

			print("Done!")
		except (redis.exceptions.ConnectionError, redis.exceptions.TimeoutError) as e:
			print(f"Redis connection lost: {e}")
			print("Executing automatic recovery...")
			try:
				rdb.close()
			except:
				pass
			rdb = None
			try:
				# Return the message to the queue
				connection.add_callback_threadsafe(
					lambda: channel.basic_nack(
						delivery_tag=delivery_tag,
						requeue=True
					)
				)
			except:
				pass
		except Exception as e:
			print("Worker error: ", e)
			try:
				# Return the message to the queue
				connection.add_callback_threadsafe(
					lambda: channel.basic_nack(
						delivery_tag=delivery_tag,
						requeue=True
					)
				)
			except:
				pass
		finally:
			work_queue.task_done()

# Execute the main loop
def execute():
	while True:
		rmq = None
		rmq_channel = None

		try:
			# Connect to Rabbit MQ
			rmq_queue_name = "images_to_process"
			rmq, rmq_channel = connect_to_rabbitmq(rmq_host, rmq_queue_name)

			# Create a callback that will start a new thread to process an image every time a message gets read
			def deepface_callback(channel, method, properties, body):
				work_queue.put(
					(channel, channel.connection, method.delivery_tag, body)
				)

			# Start consuming messages on specified queue
			rmq_channel.basic_consume(
				queue=rmq_queue_name,
				on_message_callback=deepface_callback,
				auto_ack=False
			)

			rmq_channel.start_consuming()
		except NETWORK_ERRORS as e:
			print(f"Rabbit MQ connection lost: {e}")
			print("Executing automatic recovery...")
		except KeyboardInterrupt:
			print("Stopping services...")
			rmq_channel.stop_consuming()
			break
		finally:
			for resource, name in [(rmq_channel, "Rabbit MQ channel"), (rmq, "Rabbit MQ connection")]:
				if resource:
					try:
						resource.close()
						print(f"{name} closed")
					except Exception:
						pass

if __name__ == "__main__":
	# Start the working thread
	threading.Thread(
		target=worker,
		daemon=True
	).start()

	execute()
