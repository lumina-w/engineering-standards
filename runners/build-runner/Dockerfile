# Build runner: a GitHub Actions runner for light jobs (commit and PR title
# lint, PR base check, secret scan, dependency audits, CI gates). No Docker
# engine and no sudo: it runs with every capability dropped and
# no-new-privileges, under the host user's rootless Docker.
ARG RUNNER_IMAGE=ghcr.io/actions/actions-runner:latest
FROM ${RUNNER_IMAGE}
# rebuild.sh prunes the old images it left behind by this label.
LABEL org.lumina-w.build-runner=1

USER root
# The cache directories exist in the image, owned by the runner user, so the
# named volumes mounted on them (CACHE=1) start with that owner.
RUN set -eux; \
    apt-get update; \
    apt-get install -y --no-install-recommends ca-certificates curl git jq python3 python3-pip python3-venv; \
    rm -rf /var/lib/apt/lists/*; \
    install -d -o runner -g runner /home/runner/.cache /home/runner/.cache/pip /home/runner/.npm

COPY entrypoint.sh /usr/local/bin/build-runner-entrypoint
RUN chmod 0755 /usr/local/bin/build-runner-entrypoint

USER runner
WORKDIR /home/runner
ENTRYPOINT ["/usr/local/bin/build-runner-entrypoint"]
