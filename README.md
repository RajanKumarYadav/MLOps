# MLOps in ten hands-on labs

Build a classifier, turn it into an HTTP service, and learn how to compare, package and release models. Each lab includes a working example, a verification step, a troubleshooting table and a short quiz. Start with [Session 1](Session_1_Lab/) or follow the prerequisites below.

The diabetes example is for teaching software and ML workflows. It is unsuitable for medical decisions. Use the classroom data only. Session 4 switches to housing prices to introduce regression metrics.

```text
1  Notebook baseline -> 2  Flask API -> 3  Docker image -> 6  Local Kubernetes
|                       |                 |                        |
+-> 4  Track runs ----> 5  Registry        +-> 9  Azure Web App -> 10  CI/CD
                        |                        ^
                        +-> 7  Logging --------> 8  Design review
```

Sessions 4–5 teach model management. Sessions 6 and 9–10 deploy the simpler Session 3 image. Session 7 revisits the Python code behind that image.

## Lab roadmap

| Session | Topic | Core tools | Est. time | Difficulty | Prerequisites |
| --- | --- | --- | --- | --- | --- |
| [1](Session_1_Lab/README.md) | Classify diabetes data | Jupyter, scikit-learn | 35 min | Beginner | Python basics |
| [2](Session_2_Lab/README.md) | Serve JSON predictions | Flask, joblib | 30 min | Beginner | 1 |
| [3](Session_3_Lab/README.md) | Package the API | Docker, Gunicorn | 30 min | Beginner | 2 |
| [4](Session_4_Lab/README.md) | Compare housing models | MLflow Projects, SQLite | 35 min | Intermediate | 1 |
| [5](Session_5_Lab/README.md) | Register and serve | MLflow Registry, Flask | 50 min | Intermediate | 2, 4 |
| [6](Session_6_Lab/README.md) | Deploy to Kubernetes | Minikube, kubectl | 45 min | Intermediate | 3 |
| [7](Session_7_Lab/README.md) | Structure and debug | Python logging, Flask | 40 min | Intermediate | 2 |
| [8](Session_8_Lab/README.md) | Review design patterns | PDF or Word viewer | 25 min | Intermediate | 1–7 concepts |
| [9](Session_9_Lab/README.md) | Deploy manually | Azure CLI, ACR, App Service | 55 min | Intermediate | 3, Azure |
| [10](Session_10_Lab/README.md) | Automate releases | GitHub Actions, OIDC | 60 min | Advanced | 9, GitHub |

Allow extra time for downloads, cluster startup and cloud access.

## Setup

