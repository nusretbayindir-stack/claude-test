#!/bin/bash
# Run Outreach Campaign with PSL Enforcement
# Usage: ./scripts/run_campaign.sh [--dry-run]

set -e

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"

echo "======================================================"
echo "  OUTREACH CAMPAIGN LAUNCHER"
echo "======================================================"
echo ""

# Check if context file exists
if [ ! -f "state/context/latest.context.json" ]; then
    echo "❌ Error: state/context/latest.context.json not found"
    echo "Please create context file with campaign details"
    exit 1
fi

# Display current context summary
echo "📋 Context Summary:"
echo "---"
CITY=$(cat state/context/latest.context.json | python3 -c "import sys, json; print(json.load(sys.stdin)['target']['city'])")
INDUSTRY=$(cat state/context/latest.context.json | python3 -c "import sys, json; print(json.load(sys.stdin)['target']['industry'])")
TARGET_COUNT=$(cat state/context/latest.context.json | python3 -c "import sys, json; print(json.load(sys.stdin)['target'].get('target_count', 20))")

echo "  City: $CITY"
echo "  Industry: $INDUSTRY"
echo "  Target Count: $TARGET_COUNT"
echo ""

# Check for dry-run flag
DRY_RUN_FLAG=""
if [ "$1" == "--dry-run" ]; then
    DRY_RUN_FLAG="--dry-run"
    echo "🔍 DRY RUN MODE - No messages will be sent"
    echo ""
fi

# Run orchestrator
echo "🚀 Starting campaign..."
echo ""

python3 tools/outreach_orchestrator.py $DRY_RUN_FLAG

# Check exit code
if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Campaign completed successfully!"
    echo ""
    echo "📊 View results in: state/context/outreach.context.json"
else
    echo ""
    echo "❌ Campaign failed. Check logs above for details."
    exit 1
fi
