from __future__ import annotations

import copy
import json
import os
import subprocess
from pathlib import Path

from validate_stack import (
    check_clone_script_syntax,
    validate_manifest,
    validate_plugin_manifests,
    validate_readme_parity,
    validate_skill_layout,
    validate_stack,
)

REPO_ROOT = Path(__file__).resolve().parent.parent
STACK_JSON = REPO_ROOT / "stack.json"
CLONE_SCRIPT = REPO_ROOT / "scripts" / "clone-stack.sh"


def _load_manifest() -> dict:
    return json.loads(STACK_JSON.read_text(encoding="utf-8"))


def _run_clone(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [str(CLONE_SCRIPT), *args],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )


def test_validate_stack_passes() -> None:
    assert validate_stack(REPO_ROOT) == []


def test_manifest_lifecycle_order() -> None:
    data = _load_manifest()
    names = [repo["name"] for repo in data["repos"]]
    assert names == [
        "symbolgraph-mcp",
        "pi-agent-ops",
        "orca-factory",
        "orca-chief-of-staff",
        "spec-kit-evidence",
        "test-audit",
        "agent-guardrails",
        "gh-batch-merge",
        "ciDash",
    ]


def test_validate_manifest_catches_bad_count() -> None:
    data = _load_manifest()
    data["repos"] = data["repos"][:-1]
    errors = validate_manifest(data)
    assert any("expected 9 repos" in err for err in errors)


def test_validate_manifest_catches_missing_key() -> None:
    data = _load_manifest()
    bad = copy.deepcopy(data)
    del bad["repos"][0]["stage"]
    errors = validate_manifest(bad)
    assert any("stage" in err for err in errors)


def test_validate_manifest_catches_duplicate_name_and_bad_url() -> None:
    data = _load_manifest()
    bad = copy.deepcopy(data)
    bad["repos"][1]["name"] = bad["repos"][0]["name"]
    bad["repos"][1]["url"] = "https://github.com/other/wrong"
    errors = validate_manifest(bad)
    assert any("duplicate repo name" in err for err in errors)
    assert any("url must start with" in err for err in errors)


def test_validate_manifest_catches_mismatched_url() -> None:
    data = _load_manifest()
    bad = copy.deepcopy(data)
    bad["repos"][0]["url"] = "https://github.com/jaxver/different-name"
    errors = validate_manifest(bad)
    assert any("url mismatch" in err for err in errors)


def test_validate_readme_parity_catches_drift() -> None:
    data = _load_manifest()
    errors = validate_readme_parity(data, "Only mentions symbolgraph-mcp without its URL.")
    assert any("https://github.com/jaxver/symbolgraph-mcp" in err for err in errors)
    assert any("gh-batch-merge" in err for err in errors)


def test_clone_script_is_executable_and_valid_posix_sh() -> None:
    assert os.access(CLONE_SCRIPT, os.X_OK)
    assert check_clone_script_syntax(CLONE_SCRIPT) == []


def test_clone_script_dry_run_all(tmp_path: Path) -> None:
    dest = tmp_path / "workspace"
    proc = _run_clone("--dir", str(dest), "--dry-run")
    assert proc.returncode == 0, proc.stderr
    assert not dest.exists()

    lines = proc.stdout.strip().splitlines()
    data = _load_manifest()
    assert len(lines) == 9
    for line, repo in zip(lines, data["repos"], strict=True):
        assert line == f'git clone {repo["url"]} "{dest}/{repo["name"]}"'


def test_clone_script_dry_run_only(tmp_path: Path) -> None:
    dest = tmp_path / "dir with spaces"
    proc = _run_clone("--dir", str(dest), "--only", "gh-batch-merge,symbolgraph-mcp", "--dry-run")
    assert proc.returncode == 0, proc.stderr
    assert not dest.exists()

    lines = proc.stdout.strip().splitlines()
    assert lines == [
        f'git clone https://github.com/jaxver/symbolgraph-mcp "{dest}/symbolgraph-mcp"',
        f'git clone https://github.com/jaxver/gh-batch-merge "{dest}/gh-batch-merge"',
    ]


def test_clone_script_submodules_dry_run() -> None:
    proc = _run_clone("--submodules", "--dry-run")
    assert proc.returncode == 0, proc.stderr
    lines = proc.stdout.strip().splitlines()
    data = _load_manifest()
    assert len(lines) == 9
    for line, repo in zip(lines, data["repos"], strict=True):
        assert line == f'git submodule add {repo["url"]} "{repo["name"]}"'


def test_clone_script_submodules_only_dry_run() -> None:
    proc = _run_clone("--submodules", "--only", "orca-factory", "--dry-run")
    assert proc.returncode == 0, proc.stderr
    assert proc.stdout.strip() == 'git submodule add https://github.com/jaxver/orca-factory "orca-factory"'


def test_clone_script_rejects_unknown_repo() -> None:
    proc = _run_clone("--only", "does-not-exist", "--dry-run")
    assert proc.returncode != 0
    assert "unknown repository" in proc.stderr


def test_license_files_have_expected_copyright() -> None:
    for rel in ("LICENSE", "LICENSES/MIT.txt"):
        text = (REPO_ROOT / rel).read_text(encoding="utf-8")
        assert "Copyright (c) 2026 jaxver" in text
    assert _load_manifest()["license"] == "MIT"


def test_plugin_manifests_pass() -> None:
    assert validate_plugin_manifests(REPO_ROOT, _load_manifest()) == []


def test_plugin_manifests_catch_parity_drift(tmp_path: Path) -> None:
    data = _load_manifest()
    (tmp_path / ".cursor-plugin").mkdir()
    (tmp_path / ".claude-plugin").mkdir()
    (tmp_path / ".cursor-plugin/plugin.json").write_text(
        json.dumps({"name": "wrong", "license": "Apache-2.0", "repository": "https://example.com/bad"}),
        encoding="utf-8",
    )
    (tmp_path / ".claude-plugin/plugin.json").write_text("{not-json", encoding="utf-8")
    (tmp_path / ".claude-plugin/marketplace.json").write_text(
        json.dumps({"name": data["name"], "owner": {"name": "jaxver"}, "plugins": [{"name": "x", "source": "./sub"}]}),
        encoding="utf-8",
    )
    errors = validate_plugin_manifests(tmp_path, data)
    assert any(".cursor-plugin/plugin.json name mismatch" in err for err in errors)
    assert any(".cursor-plugin/plugin.json license mismatch" in err for err in errors)
    assert any(".cursor-plugin/plugin.json repository mismatch" in err for err in errors)
    assert any("invalid JSON in .claude-plugin/plugin.json" in err for err in errors)
    assert any("source './'" in err for err in errors)


def test_skill_layout_passes() -> None:
    assert validate_skill_layout(REPO_ROOT, _load_manifest()) == []


def test_skill_layout_catches_missing_files_and_repo(tmp_path: Path) -> None:
    skill_dir = tmp_path / "skills/agentic-dev-stack"
    skill_dir.mkdir(parents=True)
    (skill_dir / "SKILL.md").write_text(
        "---\nname: wrong\ndescription:\n---\nOnly symbolgraph-mcp.\n",
        encoding="utf-8",
    )
    errors = validate_skill_layout(tmp_path, _load_manifest())
    assert any("worker.md" in err for err in errors)
    assert any("playbooks/verify-and-guard.md" in err for err in errors)
    assert any("frontmatter name" in err for err in errors)
    assert any("description must be non-empty" in err for err in errors)
    assert any("missing repo name: gh-batch-merge" in err for err in errors)
