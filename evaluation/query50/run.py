"""Run or replay the query-conditioned two-problem baseline. No API calls by default."""

import argparse
import ast
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import csv
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import time
from urllib.error import HTTPError

from grade import assess, make_prompt, parse_review, run_public, validate_hidden

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REPORT = ROOT / "experiments/2026-12-14-query50"
sys.path.insert(0, str(HERE.parent))
from scicode import request_answer

MODEL = "deepseek-v4-flash"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    tmp = path.with_suffix(".tmp")
    tmp.write_text(raw, encoding="utf-8")
    tmp.replace(path)


def parse(response):
    if response["finish_reason"] != "stop":
        raise ValueError("未完整交付，终止原因 " + response["finish_reason"])
    s = response["content"].strip().removeprefix("\ufeff")
    fence = re.fullmatch(r"```(?:json|python)?\s*(.*?)\s*```", s, re.S | re.I)
    if fence:
        s = fence[1]
    try:
        obj = json.loads(s)
    except ValueError:
        try:
            obj = ast.literal_eval(s)
        except (ValueError, SyntaxError, TypeError) as e:
            raise ValueError("无法解析为 JSON，注意代码字符串中的换行、引号和反斜杠转义") from e
    if not isinstance(obj, dict):
        raise ValueError("预期 JSON 对象")
    return json.loads(json.dumps(obj, allow_nan=False))


def call(path, system, user, cap, temperature=0):
    body = dict(
        model=MODEL,
        stream=True,
        temperature=temperature,
        max_tokens=cap,
        thinking={"type": "disabled"},
        response_format={"type": "json_object"},
        messages=[dict(role="system", content=system), dict(role="user", content=user)],
    )
    req, resp = path / "request.json", path / "response.json"
    if req.exists() and read(req) != body:
        raise RuntimeError(f"Cannot overwrite a different request at {req}")
    if resp.exists():
        return read(resp)
    write(req, body)
    endpoint = os.environ["OPENAI_BASE_URL"].rstrip("/") + "/chat/completions"
    key = os.environ["OPENAI_API_KEY"]
    for attempt in range(4):
        try:
            with tempfile.TemporaryDirectory() as temp:
                log = Path(temp) / "events.jsonl"
                answer = request_answer(body, endpoint, key, 200, log)
                usage = None
                for line in log.read_text().splitlines()[-12:]:
                    usage = json.loads(line).get("usage") or usage
                answer.update(usage=usage)
            write(resp, answer)
            return answer
        except (OSError, ValueError) as exc:
            # Do not put gateway strings, request URLs or credentials into artifacts.
            code = exc.code if isinstance(exc, HTTPError) else type(exc).__name__
            with (path / "network.log").open("a") as stream:
                print(int(time.time()), code, file=stream)
            print("network error", path.relative_to(ROOT), code, flush=True)
            if attempt == 3 or code in (400, 401, 403, 404):
                raise RuntimeError(f"Gateway error {code}") from None
            time.sleep(4 * (2**attempt))


SYSTEM = """你是科学编程题作者。请按用户需求一次交付两道不同的 SciCode 风格科研编程题，均需考查指定知识。设计不同的科学应用或最终求解目标，只改数字、故事或变量名不够。每题写清假设、输入范围、单位、约定和返回格式，确保答案唯一、规模小且可计算。严格遵守用户对知识提示的要求。求解者只看主问题和两段函数提示，不看参考代码及测试。
每题拆为两个真正有计算依赖的步骤。prepare(data) 计算有科学意义的中间量；solve(data) 必须实际调用前者完成主问题，直接返回需要考核的科学目标量，避免附加无关结果。两个函数各接收一个字典，使用 Python 标准库或 NumPy、SciPy，按顺序载入，显式导入。禁止访问文件或网络。输入与返回值必须是可 JSON 序列化的有限数、列表、字符串或字典等，复数用实虚对表示，输出避免不唯一的排序、符号、极端数值或舍入歧义。每步提供一个实际样例输入和两个不同的正式测试输入，均为直接传入函数的完整字典。覆盖常见科学误用，整题测试也要能辨别错误。系统会运行参考程序计算预期，无需写预期。用小型具体数据，避免重复长数组。
只返回合法 JSON，代码中的换行和双引号必须转义，无注释或代码围栏。格式如下，其中 problems 必须有两项：
{"problems":[{"title":"标题","statement":"中文主问题","steps":[{"name":"prepare","prompt":"中文子题、字段、返回格式","code":"def prepare(data): ...","sample":{},"tests":[{},{}]},{"name":"solve","prompt":"中文整题、字段、返回格式","code":"def solve(data): ...","sample":{},"tests":[{},{}]}]}]}"""


