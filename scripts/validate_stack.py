"""Validate stack.json schema, plugin manifests, skill layout, README parity, and clone-stack.sh syntax."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

REQUIRED_TOP_KEYS = ("name", "description", "owner", "license", "repos")
REQUIRED_REPO_KEYS = (
    "order",
    "name",
    "stage",
    "language",
    "license",
    "url",
    "summary",
    "install",
    "entry",
)
EXPECTED_REPO_COUNT = 9
EXPECTED_OWNER = "jaxver"
URL_PREFIX = f"https://github.com/{EXPECTED_OWNER}/"
NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]*$")
PLUGIN_MANIFEST_PATHS = (
    Path(".cursor-plugin/plugin.json"),
    Path(".claude-plugin/plugin.json"),
)
MARKETPLACE_MANIFEST_PATH = Path(".claude-plugin/marketplace.json")
SKILL_DIR = Path("skills/agentic-dev-stack")
REQUIRED_SKILL_FILES = (
    Path("SKILL.md"),
    Path("worker.md"),
    Path("playbooks/verify-and-guard.md"),
    Path("playbooks/parallel-fleet.md"),
    Path("playbooks/batch-and-land.md"),
)


def validate_manifest(data: Any) -> list[str]:
    """Validate the parsed stack.json payload and return a list of errors."""
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["stack.json root must be a JSON object"]

    for key in REQUIRED_TOP_KEYS:
        if key not in data or not data[key]:
            errors.append(f"missing or empty top-level key: {key}")

    if data.get("owner") != EXPECTED_OWNER:
        errors.append(f"owner must be '{EXPECTED_OWNER}', got {data.get('owner')!r}")

    repos = data.get("repos")
    if not isinstance(repos, list):
        errors.append("repos must be a JSON array")
        return errors

    if len(repos) != EXPECTED_REPO_COUNT:
        errors.append(f"expected {EXPECTED_REPO_COUNT} repos, got {len(repos)}")

    seen_names: set[str] = set()
    seen_urls: set[str] = set()
    seen_stages: set[str] = set()
    expected_orders = list(range(1, len(repos) + 1))
    actual_orders: list[Any] = []

    for idx, entry in enumerate(repos, start=1):
        if not isinstance(entry, dict):
            errors.append(f"repo #{idx} must be a JSON object")
            continue

        for key in REQUIRED_REPO_KEYS:
            value = entry.get(key)
            if key == "order":
                if not isinstance(value, int) or isinstance(value, bool):
                    errors.append(f"repo #{idx} key 'order' must be an integer")
            elif not isinstance(value, str) or not value.strip():
                errors.append(f"repo #{idx} missing or empty string key: {key}")

        actual_orders.append(entry.get("order"))
        name = entry.get("name")
        url = entry.get("url")
        stage = entry.get("stage")

        if isinstance(name, str) and name:
            if not NAME_RE.match(name):
                errors.append(f"invalid repo name: {name!r}")
            if name in seen_names:
                errors.append(f"duplicate repo name: {name}")
            seen_names.add(name)

        if isinstance(url, str) and url:
            expected_url = f"{URL_PREFIX}{name}" if isinstance(name, str) else ""
            if not url.startswith(URL_PREFIX):
                errors.append(f"url must start with {URL_PREFIX}: {url!r}")
            elif expected_url and url != expected_url:
                errors.append(f"url mismatch for {name}: expected {expected_url}, got {url}")
            if url in seen_urls:
                errors.append(f"duplicate repo url: {url}")
            seen_urls.add(url)

        if isinstance(stage, str) and stage:
            if stage in seen_stages:
                errors.append(f"duplicate stage: {stage}")
            seen_stages.add(stage)

    if actual_orders != expected_orders:
        errors.append(f"repo orders must be sequential {expected_orders}, got {actual_orders}")

    return errors


def validate_readme_parity(data: dict[str, Any], readme_text: str) -> list[str]:
    """Ensure every repo name and URL from stack.json appears in README.md."""
    errors: list[str] = []
    repos = data.get("repos", [])
    if not isinstance(repos, list):
        return ["cannot verify README parity: repos is not a list"]

    for entry in repos:
        if not isinstance(entry, dict):
            continue
        name = entry.get("name")
        url = entry.get("url")
        if isinstance(name, str) and name not in readme_text:
            errors.append(f"README.md is missing repo name: {name}")
        if isinstance(url, str) and url not in readme_text:
            errors.append(f"README.md is missing repo url: {url}")
    return errors


def validate_plugin_manifests(repo_root: Path, stack_data: dict[str, Any]) -> list[str]:
    """Validate Cursor and Claude plugin/marketplace manifests against stack.json."""
    errors: list[str] = []
    expected_name = stack_data.get("name")
    expected_license = stack_data.get("license")
    expected_owner = stack_data.get("owner")
    expected_repo_url = f"https://github.com/{expected_owner}/{expected_name}"

    for rel in PLUGIN_MANIFEST_PATHS:
        path = repo_root / rel
        if not path.is_file():
            errors.append(f"missing plugin manifest: {rel}")
            continue
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"invalid JSON in {rel}: {exc}")
            continue
        if not isinstance(payload, dict):
            errors.append(f"{rel} root must be a JSON object")
            continue
        if payload.get("name") != expected_name:
            errors.append(f"{rel} name mismatch: expected {expected_name!r}, got {payload.get('name')!r}")
        if payload.get("license") != expected_license:
            errors.append(f"{rel} license mismatch: expected {expected_license!r}, got {payload.get('license')!r}")
        if payload.get("repository") != expected_repo_url:
            errors.append(
                f"{rel} repository mismatch: expected {expected_repo_url!r}, got {payload.get('repository')!r}"
            )

    mkt_path = repo_root / MARKETPLACE_MANIFEST_PATH
    if not mkt_path.is_file():
        errors.append(f"missing marketplace manifest: {MARKETPLACE_MANIFEST_PATH}")
        return errors
    try:
        mkt = json.loads(mkt_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"invalid JSON in {MARKETPLACE_MANIFEST_PATH}: {exc}")
        return errors
    if not isinstance(mkt, dict):
        errors.append(f"{MARKETPLACE_MANIFEST_PATH} root must be a JSON object")
        return errors
    if mkt.get("name") != expected_name:
        errors.append(
            f"{MARKETPLACE_MANIFEST_PATH} name mismatch: expected {expected_name!r}, got {mkt.get('name')!r}"
        )
    owner = mkt.get("owner")
    if not isinstance(owner, dict) or owner.get("name") != expected_owner:
        errors.append(
            f"{MARKETPLACE_MANIFEST_PATH} owner.name mismatch: expected {expected_owner!r}, got {owner!r}"
        )
    plugins = mkt.get("plugins")
    if not isinstance(plugins, list) or not plugins:
        errors.append(f"{MARKETPLACE_MANIFEST_PATH} plugins must be a non-empty list")
    else:
        matching = [
            p
            for p in plugins
            if isinstance(p, dict) and p.get("name") == expected_name and p.get("source") == "./"
        ]
        if not matching:
            errors.append(
                f"{MARKETPLACE_MANIFEST_PATH} must contain plugin {expected_name!r} with source './'"
            )
    return errors


def _parse_frontmatter(text: str) -> dict[str, str] | None:
    """Parse simple key: value YAML frontmatter from a Markdown file."""
    lines = text.splitlines()
    if len(lines) < 3 or lines[0].strip() != "---":
        return None
    fields: dict[str, str] = {}
    for line in lines[1:]:
        if line.strip() == "---":
            return fields
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        fields[key.strip()] = value.strip()
    return None


def validate_skill_layout(repo_root: Path, stack_data: dict[str, Any]) -> list[str]:
    """Validate router skill frontmatter, required companion files, and repo coverage."""
    errors: list[str] = []
    skill_root = repo_root / SKILL_DIR
    for rel in REQUIRED_SKILL_FILES:
        path = skill_root / rel
        if not path.is_file():
            errors.append(f"missing skill file: {SKILL_DIR / rel}")

    skill_md = skill_root / "SKILL.md"
    if not skill_md.is_file():
        return errors

    text = skill_md.read_text(encoding="utf-8")
    frontmatter = _parse_frontmatter(text)
    if frontmatter is None:
        errors.append(f"{SKILL_DIR / 'SKILL.md'} is missing valid YAML frontmatter")
    else:
        expected_name = stack_data.get("name")
        if frontmatter.get("name") != expected_name:
            errors.append(
                f"{SKILL_DIR / 'SKILL.md'} frontmatter name must be {expected_name!r}, "
                f"got {frontmatter.get('name')!r}"
            )
        if not frontmatter.get("description"):
            errors.append(f"{SKILL_DIR / 'SKILL.md'} frontmatter description must be non-empty")

    repos = stack_data.get("repos", [])
    if isinstance(repos, list):
        for entry in repos:
            if not isinstance(entry, dict):
                continue
            name = entry.get("name")
            if isinstance(name, str) and name not in text:
                errors.append(f"{SKILL_DIR / 'SKILL.md'} is missing repo name: {name}")
    return errors


def check_clone_script_syntax(script_path: Path) -> list[str]:
    """Run `sh -n` on scripts/clone-stack.sh."""
    proc = subprocess.run(
        ["sh", "-n", str(script_path)],
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout).strip()
        return [f"sh -n failed for {script_path}: {detail}"]
    return []


def validate_stack(root: Path | None = None) -> list[str]:
    """Run all stack validations against the repository root."""
    repo_root = root if root is not None else Path(__file__).resolve().parent.parent
    manifest_path = repo_root / "stack.json"
    readme_path = repo_root / "README.md"
    script_path = repo_root / "scripts" / "clone-stack.sh"

    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
    except OSError as exc:
        return [f"failed to read {manifest_path}: {exc}"]
    except json.JSONDecodeError as exc:
        return [f"invalid JSON in {manifest_path}: {exc}"]

    errors = validate_manifest(data)
    if not readme_path.is_file():
        errors.append(f"missing README.md at {readme_path}")
    elif isinstance(data, dict):
        errors.extend(validate_readme_parity(data, readme_path.read_text(encoding="utf-8")))

    if isinstance(data, dict):
        errors.extend(validate_plugin_manifests(repo_root, data))
        errors.extend(validate_skill_layout(repo_root, data))

    if not script_path.is_file():
        errors.append(f"missing script at {script_path}")
    else:
        errors.extend(check_clone_script_syntax(script_path))

    return errors


def main() -> int:
    errors = validate_stack()
    if errors:
        for error in errors:
            print(f"FAIL: {error}", file=sys.stderr)
        return 1
    print("OK: stack.json, plugin manifests, skill layout, README.md parity, and clone-stack.sh syntax are valid.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
