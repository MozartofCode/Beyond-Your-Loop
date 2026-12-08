#!/bin/bash
# Run the skill evals cheaply: Haiku, one run per case, no baseline arm, report kept local.
#
#   tools/run_evals.sh                      # every case
#   tools/run_evals.sh bridge-typed-start   # one case (or several names)
#   MODEL=sonnet tools/run_evals.sh         # a stronger model for a final check
#
# Uses your own Claude login (Pro/Max usage, not API billing). Needs `claude` on PATH or CLAUDE_BIN set.
set -u
cd "$(dirname "$0")/.."
CLAUDE_BIN="${CLAUDE_BIN:-$(command -v claude || ls -d "$HOME/Library/Application Support/Claude/claude-code"/*/*/claude.app/Contents/MacOS/claude 2>/dev/null | tail -1)}"
MODEL="${MODEL:-haiku}"
OUT="evals/results/$(date +%Y%m%d-%H%M%S)"
mkdir -p "$OUT"
COMMON=(--model "$MODEL" --runs 1 --ablation none --no-publish --trust-plugin --scaffold --threshold 0)
CODE_TOOLS=(--allow-tools Bash Write WebSearch WebFetch)

cases=("$@")
if [ ${#cases[@]} -eq 0 ]; then
  for d in evals/*/prompt.md; do cases+=("$(basename "$(dirname "$d")")"); done
fi

for c in "${cases[@]}"; do
  if [ "$c" = "taste-map-no-code-execution" ]; then tools=(); else tools=("${CODE_TOOLS[@]}"); fi
  "$CLAUDE_BIN" plugin eval . --case "$c" "${COMMON[@]}" ${tools[@]+"${tools[@]}"} --json "$OUT/$c.json" > "$OUT/$c.log" 2>&1
  python3 - "$OUT/$c.json" <<'PY'
import json, sys
try:
    d = json.load(open(sys.argv[1]))
except Exception as e:
    print("ERROR  %s (%s)" % (sys.argv[1], e)); sys.exit()
for c in d["cases"]:
    r = c["arms"]["with"][0]
    bad = [g["name"] for g in r["graders"] if not g["passed"]]
    err = (r.get("error") or "")[:80]
    print("%s  %-32s %s %s" % ("PASS" if r["passed"] else "FAIL", c["name"], ", ".join(bad), err))
PY
  if grep -q "hit your .*limit" "$OUT/$c.log"; then echo "Usage limit reached; stopping."; break; fi
done
echo "Results in $OUT"