def materialize(path, index, p):
    if not isinstance(p, dict) or not all(
        isinstance(p.get(k), str) and p[k].strip() for k in ("title", "statement")
    ):
        raise ValueError("题目缺标题或题面")
    steps = p.get("steps")
    if not isinstance(steps, list) or len(steps) != 2:
        raise ValueError("每题须有两步")
    md = ["# " + p["title"], p["statement"]]
    for s, name in zip(steps, ("prepare", "solve")):
        if (
            not isinstance(s, dict)
            or s.get("name") != name
            or not all(isinstance(s.get(k), str) for k in ["prompt", "code"])
        ):
            raise ValueError("函数名、提示或代码不符合接口")
        if (
            not isinstance(s.get("sample"), dict)
            or not isinstance(s.get("tests"), list)
            or not all(isinstance(t, dict) for t in s["tests"])
        ):
            raise ValueError("样例和正式输入必须是字典")
        md.extend(["## " + name + "(data)", s["prompt"]])
    dest = path / str(index)
    write(dest / "problem.json", p)
    (dest / "question.md").write_text("\n\n".join(md) + "\n")
    (dest / "reference.py").write_text("\n\n".join(s["code"] for s in steps) + "\n")
    write(dest / "inputs.json", [{k: s[k] for k in ("name", "sample", "tests")} for s in steps])


def unpack(path, answer):
    errors = {}
    try:
        obj = parse(answer)
        if not isinstance(obj.get("problems"), list):
            raise ValueError("缺少 problems 列表")
        for i in (1, 2):
            try:
                if len(obj["problems"]) < i:
                    raise ValueError("题目数量不足")
                materialize(path, i, obj["problems"][i - 1])
            except ValueError as e:
                errors[str(i)] = str(e)
    except (TypeError, ValueError) as e:
        errors = {"all": str(e)}
    write(path / "delivery.json", errors)
    return errors


def direct(case):
    entry = read(case / "query.json")
    path = case / "direct"
    if (path / "delivery.json").exists():
        return
    resp = call(path, SYSTEM, entry["query"], 12000)
    print(case.name, resp["finish_reason"], resp["seconds"], unpack(path, resp), flush=True)


GATES = ("alignment", "correctness", "effectiveness")


def submission(path):
    return read(path / "problem.json") if (path / "problem.json").exists() else None


def public(image, path):
    record = path / "public.json"
    if not record.exists():
        write(record, run_public(image, submission(path)))
    return read(record)


def repair(image, case, entry, orig):
    errors = read(case / "direct" / "delivery.json")
    feedback = {}
    for i, x in enumerate(orig, 1):
        if submission(x) is None:
            feedback[str(i)] = errors.get(str(i), errors.get("all", "未收到题目"))
        else:
            r = public(image, x)
            if not r["ok"]:
                feedback[str(i)] = r["feedback"]
    if not feedback:
        return orig
    path = case / "repair"
    if not (path / "delivery.json").exists():
        prior = read(case / "direct" / "response.json")["content"]
        user = (
            entry["query"]
            + "\n请只根据下列系统公开反馈修订一次。按原顺序提交完整两题，正常的题保持原样。"
            + "\n公开反馈（按题号）"
            + json.dumps(feedback, ensure_ascii=False)
            + "\n上一次提交（若被截断则仅列开头）\n"
            + prior[:13000]
        )
        response = call(path, SYSTEM, user, 12000, 0.3)
        unpack(path, response)
        write(path / "feedback.json", feedback)
    return [path / str(i) if str(i) in feedback else x for i, x in enumerate(orig, 1)]


