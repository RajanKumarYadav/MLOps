# Session 3 — Package the API with Docker

**Build and run a portable prediction service in 30 minutes.**

## Learning objectives

- Read a Dockerfile and identify cached layers.
- Run Gunicorn as a non-root user.
- Publish a port and inspect container logs.

## Flow

```text
CSV + training code + pinned packages -> image with fitted pipeline
host 5000 -> container 5000 -> Gunicorn -> Flask
```

## Why this matters in MLOps

Session 2 depended on a local Python environment. This image carries the same pipeline into Minikube in Session 6 and Azure in Session 9.

## Prerequisites and files

Docker Desktop running Linux containers and the Session 2 API concepts. All build files live in `docker-containerized-ml-app/app`. See the [course setup](../README.md#setup).

| File or folder | Purpose |
| ---|--- |
| `app.py` | Validates rows, orders features and returns labels |
| `diabetes.csv` and `train.py` | Training data and reproducible pipeline |
| `requirements.txt` | Python pins including Gunicorn |
| `Dockerfile` and `.dockerignore` | Build instructions and allowed files |

## Step-by-step implementation

Start in the repository root. Commands work in PowerShell, CMD and macOS/Linux shells unless marked. Use the activated course environment in each Python terminal.

1. Check that Docker reports both a client and a server. Stop any previous Flask instance on port 5000.

```sh
cd Session_3_Lab/docker-containerized-ml-app/app
docker version
docker build -t diabetes-prediction-app:1.0.0 .
```

2. Follow the Dockerfile from top to bottom.

| Instruction | What it does |
| --- | --- |
| `FROM python:3.12-slim` | Starts from a small Linux image with Python. |
| `WORKDIR` | Creates and selects /app. |
| `ENV` | Skips writing Python bytecode. |
| `COPY requirements.txt .` | Keeps dependency inputs separate from code. |
| `RUN pip install` | Installs pins without keeping pip's cache. Docker can reuse this layer after code edits. |
| `RUN useradd …` | Creates a user and gives it a writable working directory. |
| `USER` | Drops root privileges. |
| `COPY --chown …` | Adds only files allowed by .dockerignore. |
| `RUN python train.py` | Fits the tiny classroom dataset inside the image. Use a registry for large production models. |
| `EXPOSE` | Documents port 5000. |
| `CMD` | Runs Gunicorn on all container interfaces and imports app from app.py. |

3. Start a detached container. The first port is on your computer and the second is inside the container.

```sh
docker run -d --name diabetes-lab -p 127.0.0.1:5000:5000 diabetes-prediction-app:1.0.0
docker ps
docker logs diabetes-lab
```

## Verify it works

Stay in the build directory. Allow a few seconds for the worker to start.

PowerShell

```powershell
Invoke-RestMethod http://127.0.0.1:5000/health
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:5000/diabetesPrediction -ContentType application/json -InFile ../../../Session_2_Lab/testing/input_diabetes.json
```

CMD or macOS/Linux

```sh
curl -fsS http://127.0.0.1:5000/health
curl -fsS -H "Content-Type: application/json" --data-binary "@../../../Session_2_Lab/testing/input_diabetes.json" http://127.0.0.1:5000/diabetesPrediction
```

Expect `{"status":"ok"}` and `{"predictions":["Negative"]}`. PowerShell displays the same fields as objects.

## Common errors and quick fixes

| Symptom | Fix |
| ---|--- |
| Cannot connect to daemon | Start Docker Desktop and wait for docker version to show Server. |
| Port allocated | Use 5050:5000 and replace 5000 in the request URL with 5050. |
| Dockerfile missing | Run the build inside the app folder and include the final dot. |

## Cleanup

```sh
docker stop diabetes-lab
docker rm diabetes-lab
```

Optionally run `docker image rm diabetes-prediction-app:1.0.0` to reclaim image space.

## Self-check quiz and mini-challenge

<details>
<summary>1. Why copy requirements first?</summary>

Editing app.py can leave the install layer cached.

</details>

<details>
<summary>2. Does EXPOSE publish a port?</summary>

The run flag -p publishes it.

</details>

<details>
<summary>3. What does app:app mean?</summary>

Import the Flask object named app from the app module.

</details>

**Optional challenge** Bind the same image to port 5050 and test it without rebuilding.
