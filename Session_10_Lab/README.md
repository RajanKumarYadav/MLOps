# Session 10 — Ship through GitHub Actions

**Test a pull request and release the same built image to Azure on main in 60 minutes.**

## Learning objectives

- Reproduce the CI checks locally.
- Limit deployment to successful main builds.
- Exchange a GitHub OIDC token for short-lived Azure access.
- Trace a deployed tag to a commit.

## Flow

```text
PR -> Ruff -> train -> pytest -> Docker build
main -> same checks -> image archive -> OIDC login -> ACR :commit -> Web App -> health
```

## Why this matters in MLOps

Session 9 established the registry and runtime identity. A separate deployment identity now publishes the tested revision, leaving a commit and workflow run for each release.

## Prerequisites and files

Session 9's live Linux Web App and RBAC registry, GitHub Actions, Docker, Python 3.12 and access to configure Entra ID and Azure roles. The local CI exercise is free of Azure dependencies. Hosted runners and Azure resources can incur costs. Use a dedicated training repository. See the [course setup](../README.md#setup).

| File or folder | Purpose |
| ---|--- |
| `app.py` | Validates rows, orders features and returns labels |
| `diabetes.csv` and `train.py` | Training data and reproducible pipeline |
| `requirements.txt` | Python pins including Gunicorn |
| `Dockerfile` and `.dockerignore` | Build instructions and allowed files |
| `requirements-dev.txt` and `test_app.py` | Ruff, pytest and three API checks |
| `.github/workflows/deploy-azure-webapp.yml` | Two-job sample inside the app folder |
| `.gitignore` | Keeps generated models and caches out of the standalone repository |

## Step-by-step implementation

Start in the repository root. Commands work in PowerShell, CMD and macOS/Linux shells unless marked. Use the activated course environment in each Python terminal.

1. **Rehearse CI.** From the course root, enter the app folder and run the same checks as the hosted runner. Train before importing app.py in pytest.

```sh
cd Session_10_Lab/DeployMLAppViaAzureWebAppGitHubActions
python -m pip install -r requirements-dev.txt
ruff check .
python train.py
python -m pytest -q
docker build -t diabetes-api:ci .
```

2. **Prepare a standalone repository.** Replace each angle-bracket placeholder, including its brackets, before running commands. Create an empty private GitHub repository with `main` as its intended default branch. The nested workflow stays inactive here. From inside the app folder copy the source, including the hidden .github folder, to a **new sibling of the course checkout**. This command skips generated files and stops if the destination exists.

```sh
python -c "import shutil; shutil.copytree('.', '../../../diabetes-ci-lab', ignore=shutil.ignore_patterns('*.joblib','__pycache__','.pytest_cache','.ruff_cache','.venv','.env','.git'))"
cd ../../../diabetes-ci-lab
git init -b main
git remote add origin https://github.com/<OWNER>/<REPO>.git
```

Configure access before pushing.

3. **Set up [OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect).** In Microsoft Entra ID create a single-tenant app registration for this lab. In **Certificates & secrets → Federated credentials → Add credential**, select GitHub Actions, enter the exact owner and repository and select **Branch → main**. Confirm issuer `https://token.actions.githubusercontent.com`, subject `repo:<OWNER>/<REPO>:ref:refs/heads/main` and audience `api://AzureADTokenExchange`. No client secret is needed.

4. **Grant scoped roles.** In Azure IAM select the registration's service principal. Grant **AcrPush** and **Reader** at the registry for publishing and reading its hostname. Grant **Website Contributor** on the target Web App. Leave Session 9's separate runtime identity with AcrPull. Protect main with review requirements before collaborating.

5. **Set GitHub values** in **Settings → Secrets and variables → Actions**.

| Kind | Name | Value |
| --- | --- | --- |
| Secret | `AZURE_CLIENT_ID` | Application (client) ID of the registration |
| Secret | `AZURE_TENANT_ID` | Directory (tenant) ID |
| Secret | `AZURE_SUBSCRIPTION_ID` | Subscription ID from `az account show --query id -o tsv` |
| Variable | `ACR_NAME` | Registry name without hostname suffix |
| Variable | `AZURE_RESOURCE_GROUP` | Session 9 resource group |
| Variable | `AZURE_WEBAPP_NAME` | App name without domain |

6. **Publish the sample** after checking the remote and staged files. This push starts a deployment. Pull requests targeting main run CI only. A main push or a manual run on main uploads the image for one day. The deploy job needs successful CI, requests `id-token: write`, signs in with `azure/login@v2` and tags the image with the commit SHA.

```sh
git add .
git status --short
git commit -m "Test and deploy the classroom API"
git push -u origin main
```

## Verify it works

Expect `All checks passed!` and `3 passed` locally. In **Actions** open the run and confirm ci and deploy are green. Compare the current commit with the tag in the configured image.

```sh
git rev-parse HEAD
az webapp config show -g <RESOURCE_GROUP> -n <APP_NAME> --query linuxFxVersion -o tsv
```

Expect the image reference to end in the printed SHA. Use the hostname from Session 9.

PowerShell

```powershell
Invoke-RestMethod https://<APP_HOST>/health
```

CMD or macOS/Linux

```sh
curl -fsS https://<APP_HOST>/health
```

Expect `{"status":"ok"}`. A health check alone can still hit the previous instance during rollout. Confirm the new image in the startup logs.

## Common errors and quick fixes

| Symptom | Fix |
| ---|--- |
| No workflow | Ensure .github/workflows is at the new repository root. |
| OIDC fails | Match owner, repo, main branch, tenant and client ID. The deploy job needs id-token write. |
| Push fails | Check registry role assignments and the ACR_NAME variable. |
| Deployment skipped | PRs deliberately stop after CI. Check branch and CI status. |

## Cleanup

Disable the sample workflow when done. Remove the lab's federated credential, role assignments and GitHub configuration. Delete the dedicated app registration when no longer needed. After verifying the group contains only this lab, remove the billable resources.

```sh
az resource list -g <RESOURCE_GROUP> -o table
az group delete -n <RESOURCE_GROUP>
```

## Self-check quiz and mini-challenge

<details>
<summary>1. What blocks deployment after failed tests?</summary>

The deploy job depends on a successful ci job.

</details>

<details>
<summary>2. Why use OIDC?</summary>

The trusted GitHub branch can obtain temporary access without a stored Azure client password.

</details>

<details>
<summary>3. Why tag by SHA?</summary>

You can match the deployed image to a specific revision and locate a rollback candidate.

</details>

**Optional challenge** Create a branch with a deliberately failing assertion and open a pull request. Observe CI fail without any Azure login. Fix the assertion before merging.