def audit(image, entry, path, p, sibling):
    review_path = path / "review.json"
    if review_path.exists():
        return read(review_path)
    feedback = ""
    last = None
    for attempt in range(3):
        folder = path / "blind" / str(attempt + 1)
        system, user = make_prompt(entry, p, sibling=sibling, feedback=feedback)
        resp = call(folder, system, user, 6500, 0 if not attempt else 0.25)
        try:
            obj = parse_review(parse(resp))
        except (ValueError, TypeError, RecursionError) as e:
            feedback = "上次核验输出格式错误，重新独立作答并遵循 JSON 规范。" + str(e)[:200]
            write(folder / "validation.json", dict(ok=False, retry=True, feedback=feedback))
            continue
        last = obj
        result = validate_hidden(image, obj)
        write(folder / "validation.json", result)
        if not result["retry"]:
            break
        feedback = result["feedback"] + "\n前次审核结果\n" + json.dumps(obj, ensure_ascii=False)
    if last:
        (path / "audit.py").write_text(last["code"] + "\n")
    write(review_path, last)
    return last


def score(image, entry, path, sibling):
    p = submission(path)
    if p is None:
        return None
    record = path / "score.json"
    if not record.exists():
        publ = public(image, path)
        review = audit(image, entry, path, p, submission(sibling) if sibling else None)
        result = assess(image, p, review, public=publ)
        result.update(
            distinct=review.get("distinct") if review else None,
            sibling=str(sibling.relative_to(path.parents[1]))
            if sibling and submission(sibling)
            else None,
        )
        write(record, result)
    return read(record)


def group(case, paths):
    slots = []
    for path in paths:
        entry = dict(
            folder=str(path.relative_to(case)), delivered=(path / "score.json").exists(), accepted=False
        )
        if entry["delivered"]:
            score = read(path / "score.json")
            entry.update({k: v for k, v in score.items() if k != "checks"})
            entry["qualifies"] = all(score[k] is True for k in GATES)
            entry["accepted"] = entry["qualifies"]
        slots.append(entry)
    # When slot 1 was replaced, it was compared with the retained slot 2.
    duplicate = False
    if all(s["delivered"] for s in slots):
        judge = slots[0] if slots[0]["sibling"] == slots[1]["folder"] else slots[1]
        duplicate = None if judge["distinct"] is None else not judge["distinct"]
        if duplicate and all(s["accepted"] for s in slots):
            slots[1]["accepted"] = False
    n = sum(s["accepted"] for s in slots)
    return dict(slots=slots, accepted=n, duplicate=duplicate, rate=n / 2)


def process(image, case):
    if (case / "result.json").exists():
        return
    entry = read(case / "query.json")
    orig = [case / "direct" / str(i) for i in (1, 2)]
    fixed = repair(image, case, entry, orig)
    score(image, entry, orig[0], None)
    score(image, entry, orig[1], orig[0])
    if fixed[0] != orig[0]:
        score(image, entry, fixed[0], fixed[1] if fixed[1] == orig[1] else None)
    if fixed[1] != orig[1]:
        score(image, entry, fixed[1], fixed[0])
    a, b = group(case, orig), group(case, fixed)
    write(
        case / "result.json",
        dict(
            number=entry["number"],
            domain=entry["domain"],
            mode=entry["mode"],
            id=entry["id"],
            direct=a,
            feedback=b,
        ),
    )
    print(case.name, "direct", a["accepted"], "feedback", b["accepted"], flush=True)


def records():
    """Read the compact bundle as JSON. Do not execute HTML, JavaScript or model output."""
    page = (REPORT / "browse.html").read_text(encoding="utf-8")
    payload = page.split('<script type="application/json" id="data">', 1)[1].split("</script>", 1)[0]
    return json.loads(payload)


def replay(item, image):
    """Recreate the judge from stored code and inputs without contacting the model."""
    for key, record in item["files"].items():
        if "error" in record:
            continue
        steps = []
        for name, code in zip(("prepare", "solve"), record["codes"], strict=True):
            rows = [r for r in record["checks"] if r["step"] == name]
            steps.append(
                dict(
                    name=name,
                    code=code,
                    prompt=record["question"],
                    sample=next(r["data"] for r in rows if r["kind"] == "sample"),
                    tests=[r["data"] for r in rows if r["kind"] == "test"],
                )
            )
        p = dict(statement=record["question"], steps=steps)
        review = None
        if record.get("audit"):
            review = dict(
                aligned=record["alignment"],
                science=record["science"],
                code=record["audit"],
                hidden=[r["data"] for r in record["checks"] if r["kind"] == "hidden"],
            )
        result = assess(image, p, review)
        for k in (*GATES, "flags", "gold_accepted", "wrong_validated", "wrong_rejected", "checks"):
            if record[k] != result[k]:
                raise ValueError(f"Replay mismatch {item['case']} {key} {k}")
    return sum("error" not in d for d in item["files"].values())


