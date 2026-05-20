FROM python:3.11-slim

WORKDIR /app

# Install all the linux dependencies
RUN apt-get update && apt-get install -y \
	build-essential \
	cmake \
	libgl1 \
	libglib2.0-0 \
	libsm6 \
	libxext6 \
	libxrender1 \
	libxcb1 \
	&& rm -rf /var/lib/apt/lists/*

# Install all the deepface dependencies
COPY requirements.txt .
RUN pip install --upgrade pip setuptools wheel
RUN pip install -r requirements.txt

# Run this python script to download the required deepface models
RUN python -c "from deepface import DeepFace; import numpy as np; dummy=np.zeros((224,224,3), dtype=np.uint8); DeepFace.analyze(dummy, actions=['age','gender','emotion', 'race'], enforce_detection=False)"
