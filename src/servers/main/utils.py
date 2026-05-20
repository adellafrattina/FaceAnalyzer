import redis
import pika # For Rabbit MQ

RDB_IMAGE_FILTER = "image"
RDB_RESULT_FILTER = "result"
RDB_IMAGE_TTL = 100 # As seconds
RMQ_IMAGE_TTL = 100 # As seconds

# Connect to Redis database
def connect_to_redis(rdb_host, decode_responses):
	rdb = redis.Redis(
		host=rdb_host,
		port=6379,
		decode_responses=decode_responses,
		socket_connect_timeout=5,
		socket_timeout=5
	)
	rdb.ping() # Test connection
	return rdb

# Connect to Rabbit MQ
def connect_to_rabbitmq(rmq_host, rmq_queue_name):
	rmq = pika.BlockingConnection(
		pika.ConnectionParameters(host=rmq_host, credentials=pika.PlainCredentials("user", "password"))
	)
	rmq_channel = rmq.channel()
	rmq_channel.queue_declare(queue=rmq_queue_name, durable=True)
	rmq_channel.basic_qos(prefetch_count=1)
	return rmq, rmq_channel
