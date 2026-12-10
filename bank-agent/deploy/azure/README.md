# Deploy the banking agent to Azure Container Apps (appendix)

The same container on Azure, for teams whose platform is Azure. The concepts map one to one onto the AWS guide: a registry, a managed container runtime, secrets, logs, and a rollback you can run in one command. Container Apps calls each deployment a **revision**; rollback means sending traffic back to the previous revision.

> **Tested and untested.** As with AWS, the application and its production settings are tested here; these Azure commands need an Azure subscription and weren't run in our test environment.

The SQLite caveat from the AWS guide applies unchanged: run **one replica** for the demo, and move workflow records, traces and the audit log to managed services before real traffic.

## 1. Registry and image

```bash
export RG=rg-bankagent LOC=centralindia ACR=bankagent$RANDOM APP=bankagent ENVNAME=bankagent-env TAG=$(git rev-parse --short HEAD)
az group create -n $RG -l $LOC
az acr create -g $RG -n $ACR --sku Basic
az acr build -r $ACR -t bankagent:$TAG bank-agent/        # builds in Azure; no local Docker needed
```

## 2. Environment and app, in multiple-revision mode

```bash
az containerapp env create -g $RG -n $ENVNAME -l $LOC
az containerapp create -g $RG -n $APP --environment $ENVNAME \
  --image $ACR.azurecr.io/bankagent:$TAG --registry-server $ACR.azurecr.io \
  --target-port 8080 --ingress internal --min-replicas 1 --max-replicas 1 \
  --revisions-mode multiple --revision-suffix $TAG \
  --secrets api-token=<API_TOKEN> approver-token=<APPROVER_TOKEN> \
  --env-vars BANKAGENT_CONFIG=v2-fixed BANKAGENT_ENV=production \
             BANKAGENT_API_TOKEN=secretref:api-token BANKAGENT_APPROVER_TOKEN=secretref:approver-token
```

Multiple-revision mode is what makes traffic splitting and instant rollback possible; with a revision suffix per commit, every release has a stable name. Use `--ingress internal` so only your network reaches the agent.

## 3. Release a new version and shift traffic

```bash
az containerapp update -g $RG -n $APP --image $ACR.azurecr.io/bankagent:$NEW_TAG --revision-suffix $NEW_TAG
az containerapp ingress traffic set -g $RG -n $APP --revision-weight $APP--$TAG=90 $APP--$NEW_TAG=10   # canary
az containerapp ingress traffic set -g $RG -n $APP --revision-weight $APP--$NEW_TAG=100                 # promote
```

## 4. Roll back

```bash
az containerapp ingress traffic set -g $RG -n $APP --revision-weight $APP--$TAG=100
az containerapp revision list -g $RG -n $APP -o table
```

To roll back behaviour without a new image, create a revision with `--set-env-vars BANKAGENT_CONFIG=v1-baseline` and send traffic to it. `/readyz` on each revision reports which config it serves.

## 5. Drill

As on AWS: only in a non-production app, set `BANKAGENT_ENV=staging` and `BANKAGENT_FAULTS=version-fallback` on a test revision, send a dispute, and diagnose it from `/v1/workflows/<id>/trace` and `/v1/audit`.
