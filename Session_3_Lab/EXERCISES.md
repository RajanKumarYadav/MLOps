# Session 3 | Exercises

**Build once and serve two local clients**

Use [Session 3's prerequisites](README.md) and a running Linux Docker engine. From the repository root run

```sh
cd Session_3_Lab/docker-containerized-ml-app/app
docker version
```

Stay here for all six tasks. Use `curl.exe` in Windows PowerShell and `curl` in CMD or macOS/Linux. Reserve tag `s3-course:lab`, containers `s3-course-a` and `s3-course-b` and loopback ports 15081 and 15082. Check `docker ps -a` and `docker image ls` first. If a name is taken, use another throughout. Wait for the worker after each launch. Reuse your running A if you followed the instructor demo.

Record the command and relevant output for each check. Use [the Session 2 sample](../Session_2_Lab/testing/input_diabetes.json) for scoring. Keep the original build files intact.

## 1. Identify the image

**Beginner**

Build the app with the reserved tag and inspect its working directory and configured user.

**Acceptance criteria**  Give the build context, work directory and user. Explain which instruction fits the model.

<details>
<summary>Hint</summary>

Look for the instruction that executes training before a container starts.

</details>

## 2. Publish a local port

**Beginner**

Launch A in the background so only the local machine can use port 15081. Query its mapping and health.

**Acceptance criteria**  Show the mapping from host 15081 to container 5000 and the JSON response. Leave A running.

<details>
<summary>Hint</summary>

The container listens on Gunicorn's bind port. The client uses the published port.

</details>

## 3. Verify a prediction

**Beginner**

Read A's startup logs and submit the sample file to its prediction route.

**Acceptance criteria**  Identify the process, its internal port and the response label. State where curl reads the file.

<details>
<summary>Hint</summary>

Trace the three parent directories from the build context back to the repository root.

</details>

## 4. Explain the fifth file

**Intermediate**

Check the running identity, list regular files under /app and repeat the build without edits.

**Acceptance criteria**  Name the four allowed inputs and the extra generated file. Report actual cache behavior and explain which layer a change to app.py could reuse.

<details>
<summary>Hint</summary>

Read .dockerignore together with both COPY instructions.

</details>

## 5. Triage a rejected request

**Intermediate**

Send an empty JSON object, inspect the full HTTP response and recover on A without restarting.

**Acceptance criteria**  Capture the error code and message, then the label from a valid retry. Explain why changing the published port would not help.

<details>
<summary>Hint</summary>

Use an option that prints headers and preserves the error body.

</details>

## 6. Switch between two instances

**Real-world challenge**

A second class needs the same service while you retire A. Start B on localhost port 15082 from the same image. Check B before and after retiring A.

**Acceptance criteria**  Compare both image IDs, verify health and scoring on B, remove A and repeat B's health check. Remove only B and the lab image tag afterward.

<details>
<summary>Hint</summary>

The inspect field for an image differs from a container's own ID. Keep both containers alive for the comparison.

</details>

Compare your evidence with the [worked solutions](SOLUTIONS.md) after attempting all six tasks.
