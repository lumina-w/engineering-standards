# Infrastructure repository starter

Provider-neutral starting structure for an infrastructure repository. This is
not a deployable configuration. Choose the provider, provisioning tool and
runtime according to the service and the approved infrastructure standard.

- `environments/`: environment-specific definitions and controls.
- `modules/`: reusable infrastructure definitions.

Before provisioning, document the owner, state storage and access controls,
secret management, review process, monitoring, backup and recovery, and the
rollback procedure. Add the chosen tool's lockfiles and automated formatting,
validation, security and plan checks. Keep credentials and state files out of
version control. Apply changes only through the authorized deployment process.
