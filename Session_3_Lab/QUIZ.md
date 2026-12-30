# Session 3 | Quiz

**Build once and serve two local clients**

Allow 12 minutes. Choose one option per multiple-choice question. For questions 6–8, explain your reasoning in one or two sentences. For 9–10, talk through the evidence and the action you would take.

## Multiple choice

**1. What does the final dot in docker build specify?**

- A. Image tag
- B. Build context
- C. User
- D. Published port

**2. Which instruction selects the runtime user?**

- A. FROM
- B. EXPOSE
- C. USER
- D. WORKDIR

**3. When is the joblib first produced here?**

- A. While building the training layer
- B. Each health request
- C. On the first POST
- D. When Docker reads EXPOSE

**4. Which flag publishes port 5000 locally as 15081?**

- A. `-p 5000:15081`
- B. `--name 15081`
- C. `-p 127.0.0.1:15081:5000`
- D. `-d`

**5. What does Gunicorn's app:app select?**

- A. Two containers
- B. The training function
- C. A network alias
- D. A Flask object in the app module

## Conceptual questions

**6. Why copy requirements separately before the source?**

**7. Why can an ignored model file still appear in /app?**

**8. How can two instances listen on port 5000 together?**

## Interview scenarios

**9. A user gets a connection refusal. A teammate gets a 400 response. Where do you start with each?**

**10. A teammate rebuilt a tag while A stayed up. Can you assume B runs identical code?**

---

## Answer key and explanations

**1.** B. The dot selects the current directory for the build context.

**2.** C. USER learner sets the user for later build steps and the default runtime.

**3.** A. RUN python train.py saves the model while building. Docker can later reuse that layer.

**4.** C. The host address and published port precede the internal port.

**5.** D. The first app names the module. The second names its application object.

**6.** The dependency layer can remain cached when only a later source file changes. This speeds up repeated builds.

**7.** The ignore rules filter host inputs. The training step creates a new file inside the image.

**8.** Each has its own network namespace in this setup. Different published host ports route to the two internal listeners.

**9.** For refusal check the running container, logs and port mapping. For a 400 inspect the response body, content type and payload because a server answered.

**10.** Inspect each container's image ID. A running container keeps its original image while a tag can point to a newer build. Verify both with a known request before switching.
