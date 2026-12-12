#!/usr/bin/env python3
"""The shared docs check. No model; Python 3.9 and PyYAML.

    python3 tools/docs_check.py --repo PATH                  # errors fail, warnings print
    python3 tools/docs_check.py --repo PATH --base origin/main   # also: drift in this change
    python3 tools/docs_check.py --repo PATH --json           # machine-readable (MIND reads this)
    python3 tools/docs_check.py --stamp FILE NAME            # re-hash a generated block after its generator wrote it

Errors: a listed doc is missing; a relative link or image points nowhere; a command names a script file or a package
script that doesn't exist; a required section is missing; a doc is over max_lines; a generated block was hand-edited;
a `describes` path no longer exists.
Warnings: described code changed in this change and the doc didn't (unless the change says `docs: n/a`); a long
paragraph appears in two docs.
Drift (in --json): per prose doc, commits to its described paths since the doc last changed, and days since the last.
"""
import argparse
import glob
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from typing import Dict, List, Optional

GEN = re.compile(r"<!-- generated:([\w-]+) sha=([0-9a-f]{12}) -->\n(.*?)<!-- /generated:\1 -->", re.S)
LINK = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)|<img[^>]+src=\"([^\"]+)\"")
FENCE = re.compile(r"```(?:bash|sh|shell|console|zsh)?\n(.*?)```", re.S)
HEADING = re.compile(r"^#{1,6}\s+(.*)$", re.M)
SCRIPT = re.compile(r"(?:^|[\s;&(])(?:python3?|node|bash|sh)\s+(?:-[\w-]+\s+)*((?:\./)?[\w./-]+\.(?:py|mjs|js|cjs|sh|ts))\b")
PKG = re.compile(r"(?:^|[\s;&(])(pnpm|npm|yarn)\s+((?:-C|--dir|--prefix|--filter|-F)\s+\S+\s+)*(?:run\s+)?([\w:.-]+)")
BUILD_DIRS = {"dist", "build", "out", "target", ".next", "node_modules", "bazel-bin"}  # made by a build, not committed
NPM_BUILTIN = {"install", "i", "add", "ci", "exec", "dlx", "x", "create", "init", "test", "publish", "link", "remove", "update", "why",
               "list", "ls", "outdated", "audit", "version", "pack", "config", "store", "-r", "--recursive", "build"}


def digest(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()[:12]


def git(repo: str, *args) -> str:
    out = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True)
    return out.stdout.strip() if out.returncode == 0 else ""


def load_manifest(repo: str) -> Dict:
    p = os.path.join(repo, "docs.yaml")
    if not os.path.exists(p):
        return {"docs": [{"path": "README.md", "kind": "prose"}], "_default": True}
    try:
        import yaml
    except ImportError:
        sys.exit("docs_check needs PyYAML: pip install pyyaml")
    with open(p, encoding="utf-8") as f:
        try:
            man = yaml.safe_load(f) or {"docs": []}
        except yaml.YAMLError as e:
            sys.exit(f"docs.yaml doesn't parse: {e}")
    if not isinstance(man.get("docs"), list) or not all(isinstance(e, dict) and "path" in e for e in man["docs"]):
        sys.exit("docs.yaml needs a `docs:` list of entries, each with a `path`")
    return man


def doc_files(repo: str, entry: Dict) -> List[str]:
    p = entry["path"]
    full = os.path.join(repo, p)
    if p.endswith("/"):
        return sorted(os.path.relpath(x, repo) for x in glob.glob(os.path.join(full, "**", "*.md"), recursive=True))
    return [p] if os.path.exists(full) else []


def strip_code(text: str) -> str:
    return re.sub(r"```.*?```", "", text, flags=re.S)


