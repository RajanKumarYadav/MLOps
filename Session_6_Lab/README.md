# Session 6 — Deploy to Minikube

**Run a health-checked API behind a Kubernetes NodePort in 45 minutes.**

## Learning objectives

- Load a local image into a cluster.
- Match pod labels to a Service selector.
- Distinguish readiness and liveness.
- Debug and remove a deployment.

## Flow

```text
client -> local 8080 -> Service 80 -> ready pod 5000 -> Flask
Deployment -> replica + CPU/memory budget + /health probes
```

## Why this matters in MLOps

Session 5 separated the model server and its client. Here you deploy the single-container design from Session 3 to learn routing and recovery before adding more services.

## Prerequisites and files

Docker Desktop, Minikube and kubectl. Use a local learning cluster. Build and manifest files are under `docker-containerized-ml-app-minikube/app`. See the [course setup](../README.md#setup).

| File or folder | Purpose |
| ---|--- |
| `app.py` | Validates rows, orders features and returns labels |
| `diabetes.csv` and `train.py` | Training data and reproducible pipeline |
| `requirements.txt` | Python pins including Gunicorn |
| `Dockerfile` and `.dockerignore` | Build instructions and allowed files |
| `deployment.yaml` | One replica, probes and resource limits |
| `service.yaml` | NodePort forwarding port 80 to 5000 |

## Step-by-step implementation

Start in the repository root. Commands work in PowerShell, CMD and macOS/Linux shells unless marked. Use the activated course environment in each Python terminal.

1. Start the local cluster. Confirm the current context is `minikube` before applying anything.

```sh
cd Session_6_Lab/docker-containerized-ml-app-minikube/app
minikube start --driver=docker
kubectl config current-context
kubectl get nodes
```

2. Build, export and import the image. The archive avoids relying on your host and cluster sharing a Docker daemon. Wait for the load to finish.

```sh
docker build -t diabetes-prediction-app:1.0.0 .
docker save -o diabetes-lab.tar diabetes-prediction-app:1.0.0
minikube image load diabetes-lab.tar
minikube image ls
```

3. Confirm the image tag appears. `IfNotPresent` lets the node use it. Readiness controls traffic, while repeated liveness failures trigger a restart. The pod requests 100m CPU and 192Mi memory and is limited to one CPU and 512Mi.

```sh
kubectl apply -f deployment.yaml -f service.yaml
kubectl rollout status deployment/diabetes-prediction-app --timeout=120s
kubectl get pods
kubectl get service diabetes-prediction-app-service
kubectl logs deployment/diabetes-prediction-app
```

4. Expect `1/1 Running` and a NodePort. Use port forwarding for a predictable localhost address on all platforms. Leave this command running.

```sh
kubectl port-forward service/diabetes-prediction-app-service 8080:80
```

To try the NodePort directly, run `minikube service diabetes-prediction-app-service --url` and use its printed URL while it runs. A LoadBalancer exercise would change the Service type and use `minikube tunnel`.

## Verify it works

In a second terminal at the repository root

PowerShell

```powershell
Invoke-RestMethod http://127.0.0.1:8080/health
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8080/diabetesPrediction -ContentType application/json -InFile Session_2_Lab/testing/input_diabetes.json
```

CMD or macOS/Linux

```sh
curl -fsS http://127.0.0.1:8080/health
curl -fsS -H "Content-Type: application/json" --data-binary "@Session_2_Lab/testing/input_diabetes.json" http://127.0.0.1:8080/diabetesPrediction
```

Expect `{"status":"ok"}` and `{"predictions":["Negative"]}`. PowerShell displays the same fields as objects.

## Common errors and quick fixes

| Symptom | Fix |
| ---|--- |
| ImagePullBackOff | Check the full tag in minikube image ls. Reload the archive and run `kubectl rollout restart deployment/diabetes-prediction-app`. |
| Pod pending or restarting | Run `kubectl describe pods -l app=diabetes-prediction-app` and check events and logs. |
| No endpoints | Match Service selector and pod labels, then check readiness. |

## Cleanup

Stop forwarding with Ctrl+C. In the manifest directory confirm your Minikube context, then run

```sh
kubectl delete -f service.yaml -f deployment.yaml
minikube stop
```

Remove the generated archive with `Remove-Item diabetes-lab.tar` (PowerShell), `del diabetes-lab.tar` (CMD) or `rm diabetes-lab.tar` (macOS/Linux).

## Self-check quiz and mini-challenge

<details>
<summary>1. Why import the image?</summary>

The node may use a separate image store.

</details>

<details>
<summary>2. What happens when readiness fails?</summary>

The Service stops routing to the pod.

</details>

<details>
<summary>3. Which port reaches Gunicorn?</summary>

Target port 5000. Port 80 belongs to the Service.

</details>

**Optional challenge** Scale to two replicas and watch both become ready with kubectl get pods -w.
