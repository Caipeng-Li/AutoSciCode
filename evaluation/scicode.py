"""Run a versioned, cumulative first-answer baseline on SciCode-Verified."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import time
from urllib.error import HTTPError
from urllib.request import ProxyHandler, Request, build_opener
import uuid

ROOT = Path(__file__).resolve().parents[1]
SCICODE_REFERENCE = ROOT / "references" / "scicode"
EVALUATION = Path(__file__).resolve().parent
CODE_BLOCK = re.compile(r"^```(?:python3?|py)?[ \t]*\r?\n(.*?)^```[ \t]*$", re.IGNORECASE | re.MULTILINE | re.DOTALL)


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def load_release(version):
    folder = SCICODE_REFERENCE / "data" / "verified" / version
    manifest = json.loads((folder / "manifest.json").read_text())
    paths = [folder / "problems_test.jsonl", folder / "test_data_cleaned.h5"]
    hashes = {}
    for path, key in zip(paths, ("problems_test_jsonl_md5", "h5_md5"), strict=True):
        with path.open("rb") as input_file:
            digest = hashlib.file_digest(input_file, "md5").hexdigest()
        if digest != manifest[key]:
            raise ValueError(f"{path} does not match the release manifest")
        hashes[path.name] = digest
    problems = {
        str(problem["problem_id"]): problem
        for problem in (json.loads(line) for line in paths[0].read_text().splitlines() if line.strip())
    }
    return problems, paths[1], hashes


def make_prompt(problem, step, previous, background):
    parts = [
        "Implement the current scientific Python function using the requested signature. "
        "Return only Python code. Previous implementations are already available. "
        "Use the specified scientific conventions and return values.",
        "Main problem:\n" + problem["problem_description_main"],
        "Available dependencies:\n" + problem["required_dependencies"],
    ]
    if background and problem.get("problem_background_main"):
        parts.append("Main problem background:\n" + problem["problem_background_main"])
    for old_step, code in previous:
        parts.append("Previous subproblem:\n" + old_step["step_description_prompt"] + "\n" + code)
    parts.append("Current subproblem:\n" + step["step_description_prompt"])
    if background and step.get("step_background"):
        parts.append("Scientific background:\n" + step["step_background"])
    parts.extend([step["function_header"], step["return_line"]])
    return "\n\n".join(parts)


def request_answer(body, endpoint, key, timeout, log):
    request = Request(
        endpoint, data=json.dumps(body).encode(),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
    )
    opener = build_opener(ProxyHandler({}))
    content, returned_model, finish_reason = [], None, None
    started = time.monotonic()
    with opener.open(request, timeout=timeout) as response, log.open("w", encoding="utf-8") as events:
        for raw_line in response:
            if time.monotonic() - started > timeout:
                raise TimeoutError("Model stream exceeded the request budget")
            if not raw_line.startswith(b"data:"):
                continue
            data = raw_line[5:].strip()
            if data == b"[DONE]":
                break
            event = json.loads(data)
            events.write(json.dumps(event, ensure_ascii=False) + "\n")
            if event.get("error"):
                raise ValueError("Provider reported a streamed error")
            returned_model = event.get("model") or returned_model
            for choice in event.get("choices", []):
                if choice.get("index", 0) == 0:
                    content.append(choice.get("delta", {}).get("content") or "")
                    finish_reason = choice.get("finish_reason") or finish_reason
    if not finish_reason:
        raise ValueError("Stream ended without a finish reason")
    return {
        "content": "".join(content), "model": returned_model,
        "finish_reason": finish_reason, "seconds": round(time.monotonic() - started, 3),
    }


def grade_step(args, step, problem, code, targets):
    name = "autoscicode-" + uuid.uuid4().hex[:16]
    with tempfile.TemporaryDirectory(dir=args.out, prefix="grade-") as temp:
        folder = Path(temp)
        folder.chmod(0o755)
        write(folder / "payload.json", {
            "id": step["step_number"], "tests": step["test_cases"],
            "dependencies": problem["required_dependencies"], "code": code,
        })
        command = [
            "docker", "run", "--rm", "--pull=never", "--name", name, "--network=none",
            "--read-only", "--user", "65534:65534", "--cap-drop=ALL",
            "--security-opt=no-new-privileges", "--pids-limit=128", "--cpus=1", "--memory=2g",
            "--tmpfs", "/tmp:rw,nosuid,nodev,noexec,size=128m", "--log-driver=none",
            "--env", "OPENBLAS_NUM_THREADS=1", "--env", "OMP_NUM_THREADS=1",
            "--env", "MPLCONFIGDIR=/tmp/matplotlib", "--env", "PYTHONDONTWRITEBYTECODE=1",
            "--mount", f"type=bind,src={folder},dst=/step,readonly",
            "--mount", f"type=bind,src={SCICODE_REFERENCE / 'upstream'},dst=/vendor,readonly",
            "--mount", f"type=bind,src={EVALUATION / 'grade_step.py'},dst=/grade_step.py,readonly",
            "--mount", f"type=bind,src={targets},dst=/targets.h5,readonly",
            "--entrypoint", "python", args.image, "/grade_step.py",
        ]
        try:
            result = subprocess.run(command, text=True, capture_output=True, timeout=args.grade_timeout)
        except subprocess.TimeoutExpired:
            subprocess.run(["docker", "rm", "-f", name], capture_output=True, timeout=15, check=False)
            return {"status": "grade_timeout", "passed": None}
        except OSError as error:
            return {"status": "runner_error", "passed": None, "error": str(error)}
    try:
        verdict = json.loads(result.stdout)
    except ValueError:
        return {"status": "runner_error", "passed": None, "exit_code": result.returncode,
                "error": result.stderr[-4000:]}
    return verdict


def run_problem(args, problem, targets, endpoint, key):
    pid = str(problem["problem_id"])
    folder = args.out / pid
    folder.mkdir()
    previous, results = [], []
    for step in problem["sub_steps"]:
        sid = step["step_number"]
        case = folder / sid
        case.mkdir()
        if previous is None:
            verdict = {"status": "missing_previous_answer", "passed": None}
        else:
            body = {
                "model": args.model, "stream": True, "temperature": 0.0,
                "messages": [{"role": "user", "content": make_prompt(problem, step, previous, args.background)}],
            }
            if args.disable_thinking:
                body["thinking"] = {"type": "disabled"}
            write(case / "request.json", body)
            try:
                answer = request_answer(body, endpoint, key, args.request_timeout, case / "events.jsonl")
            except (OSError, ValueError) as error:
                message = f"HTTP {error.code}" if isinstance(error, HTTPError) else str(error)
                verdict = {"status": "api_error", "passed": None, "error": message.replace(key, "[redacted]") if key else message}
                previous = None
            else:
                write(case / "response.json", answer)
                match = CODE_BLOCK.search(answer["content"])
                code = (match.group(1) if match else answer["content"]).strip()
                (case / "answer.py").write_text(code + "\n", encoding="utf-8")
                previous.append((step, code))
                cumulative_code = "\n\n".join(old_code for _, old_code in previous)
                verdict = grade_step(args, step, problem, cumulative_code, targets)
        verdict.update(id=sid, tests_total=len(step["test_cases"]))
        write(case / "grade.json", verdict)
        results.append(verdict)
        print(f"{sid}: {verdict['status']}", flush=True)
    any_unresolved = any(step["passed"] is None for step in results)
    return {"problem_id": pid, "passed": None if any_unresolved else all(step["passed"] for step in results),
            "steps": results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", choices=("v2", "v2.2"), default="v2")
    parser.add_argument("--problem", nargs="+", default=["5", "8", "9", "18"])
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--image", default="autoscicode:cpu")
    parser.add_argument("--model", default=os.environ.get("OPENAI_MODEL"))
    parser.add_argument("--background", action=argparse.BooleanOptionalAction, default=True)
    parser.add_argument("--disable-thinking", action="store_true")
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--grade-timeout", type=int, default=180)
    parser.add_argument("--request-timeout", type=int, default=150)
    args = parser.parse_args()
    if min(args.workers, args.grade_timeout, args.request_timeout) < 1:
        parser.error("Worker count and timeouts must be positive.")
    endpoint = os.environ.get("OPENAI_BASE_URL")
    key = os.environ.get("OPENAI_API_KEY", "")
    if not endpoint or not args.model:
        parser.error("Load the local .env, or provide OPENAI_BASE_URL and a model explicitly.")
    endpoint = endpoint.rstrip("/") + "/chat/completions"
    problems, targets, hashes = load_release(args.version)
    selected = [problems[pid] for pid in dict.fromkeys(args.problem) if pid in problems]
    if len(selected) != len(set(args.problem)) or any(
        not step["test_cases"] for problem in selected for step in problem["sub_steps"]
    ):
        parser.error("Select existing problem IDs with executable tests on every subproblem.")
    try:
        image = subprocess.check_output(["docker", "image", "inspect", "--format", "{{.Id}}", args.image], text=True).strip()
    except (OSError, subprocess.CalledProcessError):
        parser.error("The CPU grading image is unavailable. Build it or pass an existing --image.")
    args.out = args.out.resolve()
    args.out.mkdir(parents=True, exist_ok=False)
    write(args.out / "run.json", {
        "protocol": "verified_cumulative_first_answer_single_environment", "dataset_version": args.version,
        "data_md5": hashes, "model": args.model, "background": args.background, "temperature": 0,
        "disable_thinking": args.disable_thinking, "image": args.image, "image_id": image,
        "grade_timeout": args.grade_timeout, "request_timeout": args.request_timeout,
        "problems": [str(problem["problem_id"]) for problem in selected],
    })
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        jobs = [pool.submit(run_problem, args, problem, targets, endpoint, key) for problem in selected]
        results = [job.result() for job in jobs]
    steps = [step for problem in results for step in problem["steps"]]
    summary = {
        "subproblems": {"passed": sum(step["passed"] is True for step in steps), "planned": len(steps),
                        "unresolved": sum(step["passed"] is None for step in steps)},
        "main_problems": {"passed": sum(problem["passed"] is True for problem in results), "planned": len(results),
                          "unresolved": sum(problem["passed"] is None for problem in results)},
    }
    write(args.out / "summary.json", {**summary, "problems": results})
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    main()
