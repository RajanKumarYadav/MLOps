# Session 3 | Worked solutions

**Build once and serve two local clients**

Use [Session 3's prerequisites](README.md) and a running Linux Docker engine. From the repository root run

```sh
cd Session_3_Lab/docker-containerized-ml-app/app
docker version
```

Stay here for all six tasks. Use `curl.exe` in Windows PowerShell and `curl` in CMD or macOS/Linux. Reserve tag `s3-course:lab`, containers `s3-course-a` and `s3-course-b` and loopback ports 15081 and 15082. Check `docker ps -a` and `docker image ls` first. If a name is taken, use another throughout. Wait for the worker after each launch. Reuse your running A if you followed the instructor demo.

Run each command separately. The expected output excerpts omit IDs, timestamps and other variable build details. The last task includes cleanup.

## 1. Identify the image

The dot supplies the app directory. The Dockerfile sets the working directory and switches user before `RUN python train.py` builds the model.

```sh
docker build -t s3-course:lab .
docker image inspect --format "{{.Config.WorkingDir}} {{.Config.User}}" s3-course:lab
```

**Expected result**

```text
/app learner
```

**Common mistake**  Building from the repository root uses the wrong context.

## 2. Publish a local port

The left side of the mapping fixes the host address and port. The right side reaches the container. Wait for startup before the curl line.

```sh
docker run -d --name s3-course-a -p 127.0.0.1:15081:5000 s3-course:lab
docker port s3-course-a 5000/tcp
curl -fsS http://127.0.0.1:15081/health
```

**Expected result**

```text
127.0.0.1:15081
{"status":"ok"}
```

**Common mistake**  Launching twice with the same name fails. Inspect the existing container first.

## 3. Verify a prediction

Gunicorn imports app:app. The host curl process reads the sample and sends the bytes. Log timestamps and process IDs vary.

```sh
docker logs s3-course-a
curl -fsS -H "Content-Type: application/json" --data-binary "@../../../Session_2_Lab/testing/input_diabetes.json" http://127.0.0.1:15081/diabetesPrediction
```

**Expected result**

```text
Starting gunicorn 27.0.1
Listening at: http://0.0.0.0:5000
{"predictions":["Negative"]}
```

**Common mistake**  A local file-read error occurs before Flask receives anything.

## 4. Explain the fifth file

The four allowlisted files are app.py, train.py, diabetes.csv and requirements.txt. The joblib is generated. An app.py edit occurs after dependency installation in the build sequence, so Docker can reuse that earlier layer. A warm BuildKit cache can show the excerpt below.

```sh
docker exec s3-course-a whoami
docker exec s3-course-a python -c "from pathlib import Path; print(sorted(p.name for p in Path('.').iterdir() if p.is_file()))"
docker build --progress=plain -t s3-course:lab .
```

**Expected result**

```text
learner
['app.py', 'diabetes.csv', 'model_diabetes_prediction.joblib', 'requirements.txt', 'train.py']
CACHED
```

**Common mistake**  A cold cache can rerun steps. The pip flag alone cannot tell you whether Docker reused the layer.

## 5. Triage a rejected request

A 400 with Flask's validation message shows the request reached the application. Fix the input at the caller. Keep the same URL.

```sh
curl -sS -i -H "Content-Type: application/json" -d "{}" http://127.0.0.1:15081/diabetesPrediction
curl -fsS -H "Content-Type: application/json" --data-binary "@../../../Session_2_Lab/testing/input_diabetes.json" http://127.0.0.1:15081/diabetesPrediction
```

**Expected result**

```text
HTTP/1.1 400 BAD REQUEST
{"error":"Expected a JSON object with a non-empty 'data' array."}
{"predictions":["Negative"]}
```

**Common mistake**  Using curl's fail flag on the intentional error can hide its body.

## 6. Switch between two instances

Both image lines should show the same full SHA if the rebuild reused the same image. Compare them before retiring A. If they differ, inspect the build history and start B from A's image ID instead. After B starts, pause for its worker. The selected HTTP output should appear in this order.

```sh
docker run -d --name s3-course-b -p 127.0.0.1:15082:5000 s3-course:lab
docker inspect --format "{{.Image}}" s3-course-a s3-course-b
curl -fsS http://127.0.0.1:15082/health
curl -fsS -H "Content-Type: application/json" --data-binary "@../../../Session_2_Lab/testing/input_diabetes.json" http://127.0.0.1:15082/diabetesPrediction
docker stop s3-course-a
docker rm s3-course-a
curl -fsS http://127.0.0.1:15082/health
docker stop s3-course-b
docker rm s3-course-b
docker image rm s3-course:lab
```

**Expected result**

```text
{"status":"ok"}
{"predictions":["Negative"]}
{"status":"ok"}
```

**Common mistake**  An image tag can move after a rebuild. Compare the actual image IDs. Do not remove shared Docker resources.

If interrupted, check `docker ps -a` and run the stop and removal lines only for containers you created. Remove the lab tag last.
