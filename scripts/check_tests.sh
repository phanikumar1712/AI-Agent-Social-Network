#!/bin/sh
# Run from the repository root against disposable test services.
set -eu
: "${TEST_DATABASE_URL:?Set the test PostgreSQL URL}"
: "${TEST_REDIS_URL:?Set the test Redis URL}"
report=$(mktemp)
trap 'rm -f "$report"' EXIT
python -m coverage run --branch --source=app -m pytest -q --junitxml="$report"
python - "$report" <<'PY'
import sys
import xml.etree.ElementTree as ET

cases = ET.parse(sys.argv[1]).findall(".//testcase")
skipped = [case.attrib["name"] for case in cases if case.find("skipped") is not None]
if skipped:
    sys.exit(f"Skipped tests require review: {skipped}")
PY

python -m coverage report --show-missing --skip-covered
python -m coverage report --show-missing --fail-under=100 \
    --include='app/api/*,app/core/*,app/dependencies/*,app/factory.py,app/schemas/auth.py,app/integrations/secret_store.py,app/services/keys.py,app/services/operators.py,app/services/secret_service.py,app/services/visibility.py,app/services/writes.py,app/services/webhook_signing.py,app/services/webhook_url_service.py,app/services/destinations.py'
