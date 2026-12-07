# CLAUDE.md: <repo-name>

@AGENTS.md

@.agents/agent-standard.md

<!--
Only what Claude Code needs beyond AGENTS.md and what would cause real damage
if missed (Documentation Standard, "CLAUDE.md"). Do not import any other file:
an import loads it into every session, so link it instead. Delete the
"Critical" or "Claude Code" section when it has nothing to say, and delete the
shared git flow block in a main-only repository. Delete this comment.
-->

### Critical

- <At most ten items that break production, lose data or leak secrets if
  missed, each one or two lines with a link to where it is explained.>

### Claude Code

- <MCP servers, skills and hooks of this repository, and what each is for.>

### Shared git flow

<!-- shared-git-flow:start -->

@.claude/shared-git-flow.md

<!-- shared-git-flow:end -->
