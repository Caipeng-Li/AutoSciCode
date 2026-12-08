"""Download missing reference data and verify their hashes."""

import argparse
import hashlib
from http.client import HTTPException
import json
from pathlib import Path
import shutil
import sys
import tempfile
from urllib.request import ProxyHandler, Request, build_opener

ROOT = Path(__file__).resolve().parents[2]
BENCHMARKS = "references/benchmarks"
SCICODE_DATA = f"{BENCHMARKS}/scicode/data/"
SCOPES = {
    "v2": (f"{SCICODE_DATA}verified/v2/",),
    "v2.2": (f"{SCICODE_DATA}verified/v2.2/",),
    "core": (SCICODE_DATA,),
    "pilot": (
        f"{SCICODE_DATA}verified/v2.2/",
        f"{BENCHMARKS}/scicodepile/data/",
        f"{BENCHMARKS}/autocodebench/data/",
        f"{BENCHMARKS}/mmscicode/data/",
    ),
    "all": (f"{BENCHMARKS}/",),
}


def check(path, entry):
    if path.stat().st_size != entry["bytes"]:
        raise ValueError(f"Size mismatch: {path}")
    with path.open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != entry["sha256"]:
            raise ValueError(f"SHA-256 mismatch: {path}")


def download_request(source):
    github_raw = "https://raw.githubusercontent.com/"
    if source.startswith(github_raw):
        owner, repo, revision, path = source.removeprefix(github_raw).split("/", 3)
        url = f"https://api.github.com/repos/{owner}/{repo}/contents/{path}?ref={revision}"
        return Request(url, headers={"Accept": "application/vnd.github.raw+json"})
    return Request(source)


def download(path, entry, opener, hf_mirror):
    source = entry["source"]
    if hf_mirror and source.startswith("https://huggingface.co/"):
        source = entry.get("transfer_source", source.replace("https://huggingface.co/", "https://hf-mirror.com/", 1))
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".download-") as temp:
        with opener.open(download_request(source), timeout=60) as response:
            shutil.copyfileobj(response, temp, length=1024 * 1024)
        temp.flush()
        downloaded = Path(temp.name)
        check(downloaded, entry)
        downloaded.chmod(0o644)
        path.hardlink_to(downloaded)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scope", choices=SCOPES, default="core")
    parser.add_argument("--check", action="store_true", help="Verify local files without downloading.")
    parser.add_argument("--hf-mirror", action="store_true", help="Use hf-mirror.com for HF assets.")
    args = parser.parse_args()
    manifest = json.loads((ROOT / BENCHMARKS / "manifest.json").read_text(encoding="utf-8"))
    opener = build_opener(ProxyHandler({}))
    failures = 0
    for entry in manifest["files"]:
        relative = entry["path"]
        if not relative.startswith(SCOPES[args.scope]):
            continue
        path = ROOT / relative
        try:
            if path.exists() or args.check:
                check(path, entry)
            else:
                print(f"Downloading {relative}", flush=True)
                download(path, entry, opener, args.hf_mirror)
        except (HTTPException, OSError, ValueError) as error:
            failures += 1
            print(f"{relative}: {error}", file=sys.stderr, flush=True)
            continue
        print(f"Verified {relative}", flush=True)
    if failures:
        parser.exit(1, f"{failures} file(s) could not be retrieved or verified.\n")


if __name__ == "__main__":
    main()
