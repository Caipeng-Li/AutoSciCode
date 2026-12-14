"""Offline access to the experiment notebook. Do not execute archived model output."""

import argparse
import hashlib
import json
from functools import lru_cache
from io import StringIO
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BOOK = ROOT / "experiments/browse.html"
PREFIX = "2026-12-14-"
DATA = '<script type="application/json" id="data">'
PLANS = {
    "complex50": "4f9bbba812e904d46d0aa1b7891d762c1c5867249b6679f5b92bd2c019ad286c",
    "thinking20": "346a067dfeefedb3347d770ec4d424247a24376446fc89b6cc2766e11282dbe9",
    "retry": "73a02a7a7c656fa73cee324f148cc20dd074ea25d5b002c10e7b8784f8dcf5bc",
}


@lru_cache
def _book():
    return BOOK.read_text(encoding="utf-8")


def read_text(path):
    """Read an archived file, or a standalone output from a new run."""
    path = Path(path).absolute()
    if path.parent.parent != BOOK.parent or not path.parent.name.startswith(PREFIX):
        return path.read_text(encoding="utf-8")
    key = f"{path.parent.name.removeprefix(PREFIX)}/{path.name}"
    marker = f'<script type="application/json" id="{key}">'
    _, found, tail = _book().partition(marker)
    if not found:
        raise FileNotFoundError(key)
    return json.loads(tail.split("</script>", 1)[0])


def csv_stream(path):
    return StringIO(read_text(path).removeprefix("\ufeff"), newline="")


def bundle(name):
    page = read_text(BOOK.parent / (PREFIX + name) / "browse.html")
    return json.loads(page.split(DATA, 1)[1].split("</script>", 1)[0])


def index(rows, key):
    result = {r[key]: r for r in rows}
    if len(result) != len(rows):
        raise ValueError(f"Duplicate {key}")
    return result


def verdict(record):
    vote = record["vote"]
    if vote is None:
        if record["problem"] is not None or not record["error"]:
            raise ValueError("Inconsistent delivery status")
        return "缺交"
    if vote["id"] != record["id"] or not vote["reason"].strip():
        raise ValueError("Invalid vote")
    item = record["problem"]
    parts = ["# " + item["title"], item["statement"]]
    for step in item["steps"]:
        parts += ["## " + step["name"] + "(data)", step["prompt"]]
    evidence = dict(
        id=record["id"],
        query=record["query"],
        question="\n\n".join(parts) + "\n",
        code="\n\n".join(s["code"] for s in item["steps"]) + "\n",
    )
    raw = json.dumps(evidence, ensure_ascii=False, sort_keys=True).encode()
    if hashlib.sha256(raw).hexdigest() != record["input_sha"]:
        raise ValueError("Judge input changed " + record["id"])
    pair = {vote["statement"], vote["code"]}
    if not pair <= {"符合", "不符合", "无法判断"}:
        raise ValueError(pair)
    return "不符合" if "不符合" in pair else "无法判断" if "无法判断" in pair else "符合"


def verify_table(group, records):
    lines = read_text(BOOK.parent / (PREFIX + group) / "scores.jsonl").splitlines()
    table = index([json.loads(line) for line in lines], "number")
    if table.keys() != records.keys():
        raise ValueError("Unexpected set of tasks")
    for number, r in records.items():
        row = table[number]
        vote = r["vote"] or {}
        if row["match"] != verdict(r) or any(row[k] != r[k] for k in ("id", "query")):
            raise ValueError("Score mismatch " + number)
        if any(row[k] != vote.get(k) for k in ("statement", "code")):
            raise ValueError("Vote mismatch " + number)


def comparison():
    off, on = bundle("complex50"), bundle("thinking20")
    retry = on["retry"]
    for name, data in (("complex50", off), ("thinking20", on), ("retry", retry)):
        raw = (json.dumps(data["plan"], ensure_ascii=False, indent=2) + "\n").encode()
        if hashlib.sha256(raw).hexdigest() != PLANS[name]:
            raise ValueError("Plan changed " + name)
        index(data["records"], "id")
    prior = index(off["records"], "number")
    for case in off["plan"]["cases"]:
        r = prior[case["number"]]
        r["query"] = case["query"] + case["extension"]
    initial = index(on["records"], "number")
    redo = index(retry["records"], "number")
    if set(on["plan"]["order"]) != initial.keys() or set(retry["plan"]["order"]) != redo.keys():
        raise ValueError("Sample changed")
    if redo.keys() != {n for n, r in initial.items() if verdict(r) == "缺交"}:
        raise ValueError("Retry sample changed")
    final = initial | redo
    for r in on["records"] + retry["records"]:
        ref = prior[r["number"]]
        if r["query"] != ref["query"] or r["old_match"] != verdict(ref):
            raise ValueError("Paired task changed")
    verify_table("complex50", prior)
    verify_table("thinking20", final)
    return prior, initial, redo, final


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", type=int, help="Show one original case number, including inputs.")
    parser.add_argument(
        "--off", action="store_true", help="Use the non-thinking version for --case."
    )
    args = parser.parse_args()
    prior, initial, redo, final = comparison()
    if args.case is not None:
        r = (prior if args.off else final).get(f"{args.case:02d}")
        if r is None:
            parser.error("Case not in this group")
        print(r["query"])
        print(json.dumps(r["problem"] or r["error"], ensure_ascii=False, indent=2))
        print(verdict(r), (r["vote"] or {}).get("reason", ""))
        return
    for label, group in (("关闭思考", prior), ("首次", initial), ("补跑", redo), ("合并", final)):
        scores = [verdict(r) for r in group.values()]
        delivered = len(scores) - scores.count("缺交")
        print(label, f"交付 {delivered}/{len(scores)}，匹配 {scores.count('符合')}/{delivered}")
    common = [n for n in final if "缺交" not in (verdict(prior[n]), verdict(final[n]))]
    for group in (prior, final):
        print("共同交付题匹配", sum(verdict(group[n]) == "符合" for n in common), "/", len(common))


if __name__ == "__main__":
    main()
