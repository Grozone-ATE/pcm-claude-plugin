"""Zero-dependency CI contract validator for Grozone-ATE/pcm-claude-plugin."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

ALLOWED_M1_MCP_TOOLS = frozenset(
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
    }
)

EXPECTED_SKILLS = ("pcm-review-rubric", "pcm-blind-audit", "pcm-analytics", "pcm-qa-eval")
EXPECTED_COMMANDS = ("stats.md", "review.md", "random-check.md", "verify-math.md", "qa-eval.md")

SECRET_PATTERNS = (
    re.compile(r"pcm_pat_[A-Za-z0-9_-]{12,}"),
    re.compile(r"PCM_SYNC_TOKEN\s*=\s*[A-Za-z0-9_-]{8,}"),
    re.compile(r"PCM_MCP_SIGNING_SECRET\s*=\s*[A-Za-z0-9_-]{8,}"),
    re.compile(r"AdminBF@|BookForge@"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
)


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
    assert pl.get("version") == plugins[0].get("version") == mp.get("metadata", {}).get("version") == "0.1.0"

    pcm_srv = (mcp.get("mcpServers") or {}).get("pcm") or {}
    assert pcm_srv.get("type") == "http", f".mcp.json must declare type='http', got {pcm_srv}"
    assert pcm_srv.get("url") == "https://pcm.bookforge.vn/mcp", pcm_srv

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

    # 4. Scan all markdown & text files for tool drift and secret leakage
    for md in ROOT.rglob("*.md"):
        content = md.read_text(encoding="utf-8")
        for pat in SECRET_PATTERNS:
            assert not pat.search(content), f"Secret-like pattern found in {md}"
        for match in re.finditer(r"`(pcm_[a-z0-9_]+)`", content):
            tool_ref = match.group(1)
            assert tool_ref in ALLOWED_M1_MCP_TOOLS, f"{md}: unknown or non-M1 tool reference `{tool_ref}`"

    print("PLUGIN_CONTRACT_OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
