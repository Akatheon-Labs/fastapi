# check.py WHAT : the runner check's assertions on what Turbo wrote (receipts) and answered (plan outputs).
# Every check first asserts that this release ran: its archive was downloaded and verified on this runner, so a
# fallback to the plain test command (which exits 0) cannot pass for Turbo.
import json, os, sys

VERSION = os.environ.get("TURBO_VERSION", "1.4.0-rc5")  # the staging check sets the release it runs
what = sys.argv[1]
assert os.path.isfile(os.path.join(os.environ["RUNNER_TEMP"], f"akatheon-turbo-{VERSION}", ".verified")), f"Turbo {VERSION} did not run"


def receipt():
    r = json.load(open(".akatheon-ci/receipt/receipt.json"))
    print(f"{what}: mode {r['mode']} | selected {r['selected']} of {r['known_tests']} | exit {r['exit']} | failed {len(r['failed'])}"
          f" | policy {r.get('policy')} | tests_removed {len(r.get('tests_removed', []))} | test_removal {r.get('test_removal')}"
          f" | ran_every_test {r.get('ran_every_test')}")
    return r


if what == "verified":  # a job whose command is no test runner (the secrets probe): the archive check above alone
    pass
elif what == "ran":  # any enforce or shadow job: a receipt, and no team rule block when no rule is set
    r = receipt()
    assert "policy" not in r, "a policy block without any rule set"
    assert r.get("tests_removed") == [], r.get("tests_removed")
elif what == "rules":  # always-run (two files, 3 + 14 test functions) and always-run-touching (a tutorial's tests)
    r = receipt()
    p = r["policy"]
    # more than 14 always-run tests: both files matched (one alone has at most 14), the comment line was left out
    assert p["always_run"] >= 15 and p["always_run_touching"] >= 1 and p["added"] >= p["always_run"] + 1, p
    assert r["selected"] >= p["added"] and r["exit"] == 0, r["selected"]
elif what in ("deleted", "deleted-fail"):  # a deleted test file: its tests leave the selection and are listed
    r = receipt()
    removed = r["tests_removed"]
    assert removed and all(t.startswith("tests/test_put_no_body.py::") for t in removed), removed
    assert r["selected"] >= 1 and r["exit"] == 0 and not r["failed"], (r["selected"], r["exit"], r["failed"])
    assert "policy" not in r, r.get("policy")
    assert r.get("test_removal") == ("fail" if what == "deleted-fail" else None), r.get("test_removal")
    print("removed:", ", ".join(removed))
elif what.startswith("plan-"):  # the plan's answers, read from the step's outputs
    o = {k: os.environ.get("P_" + k.upper().replace("-", "_"), "") for k in ("skip", "fits-one-job", "selected", "known", "jobs", "billed-minutes", "matrix", "basis")}
    print(what, {k: v for k, v in o.items() if k != "matrix"}, "matrix", o["matrix"])
    assert o["basis"] and o["jobs"].isdigit() and o["billed-minutes"].isdigit() and int(o["billed-minutes"]) >= 1, o
    n = len(json.loads(o["matrix"])["include"])
    jobs = int(o["jobs"])
    if what == "plan-skip":
        assert o["skip"] == "true" and jobs == 0 and o["selected"] == "0", o
    elif what == "plan-one":
        assert o["skip"] == "false" and jobs == 1 == n and o["fits-one-job"] == "true", o
    elif what == "plan-every":
        assert o["skip"] == "false" and jobs == n > 1, o  # N shards: the selection does not fit one job
    elif what == "plan-codeowners":  # a CODEOWNERS change: every test (full-suite-on's default)
        assert o["skip"] == "false" and o["selected"] == o["known"] and int(o["known"]) > 5000 and jobs == n, o
    else:
        sys.exit(f"unknown plan check {what}")
else:
    sys.exit(f"unknown check {what}")
print(what, "OK")
