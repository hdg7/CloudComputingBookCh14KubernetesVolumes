# Chapter 14 Volumes on Kubernetes

This repository contains the Volumes on Kubernetes tutorial mentioned in **Chapter 14** of the book:

[**Cloud Computing for Artificial Intelligence: Concepts, Methods, and Practical Tools**](https://amzn.eu/d/02lMPIKf)

# Extending Multi-Service Kubernetes Setup: Adding Volumes and a Save Script

This guide explains how to extend a multi-service Kubernetes cluster by adding **Persistent Volumes** and a custom script that saves files within the volume, while continuing to use **Ingress** for traffic routing.

---

## **Prerequisites**
- **Docker** installed and running.
- **Kind** installed ([Kind documentation](https://kind.sigs.k8s.io/)).
- **kubectl** installed and configured.
- Kubernetes manifests for cluster configuration (`cluster-config.yml`), ingress controller (`deploy.yaml`), applications (`main-app.yaml`, `foo-appDeploy.yaml`, `bar-app.yaml`, `restapi-appDeploy.yaml`), volume configuration (`savescriptVol.yaml`), save script deployment (`savescriptDeploy.yaml`), and ingress rules (`example-ingress.yaml`).

---

## **Steps to Extend the Setup with Volumes and Save Script**

### **1. Build Your Custom Service Image**
Navigate to your application directory and build the Docker image:

```bash
cd app/
sudo docker build . -t restapi
```

This command:
- Uses the `Dockerfile` in the `app/` directory.
- Tags the image as `restapi`.

---

### **2. Build the Save Script Image**
Navigate to the directory containing your save script and build its image:

```bash
cd saveScript/
sudo docker build . -t savescript
```

This creates an image for the script that will write files to the volume.

---

### **3. Create a Kind Cluster**
Use your custom Kind configuration file to create a cluster:

```bash
sudo kind create cluster --name mycluster --config cluster-config.yml
```

---

### **4. Deploy the Ingress Controller**
Apply the manifest that installs the NGINX Ingress controller:

```bash
sudo kubectl apply -f deploy.yaml
```

Wait until the Ingress controller pod is ready:

```bash
sudo kubectl wait --namespace ingress-nginx --for=condition=ready pod --selector=app.kubernetes.io/component=controller --timeout=90s
```

---

### **5. Load Images into the Kind Cluster**
Make both images available to all nodes in the Kind cluster:

```bash
sudo kind load docker-image restapi --name mycluster
sudo kind load docker-image savescript --name mycluster
```

---

### **6. Deploy Applications and Volume**
Apply the manifests for your applications and the volume configuration:

```bash
sudo kubectl apply -f main-app.yaml
sudo kubectl apply -f bar-app.yaml
sudo kubectl apply -f foo-appDeploy.yaml
sudo kubectl apply -f restapi-appDeploy.yaml
sudo kubectl apply -f savescriptVol.yaml
sudo kubectl apply -f savescriptDeploy.yaml
```

- `savescriptVol.yaml` defines the PersistentVolume and PersistentVolumeClaim.
- `savescriptDeploy.yaml` deploys the save script container and mounts the volume at `/mnt/data`.

---

### **7. Configure Ingress**
Apply the Ingress resource that routes traffic to all services:

```bash
sudo kubectl apply -f example-ingress.yaml
```

Ensure the Ingress manifest includes rules for all paths (e.g., `/foo`, `/bar`, `/restapi/web`, `/save`).

---

### **8. Test Access**
Verify that all services are accessible via Ingress:

```bash
curl localhost/bar
curl localhost/foo
curl localhost/
curl localhost/restapi/web
curl localhost/save
```

---

### **9. Interact with the Volume**
Copy files from the volume to your local machine:

```bash
sudo kubectl cp savescript-app-<pod-id>:/mnt/data/2025-12-04_23-01-00.txt ./2025-12-04_23-01-00.txt
```

Upload a file to the volume:

```bash
sudo kubectl cp hey.txt savescript-app-<pod-id>:/mnt/data/hi.txt
```

Download the uploaded file:

```bash
sudo kubectl cp savescript-app-<pod-id>:/mnt/data/hi.txt ./hello.txt
```

Replace `<pod-id>` with the actual pod name from:

```bash
kubectl get pods
```

---

### **10. Delete the Cluster**
When finished, delete the Kind cluster:

```bash
sudo kind delete cluster --name mycluster
```

---

## **Tips**
- To update your custom service or script, rebuild the image and reload it into Kind:
  ```bash
  docker build . -t restapi
  docker build . -t savescript
  kind load docker-image restapi --name mycluster
  kind load docker-image savescript --name mycluster
  kubectl apply -f restapi-appDeploy.yaml
  kubectl apply -f savescriptDeploy.yaml
  ```
- To check the status of pods:
  ```bash
  kubectl get pods
  ```
- To debug Ingress issues, inspect logs of the Ingress controller:
  ```bash
  kubectl logs -n ingress-nginx <controller-pod-name>
  ```

---
