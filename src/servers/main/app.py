import json
import sys
import time
import socket
import uuid

from flask import Flask, request, render_template, jsonify
import redis
import pika # For Rabbit MQ

# Import redis and rabbitmq utilities
from utils import connect_to_redis, connect_to_rabbitmq, RDB_IMAGE_FILTER, RDB_RESULT_FILTER, RDB_IMAGE_TTL, RMQ_IMAGE_TTL

# Read from command line arguments the flask server port and the redis and rabbit mq hosts
flask_port = int(sys.argv[1]) if len(sys.argv) > 1 else 5000
rdb_host =   sys.argv[2]      if len(sys.argv) > 2 else "192.168.1.81"
rmq_host =   sys.argv[3]      if len(sys.argv) > 3 else "192.168.1.81"
rmq_queue_name = "images_to_process"

# Create the HTTP flask server
app = Flask(__name__, static_folder=None)

# Main HTML site
@app.route("/main")
def index():
	return render_template("index.html")

# Check the server health
@app.route("/health")
def health():
	return { "hostname": socket.gethostname() }

# Upload an image to be analyzed
@app.route("/upload", methods=["POST"])
def upload():
	# Check if the request has the image data as bytes
	if "image_bytes" not in request.files:
		return {"status": "Missing image file"}, 400
	image_bytes = request.files["image_bytes"].read()

	# Generate UUID for the user
	image_id = str(uuid.uuid4())

	try:
		# Connect to Redis database
		rdb_img = connect_to_redis(rdb_host, False)

		# Set image on redis db
		rdb_img.set(f"{RDB_IMAGE_FILTER}:{image_id}", image_bytes, ex=RDB_IMAGE_TTL)

		# Connect to Rabbit MQ
		rmq, rmq_channel = connect_to_rabbitmq(rmq_host, rmq_queue_name)

		# Publish new message
		success = False
		while not success:
			try:
				rmq_channel.basic_publish(
					exchange="",
					routing_key=rmq_queue_name,
					body=image_id,
					properties=pika.BasicProperties(
						delivery_mode=2,
						expiration=str(RMQ_IMAGE_TTL * 1000)
					),
					mandatory=True
				)
				time.sleep(0.5)
				success = True
			except Exception as e:
				print(f"Exception: {e}")

		return { "status": "ok", "uuid": image_id }, 200
	except (redis.exceptions.ConnectionError, redis.exceptions.TimeoutError, pika.exceptions.AMQPConnectionError) as e:
		print(f"Exception: {e}")
		return { "status": "Internal connection error" }, 500
	except Exception as e:
		print(f"Exception: {e}")
		return { "status": str(e) }, 500
	finally:
		try:
			if rdb_img:
				rdb_img.close()
			if rmq:
				rmq.close()
		except Exception:
			pass

# Poll the result after the "upload" request
@app.route("/result", methods=["GET"])
def result():
	image_id = request.args.get("image_id")
	if not image_id:
		return { "status": "Missing image id" }, 400

	try:
		# Connect to Redis database
		rdb = connect_to_redis(rdb_host, True)

		# Get the requested image from redis db
		result_data = rdb.get(f"{RDB_RESULT_FILTER}:{image_id}")
		if result_data == None:
			return { "status": "Not ready" }, 200
		hostname = socket.gethostname()
		response = {
			"status": "Ready",
			"hostname": hostname,
			"address": socket.gethostbyname(hostname),
			"result": json.loads(result_data)
		}
		return jsonify(response), 200
	except (redis.exceptions.ConnectionError, redis.exceptions.TimeoutError) as e:
		print(f"Exception: {e}")
		return { "status": "Internal connection error" }, 500
	except Exception as e:
		return { "status": str(e) }, 500
	finally:
		try:
			if rdb:
				rdb.close()
		except Exception:
			pass

if __name__ == "__main__":
	# Run the flask server
	print("Creating flask HTTP server:")
	app.run(host="0.0.0.0", port=flask_port, debug=False, threaded=True)
	print("Stopping services...")
