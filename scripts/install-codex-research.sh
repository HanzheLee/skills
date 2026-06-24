#!/usr/bin/env bash
set -euo pipefail

# Install the research skill bucket into Codex's USER-scope skills directory
# (~/.agents/skills) via symlinks. Codex follows symlinks, see
# https://developers.openai.com/codex/skills
#
# Codex uses the SAME SKILL.md format as Claude Code, so the files are reused
# as-is. Two differences to know about:
#
#   1. Explicit invocation uses `$skill-name`, not `/skill-name`. The research
#      skills' prose calls to other skills (e.g. "/data-protocol-audit") still
#      work via implicit description matching, but to invoke one explicitly in
#      Codex, prefix it with `$`.
#
#   2. Dependency gap. The closed loop references Claude-Code-only shipped
#      skills that are NOT in Codex: /artifact-driven-tdd, /grilling,
#      /setup-skills, /teach, /to-prd, /domain-modeling. In a Codex-only
#      install the loop is partially broken; evidence-map, result-claim-audit,
#      and the other standalone audits still work on their own. To restore the
#      full loop, port those skills into ~/.agents/skills as well.
#
# The two user-invoked skills carry agents/openai.yaml with
# allow_implicit_invocation: false (the Codex equivalent of Claude Code's
# disable-model-invocation: true), so Codex will not auto-trigger them.

REPO="$(cd "$(dirname "$0")/.." && pwd)"
SRC="$REPO/skills/research"
DEST="$HOME/.agents/skills"

SKILLS=(
  research-decision-map
  research-output-profiles
  data-protocol-audit
  result-claim-audit
  notebook-audit
  evidence-map
  artifact-promotion-audit
)

if [ ! -d "$SRC" ]; then
  echo "error: research bucket not found at $SRC" >&2
  exit 1
fi

mkdir -p "$DEST"

for name in "${SKILLS[@]}"; do
  src="$SRC/$name"
  target="$DEST/$name"
  if [ ! -d "$src" ]; then
    echo "skip: $name not found at $src" >&2
    continue
  fi
  if [ -e "$target" ] && [ ! -L "$target" ]; then
    rm -rf "$target"
  fi
  ln -sfn "$src" "$target"
  echo "linked $name -> $src"
done

echo ""
echo "Done. Restart Codex, then run /skills (or type \$) to see them."