def check_links(repo: str, path: str, text: str) -> List[str]:
    errs = []
    base = os.path.dirname(os.path.join(repo, path))
    for m in LINK.finditer(strip_code(text)):
        target = m.group(1) or m.group(2)
        if re.match(r"^[a-z]+:|^#|^//|^mailto:", target) or "{" in target:
            continue
        rel = target.split("#")[0].split("?")[0]
        if not rel:
            continue
        p = os.path.normpath(os.path.join(repo, rel.lstrip("/")) if rel.startswith("/") else os.path.join(base, rel))
        if not os.path.exists(p):
            errs.append(f"{path}: link to {target} points nowhere")
    return errs


def package_scripts(repo: str, d: Optional[str]) -> Optional[set]:
    p = os.path.join(repo, d or "", "package.json")
    if not os.path.exists(p):
        return None
    try:
        return set((json.load(open(p, encoding="utf-8")).get("scripts") or {}).keys())
    except ValueError:
        return None


def check_commands(repo: str, path: str, text: str) -> List[str]:
    errs = []
    for block in FENCE.findall(text):
        for line in block.splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            for m in SCRIPT.finditer(line):
                f = m.group(1)
                if f.startswith(("/", "~")) or "<" in f or "path/to" in f or BUILD_DIRS & set(f.split("/")):
                    continue
                if not os.path.exists(os.path.join(repo, f)) and not os.path.exists(os.path.join(repo, os.path.dirname(path), f)):
                    errs.append(f"{path}: command runs {f}, which doesn't exist")
            for m in PKG.finditer(line):
                flags, script = m.group(2) or "", m.group(3)
                if script in NPM_BUILTIN or script.startswith("-") or "<" in script:
                    continue
                dm = re.search(r"(?:-C|--dir|--prefix)\s+(\S+)", flags)
                if "--filter" in flags or "-F " in flags:
                    continue  # a workspace package; checked in that package
                scripts = package_scripts(repo, dm.group(1) if dm else None)
                if scripts is not None and script not in scripts:
                    errs.append(f"{path}: `{m.group(1)} {script}` but package.json has no script {script}")
    return errs


def check_generated(path: str, text: str) -> List[str]:
    errs = []
    for m in GEN.finditer(text):
        if digest(m.group(3)) != m.group(2):
            errs.append(f"{path}: generated block {m.group(1)} was edited by hand; rerun its generator")
    opened = set(re.findall(r"<!-- generated:([\w-]+) ", text))
    closed = set(re.findall(r"<!-- /generated:([\w-]+) -->", text))
    for n in opened ^ closed:
        errs.append(f"{path}: generated block {n} is not closed properly")
    return errs


def drift(repo: str, doc: str, describes: List[str]) -> Dict:
    last_doc = git(repo, "log", "-1", "--format=%H", "--", doc)
    paths = [p for p in describes if os.path.exists(os.path.join(repo, p))]
    if not last_doc or not paths:
        return {"commits": 0, "quiet_days": None}
    revs = git(repo, "rev-list", f"{last_doc}..HEAD", "--", *paths).split()
    last = git(repo, "log", "-1", "--format=%ct", "--", *paths)
    quiet = round((time.time() - int(last)) / 86400, 1) if last else None
    return {"commits": len(revs), "quiet_days": quiet, "since": last_doc[:9]}


