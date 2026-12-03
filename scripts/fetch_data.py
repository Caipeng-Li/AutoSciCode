"""Download missing releases listed in data/manifest.json and verify their hashes."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import tempfile
from urllib.request import ProxyHandler, Request, build_opener

ROOT = Path(__file__).resolve().parents[1]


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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scope", choices=("v2", "v2.2", "core", "all"), default="core")
    parser.add_argument("--check", action="store_true", help="Verify local files without downloading.")
    parser.add_argument("--hf-mirror", action="store_true", help="Use hf-mirror.com for HF assets.")
    args = parser.parse_args()
    manifest = json.loads((ROOT / "data" / "manifest.json").read_text())
    opener = build_opener(ProxyHandler({}))
    for entry in manifest["files"]:
        relative = entry["path"]
        if args.scope == "core" and not relative.startswith(("data/scicode/", "data/scicode-verified/")):
            continue
        if args.scope in ("v2", "v2.2") and not relative.startswith(f"data/scicode-verified/{args.scope}/"):
            continue
        path = ROOT / relative
        if path.exists() or args.check:
            check(path, entry)
        else:
            source = entry["source"]
            if args.hf_mirror and source.startswith("https://huggingface.co/"):
                source = entry.get("transfer_source", source.replace("https://huggingface.co/", "https://hf-mirror.com/", 1))
            path.parent.mkdir(parents=True, exist_ok=True)
            print(f"Downloading {relative}", flush=True)
            with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".download-") as temp:
                with opener.open(download_request(source), timeout=60) as response:
                    shutil.copyfileobj(response, temp, length=1024 * 1024)
                temp.flush()
                downloaded = Path(temp.name)
                check(downloaded, entry)
                downloaded.chmod(0o644)
                path.hardlink_to(downloaded)
        print(f"Verified {relative}", flush=True)


if __name__ == "__main__":
    main()
