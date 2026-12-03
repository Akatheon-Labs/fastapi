#!/bin/bash
# change.sh SCENARIO : the change each pipeline of the 1.4.0-rc1 runner check applies, the same in every job
set -euo pipefail
case $1 in
  skip) echo "A README line (the docs-only case)." >> README.md ;;
  one) git fetch -q --depth 2 origin akatheon-demo/scoped-change && git diff FETCH_HEAD~1 FETCH_HEAD | git apply ;;
  every) sed -i 's/    assert dependant.call is not None, "dependant.call must be a function"/    assert dependant.call is not None, "dependant.call must be a function (checked)"/' fastapi/routing.py ;;
  tiny) sed -i 's/        content = f"notification for {email}: {message}"/        content = "notification for " + f"{email}: {message}"/' docs_src/background_tasks/tutorial001.py ;;
  envbug) printf 'APP_NAME="ChimichangApp"\nITEMS_PER_USER=7\n' > .env && git add -f .env ;;
  *) echo "unknown scenario $1" >&2; exit 2 ;;
esac
git diff --stat HEAD | tail -1
