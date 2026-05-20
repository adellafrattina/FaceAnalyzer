import os
import time
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests
from PIL import Image

base_url = "http://192.168.1.81"
images_folder = Path(__file__).resolve().parent.parent / "images"
images = []
image_counter = 0
lock = threading.Lock()

def health():
	response = requests.get(f"{base_url}/health")
	print(response.status_code)
	print(response.text)

def result(image_id):
	response = requests.get(f"{base_url}/result?image_id={image_id}")
	return response.json()

def upload(index):
	global image_counter
	try:
		with lock:
			image_counter += 1
			image_counter = image_counter % len(images)

		files = {
			"image_bytes": images[image_counter]
		}

		response = requests.post(f"{base_url}/upload", files=files)

		data = response.json()
		image_id = data["uuid"]
		print(f"[{index}] Image ID:", image_id)

		while True:
			data = result(image_id)
			status = data["status"]
			if status == "Ready":
				print(f"[{index}] Done!")
				break
			time.sleep(0.1)
	except Exception as e:
		print(e)

if __name__ == "__main__":

	# Load images
	print("Loading images...")
	for file in os.listdir(images_folder):
		if file.endswith((".png", ".jpg", ".jpeg")):
			path = images_folder / file
			with open(path, "rb") as image_bytes:
				images.append((file, image_bytes.read(), f"image/{Path(file).suffix[1:]}"))
	print("Done!")

	NUM_REQUESTS = 10
	print(f"Sending {NUM_REQUESTS} '/upload' requests")
	start = time.perf_counter()
	with ThreadPoolExecutor(max_workers=NUM_REQUESTS) as executor:
		for i in range(NUM_REQUESTS):
			executor.submit(upload, i)
	end = time.perf_counter()
	print(f"Time taken: {end - start:.2f}s")
