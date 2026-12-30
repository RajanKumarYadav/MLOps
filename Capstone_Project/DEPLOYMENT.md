# Optional deployment workshop

Complete the [local milestones](README.md) first. Keep the activated Python environment for `smoke.py`. Run commands from `Capstone_Project` in PowerShell, CMD or macOS/Linux. All Docker and Kubernetes commands below target your computer. No cloud sign-in is needed for sections 1–3.

## 1. Package the verified release · 20 minutes

Start Docker Desktop in Linux container mode. Use a new tag if you already have this one. Check `docker ps -a` first and choose a free container name and loopback port.

```sh
docker version
docker build -t diabetes-capstone:1.0.0 .
docker run -d --name capstone-api -p 127.0.0.1:5080:5000 diabetes-capstone:1.0.0
docker logs capstone-api
python smoke.py http://127.0.0.1:5080
```

Wait briefly for Gunicorn's worker if the first request cannot connect. Check that `/version` matches the local run, including its digest. The [Dockerfile](Dockerfile) installs only the runtime requirements and copies the API and release file. The [build filter](.dockerignore) excludes the training CSV, database and other local outputs. Gunicorn runs as `learner`. This image intentionally skips training so every deployment uses the tested artifact.

```sh
docker stop capstone-api
docker rm capstone-api
```

Keep the image for the next exercise. After a new release, use a fresh image tag and update the Deployment to match. Reusing a tag can leave an existing Kubernetes node running the cached build.

## 2. Deploy locally to Minikube · 30 minutes

Use a dedicated local profile. Check `minikube profile list` before starting. If `capstone-lab` is already in use, choose an unused name throughout. Note your current context with `kubectl config current-context` so you can restore it later. The explicit context flags keep these manifests off other clusters.

```sh
minikube start -p capstone-lab --driver=docker
kubectl --context capstone-lab get nodes
docker save -o lab-runs/capstone.tar diabetes-capstone:1.0.0
minikube -p capstone-lab image load lab-runs/capstone.tar
minikube -p capstone-lab image ls
kubectl --context capstone-lab apply -f k8s/
kubectl --context capstone-lab rollout status deployment/diabetes-capstone --timeout=120s
kubectl --context capstone-lab get pods,services
kubectl --context capstone-lab port-forward service/diabetes-capstone-service 8080:80
```

Leave forwarding running. In a second activated terminal from the same folder run

```sh
python smoke.py http://127.0.0.1:8080
```

Expect a ready pod, a NodePort service and three HTTP 200 responses. The port forward uses Service port 80, which routes to container port 5000. Readiness gates traffic and liveness helps the kubelet restart an unhealthy container. Neither probe checks statistical performance.

For an image pull failure compare the full Deployment tag with the node's image list. For a failing probe inspect events and logs.

```sh
kubectl --context capstone-lab describe pods -l app=diabetes-capstone
kubectl --context capstone-lab logs deployment/diabetes-capstone
```

**Cleanup** — Stop forwarding with Ctrl+C. Remove only the resources and disposable profile you created. Restore your previous context with `kubectl config use-context <PREVIOUS_CONTEXT>` if needed, replacing the placeholder.

```sh
kubectl --context capstone-lab delete -f k8s/
minikube delete -p capstone-lab
docker image rm diabetes-capstone:1.0.0
python -c "from pathlib import Path; Path('lab-runs/capstone.tar').unlink(missing_ok=True)"
```

## 3. Rehearse CI/CD without cloud access · 15 minutes

The [sample GitHub Actions workflow](.github/workflows/capstone.yml) is deliberately nested. It stays inactive in the course repository. To rehearse the checks locally, run in order and stop on any failure.

```sh
ruff check .
python train.py
python -m pytest -q
python monitor.py
```

Each training run creates a new local version. Repeat section 1 to build and smoke-test its image. A test failure should block delivery. A drift alert on the deliberately shifted batch is expected. Use it as a review exercise.

Read the workflow and identify the two jobs. CI trains a fresh release in a temporary runner, checks it, builds a commit-tagged image and verifies the packaged service against that runner's release. Its SQLite registry is temporary, so compare run IDs within the same execution. The same numeric model version can occur in different registries.

## 4. Optional hosted automation and Azure · only with approval

A hosted run requires GitHub access. Azure deployments can incur charges. Use a private classroom repository and only data approved for that environment. Skip this section for the full local project.

1. To enable hosted CI, place **the contents** of `Capstone_Project` at the root of a separate repository, including `.github/workflows/capstone.yml` and `.gitignore`. Exclude generated folders, models, archives and secrets. Check that the default branch is `main`. Pull requests and pushes to main run CI only.
2. For optional CD, use a dedicated existing Linux Web App with container port 5000 and an RBAC-mode ACR. See [Session 9](../Session_9_Lab/README.md) for the managed identity configuration and cleanup. The app's identity needs AcrPull. Do not target a production app.
3. Follow [Session 10's identity and repository settings](../Session_10_Lab/README.md) for the new repository. Bind the OIDC credential to its exact main branch. Use scoped registry push/read and Web App update permissions. Set secrets `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` and `AZURE_SUBSCRIPTION_ID`, plus variables `ACR_NAME`, `AZURE_RESOURCE_GROUP` and `AZURE_WEBAPP_NAME`. No password belongs in the image or source.
4. Only after deployment approval, manually run the workflow on main and select `deploy_azure`. It defaults to false. Only that branch and event can upload the tested archive and enable CD. The deploy job requires successful CI, signs in via OIDC, pushes the same image to ACR and updates the Web App.
5. Confirm the configured image tag matches the workflow commit. Compare the hosted `/version` response with the **CI smoke step's** run ID. During rollout an old instance may still answer health checks. Use the hosted endpoint only for classroom samples.
6. Disable the sample workflow and remove lab credentials and assignments after use. Follow Session 9 cleanup only for resources dedicated to this exercise. Never delete a shared group.
