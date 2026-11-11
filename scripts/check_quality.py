# -*- coding: utf-8 -*-
"""Docs quality gate: terminology consistency + local link integrity.

Pure Python 3, no third-party dependency. Copy to <repo>/scripts/check_quality.py.

Usage:
    python scripts/check_quality.py                    # 只报「新增」问题（存量按 baseline 豁免）
    python scripts/check_quality.py --update-baseline # 把当前全部问题写进 baseline（上线时跑一次）
    python scripts/check_quality.py --root PATH       # 指定仓库根（默认 scripts/ 的上一级）

Exit code 0 = PASS (0 new issues), 1 = FAIL (new issues found).

Design note (interview-ready):
    A gate that reports all pre-existing issues on day one gets switched off by
    the team. So we freeze the known debt in a baseline and block only NEW
    problems — "存量豁免、只卡增量". The baseline is committed to the repo and
    is shared by local runs and GitHub Actions (POSIX paths for cross-platform).
"""
import argparse
import re
import sys
from datetime import datetime
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

# Terminology: forbidden spelling -> required spelling.
TERMS = {
    "QT": "Qt",
    "Github": "GitHub",
    "github": "GitHub",
    "Docs as Code": "Docs-as-Code",
    "docs as code": "Docs-as-Code",
}

EXCLUDE_PARTS = {"_internal", "_build", "_preview_html", ".git", "node_modules"}
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")


def iter_markdown(root: Path):
    docs = root / "docs"
    if not docs.is_dir():
        return []
    out = []
    for p in sorted(docs.rglob("*.md")):
        if any(part in EXCLUDE_PARTS for part in p.relative_to(root).parts):
            continue
        out.append(p)
    return out


def check_terms(text: str):
    issues = []
    for i, line in enumerate(text.splitlines(), 1):
        for bad, good in TERMS.items():
            if bad in line:
                issues.append((i, "TERM", "use '%s' instead of '%s'" % (good, bad)))
    return issues


def check_links(root: Path, path: Path, text: str):
    issues = []
    for i, line in enumerate(text.splitlines(), 1):
        for target in LINK_RE.findall(line):
            t = target.strip().split()[0] if target.strip() else ""
            if not t or t.startswith(("#", "http://", "https://", "mailto:", "data:")):
                continue
            t = t.split("#", 1)[0]
            if not t:
                continue
            dest = (path.parent / t).resolve()
            if not dest.exists():
                issues.append((i, "LINK", "broken relative link -> %s" % t))
    return issues


def rel_posix(p, root):
    """POSIX-style relative path so the baseline matches on Windows AND Ubuntu CI."""
    if isinstance(p, Path):
        return p.relative_to(root).as_posix()
    return str(p)


def issue_key(p, kind, msg, root):
    # No line number: line drift from normal editing must not re-open old debt.
    return "%s|%s|%s" % (rel_posix(p, root), kind, msg.replace("|", "!"))


def load_baseline(path: Path):
    if not path.is_file():
        return set()
    keys = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            keys.add(line)
    return keys


def write_baseline(path: Path, issues, root):
    keys = sorted({issue_key(p, kind, msg, root) for p, _, kind, msg in issues})
    path.parent.mkdir(parents=True, exist_ok=True)
    body = [
        "# docs quality baseline — 存量豁免，只卡增量",
        "# generated %s" % datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "# format: relpath|KIND|message  (no line number; POSIX paths for CI)",
        "# 生成后请随 check_quality.py 一起提交，本机与 GitHub Actions 共用。",
        "# 清理存量债务时，从本文件删掉对应行即可让该问题重新被门禁拦住。",
    ] + keys
    path.write_text("\n".join(body) + "\n", encoding="utf-8")
    return len(keys), len(issues)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=None, help="repo root (default: parent of scripts/)")
    ap.add_argument("--baseline", default=None, help="baseline file (default: <root>/scripts/quality_baseline.txt)")
    ap.add_argument("--update-baseline", action="store_true", help="freeze current issues as known debt")
    args = ap.parse_args()

    root = Path(args.root).resolve() if args.root else Path(__file__).resolve().parents[1]
    baseline_path = Path(args.baseline).resolve() if args.baseline else root / "scripts" / "quality_baseline.txt"

    files = iter_markdown(root)
    if not files:
        print("RESULT: FAIL (no markdown found under %s/docs)" % root)
        return 1

    issues = []
    for p in files:
        try:
            text = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            issues.append((p, 0, "ENCODING", "file is not UTF-8"))
            continue
        for line_no, kind, msg in check_terms(text) + check_links(root, p, text):
            issues.append((p, line_no, kind, msg))

    if args.update_baseline:
        unique, total = write_baseline(baseline_path, issues, root)
        print("Scanned: %d markdown files under %s/docs" % (len(files), root))
        print("Baseline written: %d unique patterns covering %d issue instances -> %s"
              % (unique, total, baseline_path))
        print("（同一问题重复出现按模式归并、不含行号；文档改动不会让存量误报。请随脚本一起 commit）")
        return 0

    baseline = load_baseline(baseline_path)
    new_issues, known = [], 0
    for it in issues:
        p, line_no, kind, msg = it
        if issue_key(p, kind, msg, root) in baseline:
            known += 1
        else:
            new_issues.append(it)

    print("Scanned: %d markdown files under %s/docs" % (len(files), root))
    print("Baseline: %d known issues exempted (%s; %d unique patterns)"
          % (known, baseline_path.name if baseline_path.is_file() else "none", len(baseline)))
    for p, line_no, kind, msg in new_issues:
        print("[NEW %s] %s:%s  %s" % (kind, rel_posix(p, root), line_no, msg))

    if new_issues:
        print("RESULT: FAIL (%d new issues; %d baseline issues exempted)" % (len(new_issues), known))
        return 1
    print("RESULT: PASS (0 new issues; %d baseline issues exempted)" % known)
    return 0


if __name__ == "__main__":
    sys.exit(main())
