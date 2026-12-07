# Runbook: <task>

<One sentence: what this procedure does and when it is used.>

<!--
Template from lumina-w/engineering-standards templates/docs/docs/runbooks/template.md.
Copy it to docs/runbooks/<task>.md. Every command must be copy-pasteable as
written. Delete this comment.
-->

## Contents

<!-- toc -->
- [When to use it](#when-to-use-it)
- [Before you start](#before-you-start)
- [Steps](#steps)
- [Verify](#verify)
- [Roll back](#roll-back)
<!-- tocstop -->

## When to use it

<The symptom, alert or request that leads here, and when not to use it.>

## Before you start

- Access needed: <host, role, secret>.
- Impact: <downtime, data at risk, who to tell first>.

## Steps

1. <Step.>

   ```sh
   <exact command>
   ```

## Verify

<How to tell it worked: the command and the output to expect.>

## Roll back

<How to undo each step if it fails, in reverse order.>
