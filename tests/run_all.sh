#!/bin/sh
# Full validation. Needs python3 with playwright and a Chromium, and node. No network needed.
set -e
cd "$(dirname "$0")/.."
python3 -I content/build.py                  # every code and SQL solution executed, every typed answer checked
node tests/engine.test.js                    # competency, assistance, retention and queue rules
node tests/mathcheck.test.js                 # grader for typed maths answers
python3 tests/runner_e2e.py | tail -1        # Python worker start-up, kill timer, fallback, failure handling
python3 tests/cloud_e2e.py | tail -1         # sign-in, database sync, outbox, second device, backup, tutor, SQL screen
python3 tests/degree_e2e.py | tail -1        # degree dashboard, maths answers, quizzes, practice assessments
python3 tests/pyodide_smoke.py | tail -2     # the real Python runtime grades every code solution
REAL=1 python3 tests/e2e.py | tail -1        # learner journey on the real Python runtime
REAL=1 python3 tests/journey.py | tail -12   # every subject start to finish, then the retention ladder