def check(repo: str, base: Optional[str] = None, change_text: str = "") -> Dict:
    man = load_manifest(repo)
    errors, warnings, drifts = [], [], {}
    texts: Dict[str, str] = {}
    changed = set(git(repo, "diff", "--name-only", f"{base}...HEAD").split()) if base else set()
    for e in man.get("docs", []):
        files = doc_files(repo, e)
        if not files:
            errors.append(f"{e['path']}: listed in docs.yaml but missing")
            continue
        for f in files:
            text = open(os.path.join(repo, f), encoding="utf-8").read()
            texts[f] = text
            errors += check_links(repo, f, text) + check_commands(repo, f, text) + check_generated(f, text)
            if e.get("max_lines") and text.count("\n") + 1 > e["max_lines"]:
                errors.append(f"{f}: {text.count(chr(10)) + 1} lines, over its limit of {e['max_lines']}; trim it")
            heads = [h.strip().strip("`").strip() for h in HEADING.findall(text)]
            for s in e.get("sections", []):
                if not any(s.lower() in h.lower() for h in heads):
                    errors.append(f"{f}: required section '{s}' is missing")
        desc = e.get("describes", [])
        for p in desc:
            if not os.path.exists(os.path.join(repo, p)):
                errors.append(f"{e['path']}: describes {p}, which no longer exists; update the doc and docs.yaml")
        if e.get("kind", "prose") == "prose" and desc and not e["path"].endswith("/"):
            drifts[e["path"]] = drift(repo, e["path"], desc)
            if base and "docs: n/a" not in change_text:
                hit = sorted(c for c in changed if any(c == p.rstrip("/") or c.startswith(p.rstrip("/") + "/") for p in desc))
                if hit and e["path"] not in changed:
                    warnings.append(f"{e['path']}: this change touches {', '.join(hit[:4])}, which it describes, but not the doc. "
                                    "Update it, or say `docs: n/a`.")
    seen: Dict[str, str] = {}
    for f, text in texts.items():
        for para in re.split(r"\n\s*\n", strip_code(text)):
            p = " ".join(para.split())
            if len(p) >= 240 and not p.startswith(("|", "<", "!")):
                if p in seen and seen[p] != f:
                    warnings.append(f"{f}: a paragraph is also in {seen[p]}; keep one and link to it")
                seen.setdefault(p, f)
    return {"repo": os.path.basename(os.path.abspath(repo)), "errors": errors, "warnings": warnings, "drift": drifts,
            "manifest": not man.get("_default", False)}


def stamp(path: str, name: str) -> None:
    text = open(path, encoding="utf-8").read()
    pat = re.compile(r"<!-- generated:" + re.escape(name) + r"(?: sha=[0-9a-f]{12})? -->\n(.*?)<!-- /generated:" + re.escape(name) + " -->", re.S)
    m = pat.search(text)
    if not m:
        sys.exit(f"no generated block {name} in {path}")
    text = text[:m.start()] + f"<!-- generated:{name} sha={digest(m.group(1))} -->\n{m.group(1)}<!-- /generated:{name} -->" + text[m.end():]
    open(path, "w", encoding="utf-8").write(text)


def replace_block(text: str, name: str, body: str) -> str:
    """For generators: put body into the named block (creating the hash). Body should end with a newline."""
    body = body if body.endswith("\n") else body + "\n"
    pat = re.compile(r"<!-- generated:" + re.escape(name) + r"(?: sha=[0-9a-f]{12})? -->\n.*?<!-- /generated:" + re.escape(name) + " -->", re.S)
    block = f"<!-- generated:{name} sha={digest(body)} -->\n{body}<!-- /generated:{name} -->"
    if not pat.search(text):
        raise ValueError(f"no generated block {name}")
    return pat.sub(lambda _: block, text, count=1)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--base", help="git ref to compare against, for drift warnings on a change")
    ap.add_argument("--change-text", default=os.environ.get("DOCS_CHANGE_TEXT", ""), help="PR body / commit messages")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--stamp", nargs=2, metavar=("FILE", "NAME"))
    a = ap.parse_args()
    if a.stamp:
        stamp(*a.stamp)
        return 0
    r = check(a.repo, a.base, a.change_text)
    if a.json:
        print(json.dumps(r, indent=2))
        return 1 if r["errors"] else 0
    gh = os.environ.get("GITHUB_ACTIONS") == "true"
    for e in r["errors"]:
        print(f"::error::{e}" if gh else f"error: {e}")
    for w in r["warnings"]:
        print(f"::warning::{w}" if gh else f"warning: {w}")
    if not r["manifest"]:
        print("note: no docs.yaml; checked README.md only")
    print(f"docs check: {len(r['errors'])} error(s), {len(r['warnings'])} warning(s)")
    return 1 if r["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
