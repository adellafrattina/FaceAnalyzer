import bcrypt
from pymongo import MongoClient
from pymongo.errors import ServerSelectionTimeoutError, AutoReconnect

def get_client():
	return MongoClient(
		"mongodb://admin:admin@192.168.1.81:27017/",
		retryWrites=True,
		retryReads=True,
		serverSelectionTimeoutMS=3000
	)

def get_collection():
	client = get_client()
	db = client["faceanalyzerdb"]
	return db["users"]

def check_login(username, password):
	for attempt in range(5):
		try:
			users = get_collection()
			user = users.find_one({ "username": username })
			if not user:
				return False

			return bcrypt.checkpw(
				password.encode("utf-8"),
				user["password"]
			)

		except (ServerSelectionTimeoutError, AutoReconnect) as e:
			print(f"MongoDB connection lost: {e}")
			print("Executing automatic recovery...")
			time.sleep(2)
	return False
