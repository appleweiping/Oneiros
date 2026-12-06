#!/usr/bin/env bash
# Install Oneiros composable SKILL.md workflows into Claude Code, Codex, Antigravity, or Cursor.
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SKILLS_SRC="${REPO_ROOT}/skills"
TARGET_DIR="${1:-.claude/skills}"

mkdir -p "${TARGET_DIR}"
for skill_dir in "${SKILLS_SRC}"/*; do
  if [ -d "${skill_dir}" ] && [ -f "${skill_dir}/SKILL.md" ]; then
    name="$(basename "${skill_dir}")"
    ln -sfn "${skill_dir}" "${TARGET_DIR}/${name}"
    echo "Linked skill: ${TARGET_DIR}/${name} -> ${skill_dir}"
  fi
done

echo "Done. Optional MCP registration:"
echo "  claude mcp add oneiros -- python3 -m oneiros.cli mcp"
