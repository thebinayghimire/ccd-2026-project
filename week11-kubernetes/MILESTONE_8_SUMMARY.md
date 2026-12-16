# SnapCloud Milestone 8 (Lab 8) — Docker & Kubernetes

**Date:** 16 December 2026
**Status:** ✅ LIVE on minikube (16 Dec 2026) — cluster v1.37.0, 3 pods Running, health round-robin across 3 different pod hosts verified, deleted pod auto-replaced (self-healing). Cluster left running for screenshots (`minikube stop` to clean up). EKS not done (optional, billed).
**Folder:** `week11-kubernetes/` · **Image:** `snapcloud:v1`

## What was built
- Copied the Lab 1 FastAPI app (`main.py`, `requirements.txt`) into this folder per the guide
  (stateless enough for probes; local-disk storage is the known Lab 1 limitation being demonstrated).
- `Dockerfile`: `python:3.12-slim`, non-root `appuser` (uid 10001), `/tmp/uploads` chowned,
  `HEALTHCHECK` on `/health`. `.dockerignore` added.
- `k8s/deployment.yaml`: **3 replicas**, resource requests/limits, liveness + readiness probes
  on `/health:8000`, image updated to `snapcloud:v1` (replace with Docker Hub/ECR URI after push).
- `k8s/service.yaml`: LoadBalancer `80 → 8000`.

## Verification (16 Dec 2026 — all passed)
```bash
docker build -t snapcloud:v1 .        # ✅ built
docker run -d -p 18000:8000 snapcloud:v1
curl localhost:18000/health            # {"status":"ok","storage":"/tmp/uploads"}
curl -F file=@t.png localhost:18000/upload   # ✅ uploaded inside container
curl localhost:18000/gallery           # ✅ image listed
# manifest schema check (python yaml): Deployment=3 replicas, probes present, Service 80->8000 ✅
```

## To finish the cluster step (install minikube first: `brew install minikube`)
```bash
cd week11-kubernetes
minikube start
minikube image load snapcloud:v1        # or: docker push <your-dockerhub>/snapcloud:v1 + update yaml image
kubectl apply -f k8s/deployment.yaml -f k8s/service.yaml
kubectl get pods        # expect 3 Running
minikube service snapcloud-service
# Self-healing proof:
kubectl delete pod <one-pod-name> && kubectl get pods   # replacement pod created automatically
minikube stop   # cleanup
```
> EKS is optional and **bills ~$0.10/hr for the control plane** — only if needed for screenshots, delete immediately after (`eksctl delete cluster`).

## Screenshots checklist
- [ ] `docker build` + `docker images` showing `snapcloud:v1`
- [ ] `kubectl get pods` — 3 Running replicas
- [ ] Pod deleted → replacement created (self-healing)
- [ ] App served via `minikube service snapcloud-service`
