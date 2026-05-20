# Servers
The `servers/` folder contains the code/deployment scripts used for backend servers. These servers can be classified as **auth**, **main** or **worker**.

## Overview
### servers/
- `docker-compose.yml`
	- is used to start containers for all the 3 server classes:
	- uses **Traefik** as an API gateway/reverse proxy to load balance multiple servers (inside docker containers) on a single machine. It was chosen for its ease of use with docker compose.
- `auth/` contains the code for the authorization servers
	- `templates/` contains the `index.html` used as GUI for the user during the authentication step.
	- `app.py` is the python script that executes an HTTP server to authenticate a client
	- `Dockerfile` is used to create a docker image of an auth server
- `main/` contains the code for the main servers (the ones that actually serve the clients)
	- `templates/` contains the `index.html` used as GUI for the main page
	- `app.py` is the python script that:
		- executes an HTTP server to respond to these requests:
			- **/main** to load main page
			- **/health** to quickly check if the server is on
			- **/upload** to upload an image to be analyzed
			- **/result** to poll the analysis result from the server
		- connects to RabbitMQ to produce messages for the deepface workers (consumers)
		- connects to RedisDB to store the images to be analyzed
	- `utils.py` is a utility python script used inside `app.py`
	- `Dockerfile` is used to create a docker image of a main server
- `worker/` contains the code for the deepface servers
	- `worker.py` is the python script that:
		- connects to RabbitMQ to consume the messages produced by the main servers
		- connects to RedisDB to store the analysis result
	- `utils.py` is a utility python script used inside `worker.py`
	- `Dockerfile` is used to create a docker image of a worker server
- `worker-deepface-models/` is a helper folder to store all the necessary dependencies for the deepface servers (inside `worker/`)
	- `Dockerfile` is used to create a docker image that downloads all the deepface dependencies and deepface models that a worker server needs
	- `requirements.txt` is the file used to name all the deepface dependencies to install