1. Install [Git](https://git-scm.com/downloads) and a maintained [Python 3.12](https://www.python.org/downloads/) distribution. A current [uv](https://docs.astral.sh/uv/) can provide a patched interpreter with `uv python install 3.12`. Clone once, or open the root of your existing checkout.

```sh
git clone https://github.com/RajanKumarYadav/MLOps.git
cd MLOps
```

2. Create one local environment. If `python --version` shows 3.12, use the first command. Otherwise choose the appropriate alternative below.

```sh
python -m venv .venv
```

- Windows with the Python launcher — `py -3.12 -m venv .venv`
- macOS/Linux — `python3.12 -m venv .venv`
- With uv on any platform — `uv venv --python 3.12 --seed .venv`

3. Activate from the repository root **in every new Python terminal**.

| Shell | Command |
| --- | --- |
| Windows PowerShell | `.\.venv\Scripts\Activate.ps1` |
| Windows CMD | `.venv\Scripts\activate.bat` |
| macOS/Linux bash or zsh | `source .venv/bin/activate` |

If PowerShell blocks activation, use CMD. Verify the interpreter and update pip once.

```sh
python --version
python -m pip install --upgrade pip
```

4. Open a session link above and follow its numbered steps. Start each guide at the repository root. Install only the requirements that guide lists. Use `python -m pip check` after installing. Stop foreground servers with Ctrl+C and leave the environment with `deactivate`.

5. Add tools as needed.

| When | Tool and check |
| --- | --- |
| HTTP tests | curl on macOS/Linux, curl.exe on Windows, or Invoke-RestMethod in PowerShell |
| 3, 6, 9, 10 | [Docker Desktop](https://docs.docker.com/desktop/) in Linux container mode. Check both sections of `docker version`. |
| 6 | [Minikube](https://minikube.sigs.k8s.io/docs/start/) and [kubectl](https://kubernetes.io/docs/tasks/tools/). Check `minikube version` and `kubectl version --client`. |
| 9–10 | Optional Azure subscription and [Azure CLI](https://learn.microsoft.com/cli/azure/install-azure-cli). Run `az version`. Live resources cost money. Follow cleanup in the labs. |
| 10 | A dedicated GitHub repository with Actions for the cloud exercise. You can run CI locally. |

## Version matrix

The direct lab dependencies use stable releases resolved together on Python 3.12. The [Python 3.12 series](https://peps.python.org/pep-0693/) receives security fixes. Python 3.12 meets the minimum version for these NumPy and scikit-learn releases. Prefer the latest patched 3.12 available. The Docker tag `python:3.12-slim` follows patch updates.

| Component | Version | Purpose |
| --- | --- | --- |
| Python | 3.12.x | Local verification on 3.12.12, Linux image on 3.12.16 |
| scikit-learn, joblib | 1.10.0, 1.6.0 | Shared training pipeline, RMSE and local persistence |
| NumPy, pandas | 2.6.0, 3.1.2 | Numeric arrays and named feature tables |
| Matplotlib, seaborn | 3.11.2, 0.13.2 | Notebook charts |
| JupyterLab, ipykernel | 4.7.0, 7.4.0 | Interactive notebook and Python kernel |
| Flask, requests | 3.1.3, 2.34.2 | JSON API and MLflow proxy |
| Gunicorn | 27.0.1 | WSGI server inside Linux containers. Run Flask directly on Windows. |
| [MLflow](https://pypi.org/project/mlflow/3.19.0/), skops | 3.19.0, 0.16.0 | Named logged models, signatures, registry and [scikit-learn serialization](https://mlflow.org/docs/latest/ml/model-registry/tutorial/) |
| pytest, Ruff | 9.2.0, 0.17.8 | CI smoke tests and lint |

### Why train before serving?

`model_diabetes_prediction.joblib` contains fitted parameters, feature order and preprocessing tied to the training libraries. Loading an old pickle under a different scikit-learn version can fail or give unreliable results. Only load files you trust. See [scikit-learn model persistence](https://scikit-learn.org/stable/model_persistence.html).

The notebook creates its own local model. Session 2 uses `python training/train.py` from its session folder. Session 7 uses `python main.py`. The standalone Docker labs train during the build from the included CSV. Generated models, local MLflow stores, logs and virtual environments stay out of Git.

## Troubleshooting FAQ

| Symptom | Quick fix |
| --- | --- |
| Address already in use | Stop the other Flask, Docker or MLflow server. Sessions 2–5 reuse 5000. Inspect `netstat -ano` on Windows or `lsof -i :5000` on macOS/Linux. Map another host port with `-p 127.0.0.1:5050:5000` for Docker. |
| InconsistentVersionWarning or pickle load failure | Install the lab pins, regenerate the model from the trusted CSV and restart the server. |
| Cannot connect to Docker daemon | Start Docker Desktop, select Linux containers and wait for `docker version` to show the server. |
| ErrImagePull or ImagePullBackOff | Compare `minikube image ls` with the exact manifest tag. Follow Session 6 to import the archive into the correct profile. |
| Module missing | Check `python -c "import sys; print(sys.executable)"` points into .venv and install the correct requirements. |
| Empty MLflow UI | Check the tracking URI and working folder. Use a fresh terminal between Sessions 4 and 5. |

For a first milestone, finish Sessions 1–3 and compare the same sample request locally and inside Docker. Both should return `{"predictions":["Negative"]}`.
