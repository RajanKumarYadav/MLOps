# Session 3 | Instructor guide

**Build once and serve two local clients**

## Before class

- [ ] Read the [Dockerfile](docker-containerized-ml-app/app/Dockerfile) alongside [.dockerignore](docker-containerized-ml-app/app/.dockerignore). Install Docker Desktop with Linux containers and curl as described in the [lab](README.md).
- [ ] Check `docker version` for a server. Reserve ports 15081 and 15082 on localhost. Check `docker ps -a` and `docker image ls` for existing lab names. Choose different names throughout if they are taken.
- [ ] If bandwidth is limited, build `s3-course:lab` using the commands below before class. Explain why cached builds look different. Keep the repository intact so the Session 2 sample path resolves.
- [ ] Have the [exercise sheet](EXERCISES.md) visible. Students can reuse the instructor's first container on their own machine if they ran the demo with you. Skip duplicate launch commands.

## Outcomes

Students can explain the build context and cache, verify which user runs the app, trace a request from a host port to Gunicorn, inspect logs and replace one container without interrupting a second instance.

## 85-minute plan

| Minutes | Activity | Checkpoint |
| --- | --- | --- |
| 0–7 | Compare two laptops | List three reasons a Python app can fail elsewhere |
| 7–19 | Start the build and draw its inputs | Predict what reaches /app |
| 19–31 | Trace layers and training | Explain why a model exists in the image |
| 31–43 | Start Gunicorn and send a request | Read both ends of the port mapping |
| 43–54 | Diagnose an intentional failure | Separate host, network and API symptoms |
| 54–63 | Inspect files and rebuild | Identify a reused layer |
| 63–73 | Run a two-instance handoff | Show the second instance still responding |
| 73–85 | [Quiz](QUIZ.md) and recap | Justify one operational decision |

## Opening discussion

“Have you ever written Python code that works on your laptop but fails on someone else's machine? Why do you think that happens?” Collect differences in Python version, installed libraries, file paths and model artifacts. Ask “Which of those did we have to prepare by hand last time?”

A Dockerfile is a recipe. Building makes an image, like a prepared batch of dough. You can start two separate containers from the same image, much like baking two loaves from that batch. For port mapping, picture a hotel switchboard. Two external numbers can connect to the same room number in different buildings.

## Whiteboard

```text
build context . -> allow four files -> dependencies -> learner -> train -> image
                                                                          |
host 127.0.0.1:15081 -> container A :5000 -> Gunicorn -> app:app <---------+
host 127.0.0.1:15082 -> container B :5000 -> Gunicorn -> app:app <---------+
```

Draw the image once. Circle the two host ports. Ask “What must be unique on the same host IP?” Listen for the published port and container name. The two internal listeners can both use 5000.

## Live demonstration

Use the repository root in PowerShell, CMD or macOS/Linux. Substitute `curl.exe` for `curl` in Windows PowerShell. Wait a few seconds after launch before HTTP checks.

1. **Start the build.** Type the final dot slowly. Ask “Which directory can COPY read?” Expect “The build context after filtering.” It is the app folder here.

```sh
cd Session_3_Lab/docker-containerized-ml-app/app
docker version
docker build -t s3-course:lab .
docker image inspect --format "{{.Config.WorkingDir}} {{.Config.User}}" s3-course:lab
```

2. **Narrate the layers while waiting.** Read `FROM python:3.12-slim` and `WORKDIR /app`. The requirements file goes in first, so a change to app.py can reuse the install layer. Explain that pip's `--no-cache-dir` controls pip downloads and Docker separately caches image layers. Point out `USER learner` and `COPY --chown=learner . .`. Ask “Where did the joblib come from if the ignore file excludes it?” Expect “RUN python train.py creates it during the build.” Trace the target in [train.py](docker-containerized-ml-app/app/train.py). The tiny lab CSV remains in the image. Only use data approved for distribution.

3. **Start the service.** `EXPOSE 5000` documents the container port. `CMD` starts Gunicorn and imports the Flask object named app from app.py. The `if __name__` guard keeps the development server from starting on import.

```sh
docker run -d --name s3-course-a -p 127.0.0.1:15081:5000 s3-course:lab
docker port s3-course-a 5000/tcp
docker logs s3-course-a
curl -fsS http://127.0.0.1:15081/health
```

Ask “Why does the log mention 0.0.0.0:5000 while our client uses 127.0.0.1:15081?” Gunicorn listens on container interfaces. Docker publishes the host side on loopback.

## Intentional failure and recovery

4. **Send an invalid body, then a valid one.** Ask students to predict whether a 400 means the container stopped.

```sh
curl -sS -i -H "Content-Type: application/json" -d "{}" http://127.0.0.1:15081/diabetesPrediction
curl -fsS -H "Content-Type: application/json" --data-binary "@../../../Session_2_Lab/testing/input_diabetes.json" http://127.0.0.1:15081/diabetesPrediction
```

The first response reports a missing data array. The corrected POST returns a Negative label. Ask “Which machine opened the sample file?” Expect “The host running curl.” This is why the file can be outside the Docker build context.

| Symptom | Demonstrate this check |
| --- | --- |
| Cannot contact Docker | Look for Server in `docker version` |
| Connection refused | Use `docker ps -a`, then `docker logs s3-course-a` and `docker port s3-course-a` |
| Failed to read local file | Check the current folder and sample path before changing the image |
| HTTP 400 | Read the response body and compare the input wrapper with the Session 2 sample |

5. **Inspect and rebuild.** Ask students to point out a cached layer before revealing the [worked examples](SOLUTIONS.md).

```sh
docker exec s3-course-a whoami
docker build --progress=plain -t s3-course:lab .
```

Expect `learner`. Look for `CACHED` near the installation and training steps when inputs and cache are unchanged. If a layer ran again, inspect its inputs and the base image before drawing a conclusion.

6. **Hand off to a second instance.** Use task 6 from [the solutions](SOLUTIONS.md) live. Ask for a prediction from B before stopping A. Have a student check B after A stops. That block also removes both lab containers and their tag.

## Student doubts and misconceptions

- **“Does starting a container retrain the model?”** The build's RUN step trains. Starting runs the saved CMD.
- **“Why didn't changing a host file change the running app?”** This example copies files into the image. Rebuild and recreate the container to pick up a change.
- **“Can I assume a non-root process because the name says learner?”** Inspect the running identity with whoami. A descriptive image tag alone proves nothing.
- **“Does a successful health request prove the right model was shipped?”** Pair it with a known input and check image identity.

## Assignment and assessment

Use [tasks 1–3](EXERCISES.md) for individual checks. In pairs, assign one person to operate the terminal during tasks 4–6 and one to record evidence. Swap before the handoff.

Award 2 points each for build context and runtime user, correct port mapping, endpoint evidence, cache and error diagnosis, and a verified handoff with scoped cleanup. Total 10.

## Recap and transition

Ask “If two builds serve different predictions, can the Docker tag tell us which training choices were better?” Tags help locate builds. [Session 4](../Session_4_Lab/README.md) uses MLflow to record parameters and compare errors across runs.
