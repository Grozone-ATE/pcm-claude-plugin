# PCM Claude Code Plugin `v1.0.0` Upgrade Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task according to each task's Gate (`tdd`, `checkpoint`, or `isolate`). Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Upgrade `Grozone-ATE/pcm-claude-plugin` from `v0.1.0` to `v1.0.0` to support Milestone 2 direct-write MCP tools (`pcm_review_question`, `pcm_review_glossary`, `pcm_qa_manage_case_or_feedback`, `pcm_qa_trigger_eval_run` + dry-run polling) with strict interactive human confirmation before every live mutation.

**Architecture:** Updates the zero-secret plugin manifests (`.claude-plugin/marketplace.json`, `.claude-plugin/plugin.json`), skills (`pcm-review-rubric`, `pcm-qa-eval`), slash commands (`/pcm:review`, `/pcm:qa-eval`), `README.md`, and CI contract validator (`tests/validate_plugin.py`) on feature worktree `.worktrees/feat-plugin-v1-0`.

**Tech Stack:** Claude Code plugin/marketplace manifests (JSON), Markdown YAML-frontmatter skills & commands, Python 3.11 stdlib contract validator + `PyYAML`, `claude plugin validate`.

**Spec:** `../review-station/docs/superpowers/specs/2026-12-03-pcm-claude-mcp-integration-design.md`

---

## Global Constraints

- Zero secrets, zero API tokens, and zero copyrighted/internal question bank items in `pcm-claude-plugin`.
- Exact version parity `"1.0.0"` across `.claude-plugin/marketplace.json` (`metadata.version`, `plugins[0].version`), `.claude-plugin/plugin.json` (`version`), and `tests/validate_plugin.py`.
- All YAML frontmatter values containing `[...]` or `<...>` (e.g. `argument-hint`) must be quoted.
- Every backticked `pcm_*` tool reference in Markdown must exist in the exact 19-tool M2 allowlist (`15` M1 tools + `4` M2 write tools).
- Every live mutation (`pcm_review_question`, `pcm_review_glossary`, `pcm_qa_manage_case_or_feedback`, `pcm_qa_trigger_eval_run`) requires **explicit teacher/QC confirmation in chat after displaying the exact proposed payload/diff** — zero batch-approve loops and zero auto-overwrite on `409 stale_inspect_token`.
- No AI attribution trailers in commits; stay on `feat/plugin-v1-0` in `.worktrees/feat-plugin-v1-0` until user merge signal.

## Review Focus

1. **Silent Overwrite After `409 stale_inspect_token`:** Skills/commands must explicitly instruct Claude to abort on `409`, display the refreshed card state, and ask for fresh confirmation before calling `pcm_review_question` again (pinned in `skills/pcm-review-rubric/SKILL.md`, `commands/review.md`, and `tests/validate_plugin.py`).
2. **Batch Auto-Approval Drift:** `/pcm:review` and `pcm-review-rubric` must forbid multi-card approve loops — max 1 card approved per explicit user confirmation turn.
3. **Blind-Mode Write Blocking:** Writing after `pcm_sample_questions(blind_mode=true)` requires calling `pcm_reveal_answer_key` (or `pcm_get_question(blind_mode=false)`) first to get an unblinded `inspect_token`.
4. **Deprecated Manifest Field / Frontmatter Parse Failure:** `claude plugin validate` and PyYAML parsing must pass with **0 warnings and 0 errors**.
5. **Tool Name Drift Between `review-station` M2 and Plugin Markdown:** `tests/validate_plugin.py` enforces exact match against all 19 M2 tool names.

## Execution Gates

- Task 1: Upgrade Manifests, Skills, Commands & Onboarding Docs to `v1.0.0` — **Gate:** tdd — self-contained Markdown/JSON + validator contract tests.

---

### Task 1: Upgrade Manifests, Skills, Commands, README & Validator to `v1.0.0`

**Gate:** tdd

