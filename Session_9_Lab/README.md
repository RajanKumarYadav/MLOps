# Session 9 — Deploy manually to Azure App Service

**Publish a Linux container to Azure Container Registry (ACR) and run it on the web in 55 minutes.**

## Learning objectives

- Tag an image for a private registry.
- Give a Web App permission to pull using managed identity.
- Configure the application port and check the deployed API.
- Remove billable resources.

## Flow

```text
Docker build -> ACR (private image) <- pull via managed identity
browser -> HTTPS -> Linux Web App -> Gunicorn :5000
```

## Why this matters in MLOps

Session 8 asked how to identify a deployed model. This session uses a named container tag and Session 10 replaces manual releases with commit-based tags.

## Prerequisites and files

Session 3, Docker Desktop, a current [Azure CLI](https://learn.microsoft.com/cli/azure/install-azure-cli), a subscription with permission to create resources and assign roles, and permission to push to ACR. **Basic ACR and B1 hosting incur charges.** Use a dedicated group and classroom data only. This example exposes a public endpoint. The complete build context is in `DeployMLAppViaAzureWebApp/`. See the [course setup](../README.md#setup).

| File or folder | Purpose |
| ---|--- |
| `app.py` | Validates rows, orders features and returns labels |
| `diabetes.csv` and `train.py` | Training data and reproducible pipeline |
| `requirements.txt` | Python pins including Gunicorn |
| `Dockerfile` and `.dockerignore` | Build instructions and allowed files |

## Step-by-step implementation

Start in the repository root. Commands work in PowerShell, CMD and macOS/Linux shells unless marked. Use the activated course environment in each Python terminal.

1. **Build locally and select your subscription.** Replace every angle-bracket placeholder including the brackets before running a command. Choose globally unique names for `<YOUR_ACR_NAME>` (lowercase letters and numbers) and `<YOUR_APP_NAME>`. Use an unused group name if `rg-mlops-class` already exists. Replace eastus with an allowed region if needed.

```sh
cd Session_9_Lab/DeployMLAppViaAzureWebApp
docker build --platform linux/amd64 -t diabetes-api:1.0.0 .
az login
az account show --query name -o tsv
```

If needed, run `az account set --subscription "<YOUR_SUBSCRIPTION_ID>"`. The portal notes describe equivalents. Create each resource once.

2. **Create the registry.** In Azure Portal choose **Resource groups → Create**, then **Container registries → Create**, Basic, RBAC Registry Permissions and admin disabled. The [ACR CLI](https://learn.microsoft.com/cli/azure/acr) equivalent is

```sh
az group create -n rg-mlops-class -l eastus
az acr create -g rg-mlops-class -n <YOUR_ACR_NAME> --sku Basic --role-assignment-mode rbac --admin-enabled false
az acr show -n <YOUR_ACR_NAME> --query loginServer -o tsv
az acr show -n <YOUR_ACR_NAME> --query id -o tsv
```

Copy the two outputs as `<LOGIN_SERVER>` (hostname only, which may include a suffix) and `<ACR_RESOURCE_ID>` (full resource path).

3. **Publish the image.** Use the CLI with Docker and confirm the tag in **ACR → Repositories → diabetes-api**.

```sh
az acr login -n <YOUR_ACR_NAME>
docker tag diabetes-api:1.0.0 <LOGIN_SERVER>/diabetes-api:1.0.0
docker push <LOGIN_SERVER>/diabetes-api:1.0.0
```

4. **Create the Web App.** In **App Services → Create → Web App**, choose Container, Linux, Basic B1 and the ACR image above. Use a classic single container for these commands. The first pull may fail until you complete step 5.

```sh
az appservice plan create -g rg-mlops-class -n plan-mlops-class --is-linux --sku B1
az webapp create -g rg-mlops-class -p plan-mlops-class -n <YOUR_APP_NAME> --sitecontainers-app false --container-image-name <LOGIN_SERVER>/diabetes-api:1.0.0
az webapp identity assign -g rg-mlops-class -n <YOUR_APP_NAME> --query principalId -o tsv
```

5. **Authorize the pull.** Copy the last output as `<PRINCIPAL_ID>`. In the portal enable **Web App → Identity → System assigned**, then use **ACR → Access control (IAM)** to assign AcrPull to that identity. Select managed identity for registry authentication in Deployment Center. Managed identity avoids storing an ACR admin password. Configure `WEBSITES_PORT` in Environment variables to match Gunicorn. See [container configuration](https://learn.microsoft.com/azure/app-service/configure-custom-container) and [identity flags](https://learn.microsoft.com/cli/azure/webapp/config).

```sh
az role assignment create --assignee-object-id <PRINCIPAL_ID> --assignee-principal-type ServicePrincipal --role AcrPull --scope <ACR_RESOURCE_ID>
az webapp config set -g rg-mlops-class -n <YOUR_APP_NAME> --acr-use-identity true
az webapp config appsettings set -g rg-mlops-class -n <YOUR_APP_NAME> --settings WEBSITES_PORT=5000 --output none
az webapp restart -g rg-mlops-class -n <YOUR_APP_NAME>
az webapp show -g rg-mlops-class -n <YOUR_APP_NAME> --query defaultHostName -o tsv
```

## Verify it works

Replace `<APP_HOST>` with the last hostname, without a scheme. Wait for image pull and startup. From the build directory

PowerShell

```powershell
Invoke-RestMethod https://<APP_HOST>/health
Invoke-RestMethod -Method Post -Uri https://<APP_HOST>/diabetesPrediction -ContentType application/json -InFile ../../Session_2_Lab/testing/input_diabetes.json
```

CMD or macOS/Linux

```sh
curl -fsS https://<APP_HOST>/health
curl -fsS -H "Content-Type: application/json" --data-binary "@../../Session_2_Lab/testing/input_diabetes.json" https://<APP_HOST>/diabetesPrediction
```

Expect `{"status":"ok"}` and `{"predictions":["Negative"]}`. PowerShell displays the same fields as objects.

## Common errors and quick fixes

| Symptom | Fix |
| ---|--- |
| Unrecognized CLI flag | Update Azure CLI and check `az webapp config set --help`. |
| Push denied | Check subscription, registry hostname and your AcrPush role or equivalent. |
| Image pull denied | Verify the Web App identity has AcrPull at registry scope and allow time for propagation. |
| 503 or startup timeout | Check WEBSITES_PORT and Deployment Center logs. Verify a Linux amd64 image. |

## Cleanup

Keep the resources only if continuing immediately to Session 10. Stopping the app alone can leave the plan and registry billing. Inspect the group first and delete only a dedicated lab group. Confirm when prompted.

```sh
az resource list -g rg-mlops-class -o table
az group delete -n rg-mlops-class
```

## Self-check quiz and mini-challenge

<details>
<summary>1. Who pushes the image?</summary>

Your signed-in identity uses Docker to push to ACR.

</details>

<details>
<summary>2. Who pulls the image?</summary>

The Web App uses its managed identity with AcrPull.

</details>

<details>
<summary>3. Why set WEBSITES_PORT?</summary>

The classic container must receive forwarded traffic on Gunicorn's listening port.

</details>

**Optional challenge** Publish tag 1.0.1 and use Deployment Center to switch back to 1.0.0. Record the two tags.
