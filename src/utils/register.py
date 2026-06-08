import sys
import time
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

def create_user(username: str, password: str):
	hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())

	user_doc = {
		"username": username,
		"password": hashed
	}

	for attempt in range(5):
		try:
			users = get_collection()
			users.insert_one(user_doc)
			print("User created")
			return
		except (ServerSelectionTimeoutError, AutoReconnect) as e:
			print(f"MongoDB connection lost: {e}")
			print("Executing automatic recovery...")
			time.sleep(2)

	print("Failed to connect to MongoDB")

if __name__ == "__main__":
	if (len(sys.argv) > 2):
		create_user(sys.argv[1], sys.argv[2])
	else:
		print("Example -> 'register.py user pwd'")