**Files:**
- Modify: `.claude-plugin/marketplace.json`
- Modify: `.claude-plugin/plugin.json`
- Modify: `skills/pcm-review-rubric/SKILL.md`
- Modify: `skills/pcm-qa-eval/SKILL.md`
- Modify: `commands/review.md`
- Modify: `commands/qa-eval.md`
- Modify: `README.md`
- Modify: `tests/validate_plugin.py`

**Interfaces:**
- Consumes: `review-station` M2 MCP tool schemas (`#16`–`#19` and `dry_run_job_id` on `#15`)
- Produces: Validated `pcm@grozone-pcm` `v1.0.0` bundle with 19-tool validator and confirmation-gated write instructions.

- [ ] **Step 1: Update `tests/validate_plugin.py` (RED first)**

Update `tests/validate_plugin.py` to require:
- Version parity `"1.0.0"` in `marketplace.json` & `plugin.json`
- `ALLOWED_MCP_TOOLS` containing all 19 tools (`15` M1 + `pcm_review_question`, `pcm_review_glossary`, `pcm_qa_manage_case_or_feedback`, `pcm_qa_trigger_eval_run`)
- Explicit assertions verifying `pcm_review_question`, `pcm_review_glossary`, `pcm_qa_manage_case_or_feedback`, `pcm_qa_trigger_eval_run` are documented in the plugin, and safety phrases (`stale_inspect_token` handling and single-card confirmation) appear in `skills/pcm-review-rubric/SKILL.md`.

- [ ] **Step 2: Run validator to confirm RED**

Run: `python tests/validate_plugin.py`
Expected: FAIL (`AssertionError` on version `"0.1.0" != "1.0.0"` and missing M2 tools).

- [ ] **Step 3: Update manifests, skills (`pcm-review-rubric`, `pcm-qa-eval`), commands (`review.md`, `qa-eval.md`), and `README.md` for `v1.0.0`**

1. Bump version to `"1.0.0"` in `.claude-plugin/marketplace.json` and `.claude-plugin/plugin.json` and update descriptions for read + confirmation-gated write parity.
2. In `skills/pcm-review-rubric/SKILL.md` & `commands/review.md`:
   - Document M2 confirmation-gated direct write via `pcm_review_question` (requires `pcm:write`, unblinded `inspect_token`, explicit confirmation after showing B1–B4 diff + `?q=` link, single-card only, optional `resolve_flag_code`, abort & re-confirm on `409 stale_inspect_token`).
   - Document Glossary v1/v2 write workflow via `pcm_review_glossary` (first inspect via `pcm_search_glossary` / `pcm_get_textbook_lesson`, show proposed edits/action, confirm with teacher before writing, explain v1 Grade 6–9 & cross-subject RBAC).
3. In `skills/pcm-qa-eval/SKILL.md` & `commands/qa-eval.md`:
   - Document confirmation-gated `pcm_qa_manage_case_or_feedback` (`eval_case`, `eval_verdict`, `qa_issue`, `qa_highlight`, `eval_item_issue`), `pcm_qa_trigger_eval_run` (`single_dry_run` / `batch <= 30`, concurrency `1..4`), and `pcm_qa_get_eval_run_detail(dry_run_job_id=...)` polling.
4. Update `README.md` for `v1.0.0` capabilities, `pcm:write` consent/PAT instructions, single-card confirmation guard, and troubleshooting (`stale_inspect_token`, `eval_run_already_running`, `forbidden_glossary_scope`).

- [ ] **Step 4: Run all validation gates**

Run:
```powershell
python tests/validate_plugin.py
claude plugin validate "C:\QuangHung\Grozone\pcm-claude-plugin\.worktrees\feat-plugin-v1-0"
claude plugin validate "C:\QuangHung\Grozone\pcm-claude-plugin\.worktrees\feat-plugin-v1-0\.claude-plugin\plugin.json"
```
Expected: `PLUGIN_CONTRACT_OK` and `√ Validation passed` (0 warnings, 0 errors).

- [ ] **Step 5: Commit on `feat/plugin-v1-0`**

Commit cleanly with `feat: upgrade pcm-claude-plugin to v1.0.0 with guarded M2 write workflows`.
