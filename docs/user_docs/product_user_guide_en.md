# Company Documentation Platform — Product User Guide

> **Portfolio sample**: This guide is an English technical-writing sample for
> "enterprise software product user documentation". The product is the
> **Company Documentation Initialization Platform** featured in this portfolio
> (a unified documentation repository with standard templates and a
> Docs-as-Code publishing pipeline; see :doc:`/feature/company_doc_init` for the
> product charter). All product behavior described here is based on the actual
> toolchain used to build and run this site.
>
> This page is the English evidence page for **Responsibility 1: authoring
> bilingual (Chinese/English) product documentation** in the
> :doc:`Job Portfolio Index <../07_about/job_portfolio_index>`.
> 中文版见 [产品使用手册（中文）](product_user_guide_zh.md)。

| Item | Value |
|---|---|
| Product | Company Documentation Platform |
| Document type | Product User Guide |
| Applies to | Release R1 and later |
| Audience | All employees (authors, reviewers, new hires) |
| Document version | 1.0 |
| Last updated | December 2026 |

---

## 1 Introduction

The Company Documentation Platform manages product and engineering documents the
way software is managed: documents live in a version-controlled repository,
changes go through peer review, and approved changes are published to a
searchable documentation site automatically.

**What you can do with it:**

| Capability | What it means for you |
|---|---|
| Unified repository | One searchable home for every document — no more hunting through wikis and personal drives |
| Six standard templates | Requirements, design, API reference, user guide, installation, release notes — start from a template, never from a blank page |
| Online review | Every change is reviewed as a diff; who approved what is fully traceable |
| Automatic publishing | Merged changes appear on the documentation site within 1–2 minutes |
| Versioning and rollback | Any historical version can be viewed and restored |
| Three-level access control | Public / Internal / Confidential |

## 2 Before You Start

- Any modern operating system (Windows 10+, macOS, Linux); authoring is
  platform-independent.
- An account with the **Document Author** role (request it from the
  documentation administrator on first use).
- For local preview only: Git, Python 3.10+, and a text editor.

```bash
# Clone the documentation repository (first time)
git clone <company-docs-url>
cd doc-platform

# Install build dependencies (once)
pip install -r requirements.txt

# Optional local preview
sphinx-build -b html docs docs/_build/html
```

Local preview is optional: you can author directly and let the CI pipeline
build and validate for you.

## 3 Quick Start: Publish Your First Document

The full write → review → publish cycle takes about 15 minutes:

**Step 1 — Create the file.** Add a new `.md` or `.rst` file under the matching
directory in `docs/`, starting from one of the six standard templates in
`docs/_templates/`.

**Step 2 — Fill in the metadata.** Every document starts with a required YAML
header (see Section 4.1). Missing fields are rejected by the CI gate.

**Step 3 — Write.** Answer three questions early: *who is this for, what
problem does it solve, what can the reader do afterwards*. Numbered steps for
procedures, one action per step; UI elements in **bold**; commands in code
blocks. Keep terminology consistent with the glossary.

**Step 4 — Commit and request review.**

```bash
git add <your-file>
git commit -m "docs: add user guide for module X (v1.0)"
git push origin main
```

Then open a Pull Request and assign at least one domain owner and one
documentation-standards owner as reviewers.

**Step 5 — Publish.** Once approved and merged, the pipeline publishes the
site automatically. Verify the page renders correctly and the search index
finds it.

## 4 Routine Tasks

### 4.1 Required Document Metadata

```yaml
---
title: Module X User Guide
owner: Jane Doe (team)
version: 1.0
status: draft / in-review / published
reviewers: John Smith, Alice Wang
---
```

| Field | Required | Rule |
|---|---|---|
| title | Yes | Must match the site table of contents |
| owner | Yes | Exactly one accountable owner |
| version | Yes | Content edits +0.1; structural rewrite +1.0 |
| status | Yes | `draft`, `in-review`, or `published` |
| reviewers | Yes | Names of assigned reviewers |

### 4.2 Editing a Published Document

Follow the same review flow as initial publishing, increment `version`, and
record what changed. For major changes (removed sections, changed procedures),
state the impact scope in the review description so reviewers can decide
whether downstream pages referencing this document need updating.

### 4.3 Finding Documents

Use the site search box (full-text), browse the left navigation
(Getting Started → Design → Reference → Development → Release Support), or
follow the role-based reading paths on the site home page.

### 4.4 Access Levels

| Level | Who can view | How to get it |
|---|---|---|
| Public | Everyone | Default |
| Internal | Employees | Visible after signing in |
| Confidential | Whitelisted members | Document owner adds members; department head approval required |

## 5 Reviewing Documents (For Reviewers)

Reviews are shown as before/after diffs. Check three things, in order:

1. **Correctness** — are the steps reproducible, are parameters consistent
   with the product?
2. **Completeness** — is metadata present, does the structure follow the
   template?
3. **Consistency** — is terminology consistent with the glossary?

Comment on the exact line, classified as **Blocking** (must fix before
publish), **Suggestion** (author's discretion), or **Question** (author
replies). Approve only when no Blocking comments remain open.

## 6 Improving Documents from User Feedback

Feedback drives the continuous improvement loop:

| Channel | Where | Response time |
|---|---|---|
| "Was this page helpful?" | Footer of every page | Weekly digest |
| Review comments | Review page | Within the review cycle |
| "Report an issue" | Footer of every page | Within 3 business days |

Feedback is classified (hard to understand / broken procedure / cannot find /
inconsistent terminology), routed to the owning document, fixed through the
normal review flow, and traced in the change history with a note such as
"improved based on user feedback". A worked example with before/after
comparisons is available in the portfolio: see
:doc:`doc_optimization_case`.

## 7 Version History and Rollback

Every page exposes **Version History** (top-right). To roll back, run
`git revert <commit>` and submit it through the normal review flow; the site
restores automatically after merge.

## 8 FAQ

**Q1: The pipeline rejects my submission with "missing metadata".**
Check that all five required fields (`title`, `owner`, `version`, `status`,
`reviewers`) are present in the YAML header.

**Q2: Images render locally but not on the published site.**
Place images under `docs/_static/` and reference them with relative paths.
Absolute or drive-letter paths are rejected by the pipeline.

**Q3: I cannot find an older document.**
It may have been archived. Search the site first; if it is not found, check
the archive section on the home page or contact the document owner.

**Q4: An urgent fix cannot wait for review.**
Use the emergency channel via the documentation administrator
(publish first, review within 24 hours). The channel is limited to one use
per person per quarter.

---

*This guide is a portfolio writing sample; commands and product behaviors are
illustrative examples. Where the deployed product differs, the built-in help
takes precedence.*
