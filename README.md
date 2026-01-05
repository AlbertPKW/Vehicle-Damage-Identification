# Vehicle-Damage-Identification

A machine learning capstone project for identifying and classifying vehicle damage using ONNX models. This project provides multiple deployment options including serverless AWS Lambda and Kubernetes-based deployments.

## Table of Contents

- [Overview](#overview)
- [Prerequisites](#prerequisites)
- [Initial Setup](#initial-setup)
- [Local Testing](#local-testing)
- [Deployment Options](#deployment-options)
  - [Option 1: AWS Lambda](#option-1-aws-lambda-deployment)
  - [Option 2: Kubernetes](#option-2-kubernetes-deployment)
- [Project Structure](#project-structure)

## Overview

This project implements a vehicle damage identification system using machine learning. The model is exported to ONNX format for efficient inference and can be deployed in multiple environments: locally with Docker, on AWS Lambda for serverless computing, or on Kubernetes for scalable containerized deployments.

The dataset for this project: [data source](https://www.kaggle.com/datasets/gauravduttakiit/vehicle-damage-identification)

The model is trained in colab notebook: train_model.ipynb

By running download_model.ipynb, the trained model will be downloaded from [kaggle](https://www.kaggle.com/datasets/arrancarr/ml-zoomcamp-project-onnx-files). 
and stored in root directory of the cloned repo.

## Prerequisites

- Docker installed
- Python 3.12
- `uv` package manager
- AWS Account (for Lambda deployment)
- kubectl and kind CLI tools (for Kubernetes deployment)
- Kaggle API credentials (kaggle.json)

## Initial Setup

### 1. Clone the Repository

```bash
git clone https://github.com/AlbertPKW/Vehicle-Damage-Identification.git
cd Vehicle-Damage-Identification
```

### 2. Set Up Kaggle Credentials

Place a copy of your `kaggle.json` file in the repository root directory. This file contains your Kaggle API credentials needed for data download.

### 3. Download ONNX Models

In jupyter notebook, run the model_download.ipynb notebook to fetch pre-trained ONNX model files:

### 4. Install Dependencies

```bash
uv sync
```

## Local Testing

### Build Docker Image

```bash
docker build -t vehicle-prediction-lambda .
```

### Run Container Locally

```bash
docker run -it --rm -p 8080:8080 vehicle-prediction-lambda
```

### Test the API

In a new terminal window:

```bash
python test.py
```

This will run local tests against your running Docker container.

## Deployment Options

### Option 1: AWS Lambda Deployment

This option deploys your model as a serverless function on AWS Lambda for cost-effective, scalable inference.

#### Prerequisites

- AWS CLI configured with appropriate credentials
- AWS account with ECR and Lambda permissions

#### Steps

#### 1. Create ECR Repository

Log in to your AWS console and create an ECR repository:

```bash
aws ecr create-repository \
  --repository-name "vehicle-prediction-lambda" \
  --region "ap-southeast-2"
```

#### 2. Set ECR URL

Copy the `repositoryUri` value from the response and set it as an environment variable. For example:

```bash
ECR_URL="253011090544.dkr.ecr.ap-southeast-2.amazonaws.com"
```

#### 3. Authenticate with ECR

```bash
aws ecr get-login-password \
  --region "ap-southeast-2" \
  | docker login \
  --username AWS \
  --password-stdin ${ECR_URL}
```

#### 4. Build and Push Docker Image

```bash
REMOTE_IMAGE_TAG="${ECR_URL}/vehicle-prediction-lambda:v1"

docker buildx build \
  --platform linux/amd64 \
  --provenance=false \
  -t "$REMOTE_IMAGE_TAG" \
  --push \
  .
```

#### 5. Create Lambda Function

1. Go to AWS Lambda console
2. Click "Create function"
3. Select "Container image" option
4. Name the function: `vehicle-prediction-docker`
5. Select the container image URI you pushed
6. Click "Create function"

#### 6. Configure Function Settings

1. Navigate to Configuration > General Configuration
2. Edit and increase Timeout to 30 seconds
3. Save changes

#### 7. Test the Function

1. Click "Test" button
2. Paste the following Event JSON:

```json
{
  "url": "https://raw.githubusercontent.com/AlbertPKW/Vehicle-Damage-Identification/refs/heads/main/1482.jpg"
}
```

3. Click "Test" to invoke the function

#### 8. Invoke from Local Machine

```bash
python invoke.py
```

### Option 2: Kubernetes Deployment

This option deploys your model on a Kubernetes cluster with auto-scaling capabilities.

#### Prerequisites

- `kubectl` CLI installed
- `kind` CLI installed for local Kubernetes cluster (or existing Kubernetes cluster)

#### Steps

#### 1. Verify Kubernetes Setup

```bash
kubectl version --client
kind version
```

#### 2. Create Kind Cluster

```bash
kind create cluster --name vehicle
kubectl cluster-info
kubectl get nodes
```

#### 3. Install Dependencies in Kubernetes Directory

```bash
cd Kubernetes
uv sync
cd ..
```

Ensure you're back in the root directory.

#### 4. Build Docker Image for Kubernetes

```bash
docker build -t vehicle-damage-identifier:v1 -f kubernetes/Dockerfile .
```

#### 5. Local Testing with Docker

```bash
docker run -it --rm -p 8080:8080 vehicle-damage-identifier:v1
```

#### 6. Test the API

In a new terminal window, use one of the following:

**Test prediction endpoint:**

```bash
curl -X POST http://localhost:8080/predict \
  -H "Content-Type: application/json" \
  -d '{"url": "https://raw.githubusercontent.com/AlbertPKW/Vehicle-Damage-Identification/refs/heads/main/1482.jpg"}'
```

**Test health endpoint:**

```bash
curl http://localhost:8080/health
```

Press `CTRL+C` to stop the uvicorn server.

#### 7. Load Image into Kind Cluster

```bash
cd kubernetes
kind load docker-image vehicle-damage-identifier:v1 --name vehicle
```

#### 8. Deploy to Kubernetes

```bash
kubectl apply -f k8s/deployment.yaml
kubectl get deployments
kubectl get pods
kubectl describe deployment vehicle-damage-identifier
kubectl logs -l app=vehicle-damage-identifier --tail=20
```

#### 9. Create Service

```bash
kubectl apply -f k8s/service.yaml
kubectl get services
kubectl describe service vehicle-damage-identifier
```

#### 10. Set Up Port Forwarding

```bash
kubectl port-forward service/vehicle-damage-identifier 30080:8080
```

In a new terminal, test the service:

```bash
curl http://localhost:30080/health
```

#### 11. Configure Auto-Scaling (HPA)

#### Install Metrics Server

```bash
cd kubernetes
kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml

kubectl patch -n kube-system deployment metrics-server --type=json \
  -p '[{"op":"add","path":"/spec/template/spec/containers/0/args/-","value":"--kubelet-insecure-tls"}]'

kubectl get deployment metrics-server -n kube-system
```

#### Apply Horizontal Pod Autoscaler

```bash
kubectl apply -f k8s/hpa.yaml
kubectl get hpa
kubectl describe hpa vehicle-damage-identifier-hpa
```

#### 12. Test Prediction on Kubernetes

```bash
curl -X POST http://localhost:30080/predict \
  -H "Content-Type: application/json" \
  -d '{"url": "https://raw.githubusercontent.com/AlbertPKW/Vehicle-Damage-Identification/refs/heads/main/1482.jpg"}'
```

#### 13. Load Testing and Autoscaling
This will simulate multiple concurrent requests to test autoscaling capabilities.

Run the load test:

```bash
uv run python load_test.py
```

Monitor HPA and pods in separate terminals:

```bash
# Terminal 1: Watch HPA
kubectl get hpa -w

# Terminal 2: Watch pods
kubectl get pods -w
```

#### 14. Clean Up

```bash
# Delete all resources for the app
kubectl delete all -l app=vehicle-damage-identifier

# Delete HPA
kubectl delete hpa vehicle-damage-identifier-hpa

# Delete the cluster
kind delete cluster --name vehicle
```

## Project Structure

```
Vehicle-Damage-Identification/
├── README.md
├── download_model.ipynb
├── test.py
├── invoke.py
├── load_test.py
├── Dockerfile
├── kaggle.json (add this file)
├── vehicle_classifier_mobilenet_v2.onnx (generated after running download_model.ipynb)
├── vehicle_classifier_mobilenet_v2.onnx.data (generated after running download_model.ipynb)
├── kubernetes/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app.py
└── k8s/
    ├── deployment.yaml
    ├── service.yaml
    └── hpa.yaml
```

## Notes

- Models are stored in ONNX format for optimal inference performance
- AWS Lambda deployment is suitable for low-traffic, cost-sensitive applications
- Kubernetes deployment provides scalability and is ideal for production use cases with variable load
- The health endpoint (`/health`) is useful for monitoring and load balancer health checks
- All endpoints expect JSON payloads with image URLs
