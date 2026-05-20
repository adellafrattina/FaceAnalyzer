# Entry
The `entry/` folder contains the code used by the entrypoint (which acts as an API gateway, a reverse proxy, a RabbitMQ broker and a Redis database) and it will be run on a Raspberry Pi 4 module.

## Overview
### entry/
- `docker-compose.yml` is used to start containers for:
	- **Redis DB**:
		- to save raw images to be analyzed
		- to save the analysis result in JSON format
	- **Rabbit MQ**:
		- to create a message queue that stores all the request made by user that will be consumed by the deepface worker servers
- `nginx/` contains the configuration files for **Nginx**
	- `nginx.conf` is the main configuration file for **Nginx** used to:
		- define cache properties
		- define rate limiting
	- `face-analyzer.conf` is the specific project configuration file used to:
		- load balance between authentication and main servers
		- authenticate clients with JWT
		- secure HTTP traffic using SSL
	- `proxy-common.conf` is used with `face-analyzer.conf` and holds common proxy properties
