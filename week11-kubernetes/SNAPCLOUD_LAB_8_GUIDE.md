# ☸️ SnapCloud Lab 8 (M8): Containers & Kubernetes (minikube & AWS EKS)

**Module:** Cloud Computing Development (Level 6 · CRN 17561)  
**Prerequisite:** Docker Desktop installed (plus `kubectl` and `minikube` or `eksctl`)

---

## 🎯 Lab Objectives
1. Package SnapCloud into a **Docker container image** and push it to Docker Hub or Amazon ECR.
2. Deploy **3 replicas** with liveness/readiness health probes using a Kubernetes `Deployment` and `Service`.
3. Test **self-healing** by deleting a running Pod and watching Kubernetes automatically recreate it.

---

## 1️⃣ Build & Push the SnapCloud Container Image (10 Mins)
Copy `main.py` and `requirements.txt` from `week2-ec2-local/` (or `week9-dynamodb-cloudfront/`) into `week11-kubernetes/`:
```bash
cd week11-kubernetes
cp ../week2-ec2-local/main.py ../week2-ec2-local/requirements.txt .

docker build -t <YOUR_DOCKERHUB_USERNAME>/snapcloud:v1 .
docker push <YOUR_DOCKERHUB_USERNAME>/snapcloud:v1
```
Update `image:` in `k8s/deployment.yaml` to `<YOUR_DOCKERHUB_USERNAME>/snapcloud:v1`.

---

## 2️⃣ Part A: Deploy Locally with `minikube` (15 Mins)
```bash
minikube start
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml

kubectl get pods
kubectl get svc snapcloud-service

# Open the service URL in your browser
minikube service snapcloud-service
```

### Test Kubernetes Self-Healing
```bash
# Delete one pod and immediately watch Kubernetes spin up a replacement
kubectl delete pod <POD_NAME>
kubectl get pods
```

---

## 3️⃣ Part B: Deploy on AWS EKS (Optional Cloud Step)
> [!WARNING]
> **Cost Alert:** An AWS EKS control plane costs ~$0.10/hour and is **not** covered by the AWS Free Tier. Always run `eksctl delete cluster` immediately after capturing screenshots!

```bash
eksctl create cluster --name snapcloud-cluster --region us-east-1 --node-type t3.micro --nodes 2
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
kubectl get svc snapcloud-service   # Use EXTERNAL-IP in browser

# MANDATORY CLEANUP:
eksctl delete cluster --name snapcloud-cluster --region us-east-1
```
