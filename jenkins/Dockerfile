# Jenkins with the tools our pipeline needs: Python, Docker and the Azure CLI
FROM jenkins/jenkins:lts-jdk21

# Root is needed to use the Docker engine of the host computer.
# This is fine for a local course project, but not for a shared server.
USER root

RUN apt-get update \
    && apt-get install -y --no-install-recommends python3 python3-venv \
    && rm -rf /var/lib/apt/lists/*

COPY --from=docker:cli /usr/local/bin/docker /usr/local/bin/docker
COPY --from=docker:cli /usr/local/libexec/docker/cli-plugins/docker-buildx /usr/local/libexec/docker/cli-plugins/docker-buildx

RUN python3 -m venv /opt/azure-cli \
    && /opt/azure-cli/bin/pip install --no-cache-dir azure-cli \
    && ln -s /opt/azure-cli/bin/az /usr/local/bin/az
