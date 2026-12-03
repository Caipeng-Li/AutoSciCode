"""Run one cumulative SciCode step inside the grading container."""

import contextlib
import json
import os
from pathlib import Path
import sys
import traceback

sys.path.insert(0, "/vendor")
from scicode.parse.parse import process_hdf5_to_tuple


def grade(payload):
    namespace = {"__name__": "__candidate__"}
    try:
        targets = process_hdf5_to_tuple(payload["id"], len(payload["tests"]), "/targets.h5")
        exec(payload["dependencies"], namespace)
        tests = [compile(text, "<hidden_test>", "exec") for text in payload["tests"]]
    except Exception:
        return {"status": "resource_error", "passed": None, "error": traceback.format_exc()}

    passed_count = 0
    try:
        exec(compile(payload["code"], "<candidate>", "exec"), namespace)
        for test, target in zip(tests, targets, strict=True):
            namespace["target"] = target
            exec(test, namespace)
            passed_count += 1
    except BaseException:
        return {"status": "candidate_failure", "passed": False, "tests_passed": passed_count,
                "error": traceback.format_exc(limit=6)}
    return {"status": "passed", "passed": True, "tests_passed": passed_count}


if __name__ == "__main__":
    payload = json.loads(Path("/step/payload.json").read_text())
    with open(os.devnull, "w") as sink, contextlib.redirect_stdout(sink), contextlib.redirect_stderr(sink):
        result = grade(payload)
    print(json.dumps(result))
