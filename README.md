# FaceAnalyzer
This project aims to build a system that processes images and analyzes them using
DeepFace, a deep learning facial recognition framework.

## Overview
The general structure of the project is the following:
```text
FaceAnalyzer/
├──images/
├── src/
│   ├── entry/
│   │   └── nginx/
│   └── servers/
│       ├── auth/
│       ├── main/
│       ├── worker/
│       └── worker-deepface-models/
└── test/
```
### FaceAnalyzer/
- [`src/`](./src/README.md)
- [`test/`](./test/README.md)

## Resources
- [Docker](https://www.docker.com/) to deploy the different servers, databases and brokers
- [Nginx](https://nginx.org/) to act as API gateway and reverse proxy to load balance between different backend servers
- [Flask](https://flask.palletsprojects.com/en/stable/) to create an HTTP server in python
- [RabbitMQ](https://pika.readthedocs.io/en/stable/) to create a message queue to store client requests
- [RedisDB](https://redis.io/docs/latest/develop/clients/redis-py/) to temporarily store the images to analyze and the analysis result
- [MongoDB](https://www.mongodb.com/) to store the registered users
