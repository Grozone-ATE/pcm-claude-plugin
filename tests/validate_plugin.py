"""Zero-dependency CI contract validator for Grozone-ATE/pcm-claude-plugin."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

ALLOWED_MCP_TOOLS = frozenset(
    {
        "pcm_whoami",
        "pcm_list_curriculum",
        "pcm_question_stats",
        "pcm_quality_scan",
        "pcm_search_questions",
        "pcm_get_question",
        "pcm_sample_questions",
        "pcm_reveal_answer_key",
        "pcm_export_analysis_slice",
        "pcm_manage_audit_flag",
        "pcm_get_textbook_lesson",
        "pcm_search_glossary",
        "pcm_qa_list_tickets_and_issues",
        "pcm_qa_list_eval_cases_and_runs",
        "pcm_qa_get_eval_run_detail",
        "pcm_review_question",
        "pcm_review_glossary",
        "pcm_qa_manage_case_or_feedback",
        "pcm_qa_trigger_eval_run",
    }
)

EXPECTED_M2_WRITE_TOOLS = (
    "pcm_review_question",
    "pcm_review_glossary",
    "pcm_qa_manage_case_or_feedback",
    "pcm_qa_trigger_eval_run",
)

EXPECTED_SKILLS = ("pcm-review-rubric", "pcm-blind-audit", "pcm-analytics", "pcm-qa-eval")
EXPECTED_COMMANDS = ("stats.md", "review.md", "random-check.md", "verify-math.md", "qa-eval.md")

PUBLIC_SECRET_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("pat_prefix", re.compile(r"pcm_pat_[A-Za-z0-9_-]{12,}")),
    ("private_key", re.compile(r"-----BEGIN " + r"[A-Z ]*PRIVATE KEY-----")),
    ("bearer_token", re.compile(r"(?i)\bauthorization[\"']?\s*[:=]\s*[\"']?bearer\s+[A-Za-z0-9._~+/=-]{12,}")),
    (
        "hardcoded_credential",
        re.compile(
            r"(?i)\b(?:password|passwd|api_secret|signing_secret|access_token|refresh_token)"
            r"[\"']?\s*[:=]\s*[\"'][^\"'<>{}$]{6,}[\"']"
        ),
    ),
)

FORBIDDEN_LOCAL_PATH_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("windows_local_path", re.compile(r"\b[A-Za-z]:\\[A-Za-z0-9._-]+\\")),
    ("posix_home_path", re.compile(r"(?<![A-Za-z0-9_])/(?:Users|home)/[A-Za-z0-9._-]+/")),
)

SCANNED_EXTENSIONS = frozenset({".md", ".json", ".yml", ".yaml", ".txt", ".py", ".sh", ".toml"})
SKIP_DIR_NAMES = frozenset({".git", ".worktrees", "__pycache__", ".pytest_cache", "node_modules"})


def scan_text_for_leaks(text: str, rel_path: str) -> list[str]:
    """Return human-readable leak descriptions for secret literals or local dev paths."""
    findings: list[str] = []
    for label, pat in PUBLIC_SECRET_PATTERNS + FORBIDDEN_LOCAL_PATH_PATTERNS:
        if pat.search(text):
            findings.append(f"{rel_path}: matched {label}")
    return findings


def _iter_repo_text_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(root)
        if any(part in SKIP_DIR_NAMES for part in rel.parts[:-1]):
            continue
        if path.suffix.lower() in SCANNED_EXTENSIONS:
            files.append(path)
    return files


def _run_scanner_self_checks() -> None:
    """Verify leak scanner catches secrets/local paths across file types and allows clean content."""
    positive_samples = [
        ("README.md", "Token: " + "pcm_pat_" + "AbCdEf123456"),
        (".mcp.json", '{"headers": {"Authorization": "Bearer ' + "AbCdEf1234567890" + '"}}'),
        ("ci.yml", "password" + ': "supersecret123"'),
        ("key.txt", "-----BEGIN " + "RSA PRIVATE KEY-----"),
        ("notes.md", "C:" + "\\Users\\dev\\repo"),
        ("notes.md", "/" + "home/dev/repo"),
    ]
    for rel_path, sample in positive_samples:
        assert scan_text_for_leaks(sample, rel_path), f"Scanner failed to catch synthetic leak for {rel_path}"

    negative_samples = [
        ("README.md", "Đăng nhập bằng `<ten_tai_khoan>` và token `<PCM_TOKEN>`."),
        (".mcp.json", '{"mcpServers": {"pcm": {"type": "http", "url": "https://pcm.bookforge.vn/mcp"}}}'),
        ("ci.yml", 'password: ""\nAuthorization: Bearer <token>'),
    ]
    for rel_path, sample in negative_samples:
        hits = scan_text_for_leaks(sample, rel_path)
        assert not hits, f"Unexpected scanner hit on clean sample {rel_path}: {hits}"


def _extract_frontmatter(text: str, path: Path) -> dict[str, str]:
    lines = text.splitlines()
    if len(lines) < 3 or lines[0].strip() != "---":
        raise AssertionError(f"{path}: missing opening YAML frontmatter '---'")
    end_idx = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end_idx = i
            break
    if end_idx is None:
        raise AssertionError(f"{path}: unclosed YAML frontmatter '---'")
    meta: dict[str, str] = {}
    for raw in lines[1:end_idx]:
        if not raw.strip() or raw.strip().startswith("#"):
            continue
        if ":" not in raw:
            raise AssertionError(f"{path}: invalid frontmatter line: {raw!r}")
        k, v = raw.split(":", 1)
        val = v.strip()
        if (val.startswith("[") or val.startswith("<")) and not (val.startswith('"') or val.startswith("'")):
            raise AssertionError(f"{path}: frontmatter value for {k.strip()} should be quoted: {val!r}")
        meta[k.strip()] = val.strip('"').strip("'")
    return meta


def main() -> int:
    # 1. Manifests
    mp_path = ROOT / ".claude-plugin" / "marketplace.json"
    pl_path = ROOT / ".claude-plugin" / "plugin.json"
    mcp_path = ROOT / ".mcp.json"

    for p in (mp_path, pl_path, mcp_path, ROOT / "README.md", ROOT / "LICENSE"):
        assert p.is_file(), f"Missing required file: {p}"

    mp = json.loads(mp_path.read_text(encoding="utf-8"))
    pl = json.loads(pl_path.read_text(encoding="utf-8"))
    mcp = json.loads(mcp_path.read_text(encoding="utf-8"))

    assert mp.get("name") == "grozone-pcm", f"Unexpected marketplace name: {mp.get('name')!r}"
    assert "id" not in mp, "Deprecated 'id' field must not appear in marketplace.json"
    assert mp.get("owner", {}).get("name") == "Grozone-ATE"
    plugins = mp.get("plugins") or []
    assert len(plugins) == 1 and plugins[0].get("name") == "pcm", plugins
    assert plugins[0].get("source") == "./"

    assert pl.get("name") == "pcm"
    assert pl.get("version") == plugins[0].get("version") == mp.get("metadata", {}).get("version") == "1.0.0"

    pcm_srv = (mcp.get("mcpServers") or {}).get("pcm") or {}
    assert pcm_srv.get("type") == "http", f".mcp.json must declare type='http', got {pcm_srv}"
    assert pcm_srv.get("url") == "https://pcm.bookforge.vn/mcp", pcm_srv
    assert "headers" not in pcm_srv, ".mcp.json must not embed auth headers"
    assert not (ROOT / "docs" / "superpowers").exists(), "Internal docs/superpowers must not exist in public plugin repo"

    # 2. Skills & references
    for skill_name in EXPECTED_SKILLS:
        sfile = ROOT / "skills" / skill_name / "SKILL.md"
        assert sfile.is_file(), f"Missing skill: {sfile}"
        meta = _extract_frontmatter(sfile.read_text(encoding="utf-8"), sfile)
        assert meta.get("name") == skill_name, f"{sfile}: frontmatter name mismatch ({meta.get('name')!r})"
        assert len(meta.get("description") or "") >= 20, f"{sfile}: description too short"

    assert (ROOT / "skills" / "pcm-review-rubric" / "references" / "pcm-taxonomy.md").is_file()

    # 3. Commands
    for cmd_file in EXPECTED_COMMANDS:
        cfile = ROOT / "commands" / cmd_file
        assert cfile.is_file(), f"Missing command: {cfile}"
        text = cfile.read_text(encoding="utf-8")
        meta = _extract_frontmatter(text, cfile)
        assert len(meta.get("description") or "") >= 15, f"{cfile}: description too short"
        assert "$ARGUMENTS" in text, f"{cfile}: must reference $ARGUMENTS"

    # 4. Scan all repo text files for secret/path leakage and markdown files for tool drift
    _run_scanner_self_checks()
    leak_findings: list[str] = []
    documented_tools: set[str] = set()
    for text_file in _iter_repo_text_files(ROOT):
        rel_path = text_file.relative_to(ROOT).as_posix()
        content = text_file.read_text(encoding="utf-8")
        leak_findings.extend(scan_text_for_leaks(content, rel_path))
        if text_file.suffix.lower() == ".md":
            for match in re.finditer(r"`(pcm_[a-z0-9_]+)`", content):
                tool_ref = match.group(1)
                assert tool_ref in ALLOWED_MCP_TOOLS, f"{rel_path}: unknown MCP tool reference `{tool_ref}`"
                documented_tools.add(tool_ref)

    assert not leak_findings, "Leak findings detected:\n" + "\n".join(leak_findings)

    for m2_tool in EXPECTED_M2_WRITE_TOOLS:
        assert m2_tool in documented_tools, f"M2 write tool `{m2_tool}` must be documented in plugin markdown"

    # 5. M2 write safety invariants in user-facing skills, commands, and README
    rubric_text = (ROOT / "skills" / "pcm-review-rubric" / "SKILL.md").read_text(encoding="utf-8")
    assert "pcm_review_question" in rubric_text and "pcm_review_glossary" in rubric_text
    assert "stale_inspect_token" in rubric_text and "question.inspect_token" in rubric_text, (
        "pcm-review-rubric must specify 409 stale_inspect_token recovery via question.inspect_token"
    )
    assert "V2-*" in rubric_text and "TN2-" not in rubric_text
    assert "pcm_reveal_answer_key" in rubric_text, "pcm-review-rubric must require unblinding before write"
    assert "tối đa 1 câu" in rubric_text.lower() or "từng câu một" in rubric_text.lower(), (
        "pcm-review-rubric must forbid multi-card batch approval loops"
    )
    assert "forbidden_glossary_scope" in rubric_text

    review_cmd_text = (ROOT / "commands" / "review.md").read_text(encoding="utf-8")
    assert "pcm_review_question" in review_cmd_text and "pcm_review_glossary" in review_cmd_text
    assert "stale_inspect_token" in review_cmd_text
    assert "V2-*" in review_cmd_text and "TN2-" not in review_cmd_text

    qa_skill_text = (ROOT / "skills" / "pcm-qa-eval" / "SKILL.md").read_text(encoding="utf-8")
    qa_cmd_text = (ROOT / "commands" / "qa-eval.md").read_text(encoding="utf-8")
    for text, label in ((qa_skill_text, "skills/pcm-qa-eval/SKILL.md"), (qa_cmd_text, "commands/qa-eval.md")):
        assert "pcm_qa_manage_case_or_feedback" in text, f"{label}: missing pcm_qa_manage_case_or_feedback"
        assert "pcm_qa_trigger_eval_run" in text, f"{label}: missing pcm_qa_trigger_eval_run"
        assert "dry_run_job_id" in text, f"{label}: missing dry_run_job_id polling workflow"

    readme_text = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "v1.0.0" in readme_text and "pcm:write" in readme_text
    for err_code in ("stale_inspect_token", "eval_run_already_running", "forbidden_glossary_scope"):
        assert err_code in readme_text, f"README.md troubleshooting missing `{err_code}`"

    print("PLUGIN_CONTRACT_OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