def summarize(items):
    with (REPORT / "scores.csv").open(encoding="utf-8-sig", newline="") as f:
        table = {r["case"]: r for r in csv.DictReader(f)}
    assert len(table) == len(items) == len({item["case"] for item in items}) == 100
    assert set(Counter(item["id"] for item in items).values()) == {2}
    for stage in ("direct", "feedback"):
        groups = Counter()
        metrics = {k: Counter() for k in GATES}
        for item in items:
            slot = item[stage]
            row = table[item["case"]]
            assert row["id"] == item["id"] and row["query"] == item["query"].replace("\n", " ")
            assert row[stage + "_delivered"] == str(int(slot["delivered"]))
            assert row[stage + "_accepted"] == str(int(slot["accepted"]))
            if not slot["delivered"]:
                assert not slot["accepted"]
                continue
            d = item["files"][slot["path"]]
            for gate in GATES:
                metrics[gate][d[gate]] += 1
                assert row[stage + "_" + gate] == ("" if d[gate] is None else str(int(d[gate])))
            passed = all(d[k] is True for k in GATES)
            if passed and slot["duplicate"] and groups[item["id"]]:
                passed = False
            assert passed == slot["accepted"]
            groups[item["id"]] += passed
        print(
            stage,
            "accepted",
            sum(groups.values()),
            "/100",
            "complete",
            sum(v == 2 for v in groups.values()),
            "/50",
        )
        for name, c in metrics.items():
            print(" ", name, c[True], "/", c[True] + c[False], "unjudged", c[None])

    def agreement(row, key):
        a, b = row["a_" + key], row["b_" + key]
        return a if a == b else "uncertain"

    for item in items:
        row = table[item["case"]]
        for label, review in zip(("a", "b"), item["reviews"], strict=True):
            assert review["id"] == item["case"]
            for key in ("goal", "hint", "status", "reason"):
                assert row[label + "_" + key] == review[key]
        assert row["consensus"] == item["consensus"] == agreement(row, "status")
        assert (row["consensus"] == "missing") == (row["feedback_delivered"] == "0")
    original = [r for r in table.values() if r["feedback_alignment"] == "1"]
    for label, rows in (("All slots", table.values()), ("Auto-aligned", original)):
        for key in ("goal", "status"):
            print(label, key, Counter(agreement(row, key) for row in rows))
    for key in ("goal", "status"):
        aligned = Counter(row["id"] for row in table.values() if agreement(row, key) == "yes")
        print(
            "Both questions aligned in both reviews", key, sum(n == 2 for n in aligned.values()), "/50"
        )


def run_new(items, image, label, workers):
    if not re.fullmatch("[a-zA-Z0-9][a-zA-Z0-9_-]*", label):
        raise ValueError("Choose a short run name, without slashes.")
    out = ROOT / "work" / "query50" / label
    entries = {}
    for item in items:
        entry = {k: item[k] for k in ("id", "query", "domain", "mode", "goal", "wrong")}
        entry["number"] = int(item["case"].split("/")[0])
        entries[entry["number"]] = entry
    assert len(entries) == 50
    cases = []
    for number, entry in sorted(entries.items()):
        case = out / f"{number:02d}"
        q = case / "query.json"
        if q.exists() and read(q) != entry:
            raise ValueError("Existing run uses different inputs")
        write(q, entry)
        cases.append(case)
    with ThreadPoolExecutor(workers) as pool:
        list(pool.map(direct, cases))
        list(pool.map(lambda c: process(image, c), cases))
    results = [read(c / "result.json") for c in cases]
    write(out / "results.json", results)
    for stage in ("direct", "feedback"):
        print(stage, sum(r[stage]["accepted"] for r in results), "/100")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--replay", action="store_true", help="Execute archived solutions in Docker")
    action.add_argument(
        "--new", metavar="RUN", help="Start or resume a paid DeepSeek run in work/query50/RUN"
    )
    parser.add_argument("--image", default="autoscicode:cpu")
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    items = records()
    if args.new:
        run_new(items, args.image, args.new, args.workers)
    else:
        summarize(items)
        if args.replay:
            with ThreadPoolExecutor(args.workers) as pool:
                print(
                    "Replayed", sum(pool.map(lambda item: replay(item, args.image), items)), "versions"
                )
