# Deploy the banking agent to AWS (ECS on Fargate)

The main path. It reuses the pattern from Chapter 7: an image in ECR, a Fargate service, secrets from Secrets Manager, logs in CloudWatch, and a pipeline that deploys with OIDC — no long-lived keys. Chapter 7 shows the same stack in Terraform; this guide uses the AWS CLI so every step is visible.

> **Tested and untested.** The service, its start command and its production settings are tested in this repository (`python -m bankagent milestone 6`, and the container's exact command with `BANKAGENT_ENV=production`). Building the image and running these AWS commands need Docker and an AWS account, which our test environment doesn't have — run them in yours, and expect to adjust names, subnets and roles.

## What you deploy, and what this demo leaves out

One container running `python -m bankagent serve` on port 8080, with `/healthz` for liveness and `/readyz` reporting the **config version** — that is how a deployment proves which release is serving.

The course app keeps its state (workflow records, the synthetic provider, memory, traces and the audit log) in **SQLite inside the task**. That is fine for a single-task demo and wrong for production: state is lost when the task stops, and two tasks would disagree. Before real traffic you'd move workflow and action records to a managed database (RDS or Aurora PostgreSQL), traces to an OpenTelemetry collector, and the audit log to append-only storage (S3 with Object Lock) — the design in Ch 16 §5b. Run **one task** until then.

## 1. Build and push the image

```bash
export AWS_REGION=ap-south-1 ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
export REPO=$ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/bankagent TAG=$(git rev-parse --short HEAD)

aws ecr create-repository --repository-name bankagent --image-scanning-configuration scanOnPush=true
aws ecr get-login-password --region $AWS_REGION | docker login --username AWS --password-stdin $ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com
docker build --platform linux/amd64 -t $REPO:$TAG bank-agent/
docker push $REPO:$TAG
```

Tag images with the git commit, never `latest` — a rollback needs a name to roll back to.

## 2. Secrets, roles and logs

```bash
aws secretsmanager create-secret --name bankagent/api-token --secret-string "$(openssl rand -hex 24)"
aws secretsmanager create-secret --name bankagent/approver-token --secret-string "$(openssl rand -hex 24)"
aws logs create-log-group --log-group-name /ecs/bankagent
```

Two roles, as in Chapter 7: the **execution role** pulls the image, reads the two secrets and writes logs; the **task role** is what the application itself may do — for this app, nothing beyond its own container. Two different tokens mean the identity that chats with the agent cannot approve its disputes.

## 3. Register the task definition and create the service

Fill in `<ACCOUNT_ID>`, `<REGION>` and `<GIT_SHA>` in `task-definition.json`, then:

```bash
aws ecs create-cluster --cluster-name bankagent
aws ecs register-task-definition --cli-input-json file://bank-agent/deploy/aws/task-definition.json
aws ecs create-service --cluster bankagent --service-name bankagent --task-definition bankagent \
  --desired-count 1 --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[<PRIVATE_SUBNET>],securityGroups=[<SG>],assignPublicIp=DISABLED}" \
  --deployment-configuration "deploymentCircuitBreaker={enable=true,rollback=true},minimumHealthyPercent=0,maximumPercent=100"
```

Put it in private subnets behind an internal load balancer (Chapter 7's network layout); the agent should never be directly reachable from the internet. `minimumHealthyPercent=0, maximumPercent=100` keeps exactly one task, because of the SQLite note above.

## 4. Verify the release that is actually serving

```bash
curl -s https://<internal-host>/readyz          # {"ready": true, "config": "v2-fixed", ...}
curl -s -X POST https://<internal-host>/v1/chat -H "Authorization: Bearer $API_TOKEN" \
  -H 'Content-Type: application/json' -d '{"customer_id":"c-101","message":"When is my instalment due?"}'
```

A green pipeline is not proof (Chapter 7) — one real request, end to end, is.

## 5. Roll back

Two kinds of rollback, both one command:

```bash
# The image is bad: point the service at the previous task-definition revision
aws ecs update-service --cluster bankagent --service bankagent --task-definition bankagent:<PREVIOUS_REVISION>

# The behaviour is bad but the image is fine: register a revision with the previous config version
#   (edit BANKAGENT_CONFIG to v1-baseline in task-definition.json, register it, then update-service)
```

The deployment circuit breaker also rolls back automatically when new tasks fail their health checks. `/readyz` then tells you which config is serving.

## 6. Drill: diagnose an injected failure

Never in production — the service refuses to start with `BANKAGENT_FAULTS` set when `BANKAGENT_ENV=production`. In a **staging** service, set `BANKAGENT_ENV=staging` and `BANKAGENT_FAULTS=version-fallback`, send a dispute, then:

```bash
curl -s https://<staging-host>/v1/workflows/wf-0001/trace -H "Authorization: Bearer $API_TOKEN"
curl -s "https://<staging-host>/v1/audit?workflow_id=wf-0001" -H "Authorization: Bearer $API_TOKEN"
```

Answer from the evidence alone: which agent decided, which tool version the gateway routed to, whether anything was written, what the customer was told — then bring the trace to the Chapter 40 simulation.

## CI/CD

`../github-actions/deploy-aws.yml` runs the tests and all six milestones, builds and pushes the image, renders the task definition with the new image and deploys it — using GitHub's OIDC token to assume an AWS role, as in Chapter 7. Copy it to `.github/workflows/` when you're ready; it isn't enabled by default.
