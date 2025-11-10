#!/bin/bash
# Validate PSL Copy Before Campaign
# Usage: ./scripts/validate_psl.sh <point> <story> <lesson>

set -e

if [ $# -lt 3 ]; then
    echo "Usage: $0 <point> <story> <lesson>"
    echo ""
    echo "Example:"
    echo "  $0 \\"
    echo "    'Reduce costs by 40% in 90 days' \\"
    echo "    'Companies in Istanbul saved €200K annually' \\"
    echo "    'Would you like the one-page proposal?'"
    exit 1
fi

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"

POINT="$1"
STORY="$2"
LESSON="$3"

echo "======================================================"
echo "  PSL VALIDATION"
echo "======================================================"
echo ""

# Load context for personalization check
CONTEXT_JSON=$(cat state/context/latest.context.json)

# Generate PSL
echo "📝 Generating PSL..."
PSL_OUTPUT=$(python3 tools/psl_generator.py \
    --point "$POINT" \
    --story "$STORY" \
    --lesson "$LESSON" \
    --tone email \
    --lang en \
    --context "$CONTEXT_JSON" \
    --variants)

echo "$PSL_OUTPUT" > /tmp/psl_output.json

# Extract key metrics
PSL_SCORE=$(echo "$PSL_OUTPUT" | python3 -c "import sys, json; print(json.load(sys.stdin)['psl_score'])")
WORD_COUNT=$(echo "$PSL_OUTPUT" | python3 -c "import sys, json; print(json.load(sys.stdin)['word_count'])")
ERRORS=$(echo "$PSL_OUTPUT" | python3 -c "import sys, json; errors=json.load(sys.stdin).get('validation_errors',[]); print(len(errors))")

echo "✓ PSL Score: $PSL_SCORE"
echo "✓ Word Count: $WORD_COUNT"
echo ""

# Check for validation errors
if [ "$ERRORS" != "0" ]; then
    echo "❌ Validation Errors:"
    echo "$PSL_OUTPUT" | python3 -c "import sys, json; [print(f'  - {e}') for e in json.load(sys.stdin).get('validation_errors',[])]"
    echo ""
    exit 1
fi

# Run guardrails
echo "🛡️  Validating guardrails..."
GUARDRAIL_RESULT=$(python3 tools/guardrails.py \
    --psl /tmp/psl_output.json \
    --context state/context/latest.context.json)

PASSED=$(echo "$GUARDRAIL_RESULT" | python3 -c "import sys, json; print(json.load(sys.stdin)['passed'])")

if [ "$PASSED" == "True" ]; then
    echo "✅ All guardrails passed!"
    echo ""
    echo "📊 Full Results:"
    echo "$PSL_OUTPUT" | python3 -m json.tool
else
    echo "❌ Guardrail failures:"
    echo "$GUARDRAIL_RESULT" | python3 -c "import sys, json; [print(f'  - {v}') for v in json.load(sys.stdin).get('violations',[])]"
    echo ""
    exit 1
fi
