# Image runner: a GitHub Actions runner with its own Docker engine.
# It runs under the sysbox runtime, which isolates the inner dockerd with a
# user namespace, so the container needs neither --privileged nor the host's
# Docker socket. Root inside the container is an unprivileged user on the host.
ARG RUNNER_IMAGE=ghcr.io/actions/actions-runner:latest
FROM ${RUNNER_IMAGE}
# rebuild.sh prunes the old images it left behind by this label.
LABEL org.lumina-w.image-runner=1

USER root
RUN set -eux; \
    apt-get update; \
    apt-get install -y --no-install-recommends ca-certificates curl gnupg jq; \
    install -m 0755 -d /etc/apt/keyrings; \
    curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc; \
    chmod a+r /etc/apt/keyrings/docker.asc; \
    . /etc/os-release; \
    echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu ${VERSION_CODENAME} stable" > /etc/apt/sources.list.d/docker.list; \
    apt-get update; \
    apt-get install -y --no-install-recommends docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin; \
    usermod -aG docker runner; \
    rm -rf /var/lib/apt/lists/*

COPY entrypoint.sh /usr/local/bin/image-runner-entrypoint
RUN chmod 0755 /usr/local/bin/image-runner-entrypoint

# The entrypoint starts dockerd as root, then drops to the runner user.
ENTRYPOINT ["/usr/local/bin/image-runner-entrypoint"]
