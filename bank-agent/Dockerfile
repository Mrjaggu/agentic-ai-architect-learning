# The Enterprise Banking Agent as a container. Standard library only, so the image stays small.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 \
    BANKAGENT_HOME=/var/lib/bankagent BANKAGENT_CONFIG=v2-fixed BANKAGENT_ENV=production

RUN useradd --system --uid 10001 --home /app bankagent && mkdir -p /var/lib/bankagent \
    && chown bankagent /var/lib/bankagent
WORKDIR /app
COPY bankagent/ bankagent/
COPY evals/ evals/
USER bankagent

EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8080/healthz', timeout=2).status == 200 else 1)"
CMD ["python", "-m", "bankagent", "serve", "--port", "8080"]
