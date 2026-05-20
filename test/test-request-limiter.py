import os
import time
from concurrent.futures import ThreadPoolExecutor

import requests

base_url = "http://192.168.1.81"

def health(index):
	global counter
	response = requests.get(f"{base_url}/health")
	print(f"Response number {index} ({response.status_code})")

if __name__ == "__main__":
	NUM_REQUESTS = 100
	print(f"Sending {NUM_REQUESTS} '/health' requests")
	with ThreadPoolExecutor(max_workers=NUM_REQUESTS) as executor:
		start = time.perf_counter()
		for i in range(NUM_REQUESTS):
			executor.submit(health, i)
		end = time.perf_counter()
	print(f"Time taken: {end - start:.2f}s")
