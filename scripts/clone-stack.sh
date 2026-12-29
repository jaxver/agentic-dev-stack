#!/bin/sh
set -eu

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
MANIFEST="$SCRIPT_DIR/../stack.json"

target_dir="."
only=""
dry_run=0
submodules=0

usage() {
    cat <<'EOF'
Usage: clone-stack.sh [options]

Clone (or attach as git submodules) the repositories listed in stack.json.

Options:
  --dir <path>         Target parent directory (default: .)
  --only <r1,r2,...>   Comma-separated subset of repository names
  --submodules         Use 'git submodule add' instead of 'git clone'
  --dry-run            Print commands without modifying disk or git state
  -h, --help           Show this help text
EOF
}

while [ "$#" -gt 0 ]; do
    case "$1" in
        --dir)
            if [ "$#" -lt 2 ]; then
                printf 'error: --dir requires a value\n' >&2
                exit 2
            fi
            target_dir="$2"
            shift 2
            ;;
        --only)
            if [ "$#" -lt 2 ]; then
                printf 'error: --only requires a value\n' >&2
                exit 2
            fi
            only="$2"
            shift 2
            ;;
        --submodules)
            submodules=1
            shift
            ;;
        --dry-run)
            dry_run=1
            shift
            ;;
        -h|--help)
            usage
            exit 0
            ;;
        *)
            printf 'error: unknown option: %s\n' "$1" >&2
            usage >&2
            exit 2
            ;;
    esac
done

selection=$(python3 - "$MANIFEST" "$only" <<'PY'
import json
import sys

manifest_path, only_raw = sys.argv[1], sys.argv[2]
with open(manifest_path, encoding="utf-8") as fh:
    data = json.load(fh)

repos = sorted(data["repos"], key=lambda item: item["order"])
if only_raw.strip():
    requested = [part.strip() for part in only_raw.split(",") if part.strip()]
    if not requested:
        print("error: --only did not contain any repository names", file=sys.stderr)
        sys.exit(2)
    known = {repo["name"] for repo in repos}
    unknown = [name for name in requested if name not in known]
    if unknown:
        print(f"error: unknown repository name(s): {', '.join(unknown)}", file=sys.stderr)
        sys.exit(2)
    wanted = set(requested)
    repos = [repo for repo in repos if repo["name"] in wanted]

for repo in repos:
    print(f"{repo['name']}\t{repo['url']}")
PY
)

if [ -z "$selection" ]; then
    printf 'error: no repositories selected\n' >&2
    exit 2
fi

if [ "$dry_run" -eq 0 ] && [ "$submodules" -eq 0 ] && [ "$target_dir" != "." ]; then
    mkdir -p -- "$target_dir"
fi

tab=$(printf '\t')
printf '%s\n' "$selection" | while IFS="$tab" read -r name url; do
    if [ "$target_dir" = "." ]; then
        dest="$name"
    else
        dest="${target_dir%/}/$name"
    fi

    if [ "$submodules" -eq 1 ]; then
        if [ "$dry_run" -eq 1 ]; then
            printf 'git submodule add %s "%s"\n' "$url" "$dest"
        else
            git submodule add "$url" "$dest"
        fi
    else
        if [ "$dry_run" -eq 1 ]; then
            printf 'git clone %s "%s"\n' "$url" "$dest"
        elif [ -e "$dest" ]; then
            printf 'skip: %s already exists\n' "$dest"
        else
            git clone "$url" "$dest"
        fi
    fi
done
