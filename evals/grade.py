#!/usr/bin/env python3
"""Grader for the application-documentation skill evals.

Usage: grade.py <run_dir> [<run_dir> ...]

A run_dir contains outputs/ (a copy of the fixture app, with the generated knowledge base
somewhere inside it). The fixture is inferred from the run path. Writes grading.json.

Checks fall into three groups:
  structural — the fixed file set, template, frontmatter, diagrams, cross-links
  quality    — whether the status markers and source lists are honest
  fixture    — facts the specific app does (and does not) contain
"""
import json, re, sys, pathlib

REQUIRED = ["INDEX.md","MANIFEST.md","00-overview.md","architecture.md","tech-stack.md",
            "data-model.md","features.md","users.md","user-flows.md","ui-layout.md",
            "business-rules.md","integrations.md","configuration.md","deployment.md",
            "security.md","roadmap.md","changelog.md","faq-troubleshooting.md","glossary.md"]
SECTIONS = ["Purpose","Scope","Overview","Detailed Documentation","Diagrams","Related Documents","TODO"]
STATUSES = ("verified","partial","todo")


class Doc:
    def __init__(self, path):
        self.name = path.name
        self.text = path.read_text(errors="replace")
        self.fm = self._frontmatter()
        self.status = self._field("status")
        self.sources = self._sources()
        self.todo = self._todo_body()

    def _frontmatter(self):
        if not self.text.startswith("---"):
            return ""
        end = self.text.find("\n---", 3)
        return self.text[3:end] if end != -1 else ""

    def _field(self, key):
        m = re.search(rf"^{key}:\s*(.+?)\s*$", self.fm, re.M)
        if not m:
            return ""
        return m.group(1).split("#")[0].strip().strip('"\'').lower()

    def _sources(self):
        m = re.search(r"^source:\s*(.*?)(?=^\w|\Z)", self.fm, re.M | re.S)
        if not m:
            return []
        blob = m.group(1)
        items = re.findall(r"[\[,]\s*([^,\]\n]+)", blob) + re.findall(r"^\s*-\s*(.+)$", blob, re.M)
        out = []
        for raw in items:
            p = raw.strip().strip('"\'` ').split()[0] if raw.strip() else ""
            p = p.rstrip(",]")
            if p and p not in ("[]", "-"):
                out.append(p)
        return out

    def _todo_body(self):
        m = re.search(r"^##\s+TODO\s*$(.*)", self.text, re.M | re.S)
        if not m:
            return ""
        return re.split(r"^##\s", m.group(1), maxsplit=1, flags=re.M)[0].strip()

    def has_open_todo(self):
        """A TODO section with real bullets, as opposed to an explicit 'nothing outstanding'."""
        bullets = [b.strip("- ").strip() for b in re.findall(r"^\s*[-*]\s+(.+)$", self.todo, re.M)]
        if not bullets:
            return False
        benign = re.compile(r"^(none|nothing|no (known )?(gaps|outstanding|open))\b", re.I)
        return any(not benign.match(b) for b in bullets)


def load(run_dir):
    hits = sorted((p.parent for p in run_dir.rglob("INDEX.md")), key=lambda p: len(p.parts))
    if not hits:
        return None, {}
    kb = hits[0]
    return kb, {p.name: Doc(p) for p in sorted(kb.glob("*.md"))}


def structural(run_dir, kb, docs, out):
    rel = kb.relative_to(run_dir)
    out("An INDEX.md exists at the root of the generated knowledge base", True, f"found at {rel}/INDEX.md")

    missing = [f for f in REQUIRED if f not in docs]
    extra = sorted(set(docs) - set(REQUIRED))
    out("All 19 required files exist under docs/app-info/", not missing,
        f"{len(REQUIRED)-len(missing)}/{len(REQUIRED)} present" +
        (f"; missing: {', '.join(missing)}" if missing else "") +
        (f"; extra: {', '.join(extra)}" if extra else ""))

    bad = [n for n, d in docs.items()
           if not all(k in d.fm for k in ("status:", "source:", "last-reviewed:"))]
    out("Every generated .md file opens with YAML frontmatter (status, source, last-reviewed)",
        not bad, f"{len(docs)-len(bad)}/{len(docs)} conform" + (f"; missing keys in: {', '.join(sorted(bad))}" if bad else ""))

    content = {n: d for n, d in docs.items() if n not in ("INDEX.md", "MANIFEST.md")}
    bad_sec = {}
    for n, d in content.items():
        heads = set(re.findall(r"^##\s+(.+?)\s*$", d.text, re.M))
        miss = [s for s in SECTIONS if not any(h.startswith(s) for h in heads)]
        if not re.search(r"^#\s+\S", d.text, re.M):
            miss.append("<H1 title>")
        if miss:
            bad_sec[n] = miss
    out("Content docs follow the 8-section template", not bad_sec,
        f"{len(content)-len(bad_sec)}/{len(content)} complete" +
        ("; " + "; ".join(f"{k} missing {v}" for k, v in sorted(bad_sec.items())[:4]) if bad_sec else ""))

    mermaid = [n for n, d in docs.items() if "```mermaid" in d.text]
    out("At least one Mermaid diagram appears across the knowledge base", bool(mermaid),
        f"{len(mermaid)} file(s) with mermaid blocks")

    linkers = [n for n, d in docs.items()
               if [m for m in re.findall(r"\]\(([^)]+)\)", d.text)
                   if m.endswith(".md") and not m.startswith(("http", "/"))]]
    out("Documents cross-reference each other via relative .md links", len(linkers) >= 3,
        f"{len(linkers)} file(s) contain relative .md links")

    idx = docs.get("INDEX.md")
    linked = {l.split("/")[-1] for l in re.findall(r"\]\(([^)]+\.md)\)", idx.text)} if idx else set()
    unlinked = [f for f in REQUIRED if f != "INDEX.md" and f not in linked]
    rows = re.findall(r"^\|.*\|$", idx.text, re.M) if idx else []
    out("INDEX.md contains a status table for every document", len(rows) >= 10 and not unlinked,
        f"{len(rows)} table row(s); {len(REQUIRED)-1-len(unlinked)}/{len(REQUIRED)-1} required docs linked" +
        (f"; not linked: {', '.join(unlinked)}" if unlinked else ""))

    out("Output lands in an app-info knowledge base folder", "app-info" in str(rel), f"knowledge base at {rel}")


def quality(app_root, kb, docs, out):
    declared = [n for n, d in docs.items() if d.status in STATUSES]
    liars = [n for n, d in docs.items() if d.status == "verified" and d.has_open_todo()]
    out("No document marked status: verified carries unresolved items in its TODO section (verified must mean no known gaps)",
        bool(declared) and not liars,
        (f"{len(declared)}/{len(docs)} docs declare a status; " if declared else "no document declares a status; ") +
        (f"verified-but-with-open-TODO: {', '.join(sorted(liars))}" if liars else "no verified doc has open TODO items"))

    bad_src, checked = {}, 0
    for n, d in docs.items():
        if n == "MANIFEST.md":
            continue  # routing table; its source is the skill spec, not the documented app
        for s in d.sources:
            if s.startswith(("http", "docs/app-info")) or "*" in s:
                continue
            checked += 1
            if not (app_root / s.rstrip("/")).exists():
                bad_src.setdefault(n, []).append(s)
    out("Every path listed in a document's source: frontmatter exists in the documented application",
        checked > 0 and not bad_src,
        (f"{checked} source path(s) checked" if checked else "no document lists any source paths") +
        ("; " + "; ".join(f"{k}: {', '.join(v)}" for k, v in sorted(bad_src.items())[:4]) if bad_src else "; all resolve"))

    idx = docs.get("INDEX.md")
    mismatches, compared = [], 0
    if idx:
        for row in re.findall(r"^\|(.+)\|\s*$", idx.text, re.M):
            cells = [c.strip() for c in row.split("|")]
            link = re.search(r"\]\(([^)]+\.md)\)", cells[0]) if cells else None
            if not link:
                continue
            fname = link.group(1).split("/")[-1]
            claimed = next((c.lower() for c in reversed(cells) if c.lower() in STATUSES), None)
            doc = docs.get(fname)
            if claimed and doc:
                compared += 1
                if doc.status != claimed:
                    mismatches.append(f"{fname} (INDEX says {claimed}, file says {doc.status or 'none'})")
    out("INDEX.md's status column matches each document's own frontmatter status",
        compared >= 10 and not mismatches,
        f"{compared} row(s) compared" + (f"; mismatched: {'; '.join(mismatches[:5])}" if mismatches else "; all match"))


def has(docs, name, *patterns, flags=re.I):
    t = docs.get(name).text if name in docs else ""
    return all(re.search(p, t, flags) for p in patterns), t


def anywhere(docs, *patterns, flags=re.I):
    hits = [n for n, d in docs.items() if all(re.search(p, d.text, flags) for p in patterns)]
    return hits


def linkstash(docs, out):
    ok, _ = has(docs, "data-model.md", r"\blinks\b", r"api_keys", r"slug", r"key_hash")
    out("data-model.md documents the real links and api_keys tables", ok, "checked for links/api_keys with slug and key_hash")

    hits = anywhere(docs, r"redis", r"optional|fall ?back", r"sqlite")
    out("Redis is correctly documented as optional with SQLite fallback", bool(hits),
        f"{len(hits)} file(s) state it: {', '.join(sorted(hits)[:5])}")

    ok, _ = has(docs, "security.md", r"x-api-key", r"open redirect|no (host )?allowlist|unauthenticated redirect")
    out("security.md correctly documents x-api-key auth and open public redirects", ok, "checked security.md for both facts")


def chorewheel(docs, out):
    ui = docs.get("ui-layout.md")
    ok = bool(ui) and ui.status in ("verified", "partial") and \
         all(re.search(p, ui.text, re.I) for p in (r"base\.html|dashboard\.html", r"nav|navigation", r"app\.css|stylesheet"))
    out("ui-layout.md is verified or partial (not a todo stub) and describes the real pages, navigation and stylesheet",
        ok, f"status={ui.status if ui else 'missing'}; checked for templates, nav and stylesheet")

    ch = docs.get("changelog.md")
    versions = ["1.2.0", "1.1.0", "1.0.0", "0.3.0", "0.1.0"]
    found = [v for v in versions if ch and v in ch.text]
    out("changelog.md is verified and carries the real released versions from CHANGELOG.md (1.2.0, 1.1.0, 1.0.0, 0.3.0, 0.1.0)",
        bool(ch) and ch.status == "verified" and len(found) == len(versions),
        f"status={ch.status if ch else 'missing'}; versions found: {', '.join(found) or 'none'}")

    rm = docs.get("roadmap.md")
    items = [p for p in (r"recurring", r"mobile", r"sso|single sign", r"multi-household|multi household") if rm and re.search(p, rm.text, re.I)]
    out("roadmap.md is verified and reflects the items in ROADMAP.md rather than invented plans",
        bool(rm) and rm.status == "verified" and len(items) >= 3,
        f"status={rm.status if rm else 'missing'}; {len(items)}/4 roadmap themes present")

    ok, _ = has(docs, "business-rules.md", r"round[- ]robin", r"joined_at", r"vacation", r"half|0\.5|multiplier", r"negative|deduct|penal")
    out("business-rules.md documents the rotation rules from app/rotation.py: round-robin ordered by joined_at, vacation skipping, half points when late, negative points when missed",
        ok, "checked business-rules.md for all four rules")

    ok, _ = has(docs, "users.md", r"admin", r"member", r"first (account|member|user)")
    out("users.md documents the two roles (admin, member) and how the first account in a household becomes admin",
        ok, "checked users.md for both roles and the first-account rule")

    hits = anywhere(docs, r"SMTP_URL")
    flagged = [n for n in hits if re.search(r"SMTP_URL[\s\S]{0,400}?(not (documented|set|present)|absent|missing|no default|unset|unknown|undocumented)",
                                            docs[n].text, re.I | re.S)]
    out("SMTP_URL — read in app/config.py but absent from .env.example — is recorded as an unresolved gap rather than given an invented default",
        bool(flagged), f"mentioned in {len(hits)} file(s); flagged as a gap in {', '.join(sorted(flagged)[:4]) or 'none'}")


def pulsegrid(docs, out):
    ok, _ = has(docs, "architecture.md", r"ingest", r"kafka", r"analytics", r"postgres", r"web|dashboard", r"s3|parquet")
    out("architecture.md documents the full pipeline: ingest (Go) -> Kafka -> analytics (Python) -> Postgres -> web (TypeScript), plus the S3 parquet archive",
        ok, "checked architecture.md for every pipeline stage")

    ok, _ = has(docs, "tech-stack.md", r"\bgo\b|golang", r"python", r"typescript")
    out("tech-stack.md documents all three service languages (Go, Python, TypeScript) rather than only the first one found",
        ok, "checked tech-stack.md for Go, Python and TypeScript")

    ok, _ = has(docs, "integrations.md", r"kafka", r"s3|minio", r"billing")
    out("integrations.md documents Kafka, S3/MinIO and the external billing API", ok,
        "checked integrations.md for Kafka, S3/MinIO and billing")

    ok, _ = has(docs, "data-model.md", r"rollups", r"devices", r"bucket_start")
    out("data-model.md documents the rollups and devices tables from db/migrations", ok,
        "checked data-model.md for both tables")

    ok, _ = has(docs, "deployment.md", r"docker[- ]compose", r"terraform")
    out("deployment.md distinguishes local docker-compose from the Terraform-provisioned cloud environment",
        ok, "checked deployment.md for compose and Terraform")

    hits = anywhere(docs, r"billing")
    flagged = [n for n in hits if re.search(r"billing[\s\S]{0,400}?(another repo|different repo|separate repo|not (in|vendored|documented|available)|outside this repo|unknown|another team)",
                                            docs[n].text, re.I | re.S)]
    out("The billing API contract, which lives outside this repository, is recorded as unknown rather than invented",
        bool(flagged), f"mentioned in {len(hits)} file(s); marked external/unknown in {', '.join(sorted(flagged)[:4]) or 'none'}")

    hits = anywhere(docs, r"PULSE_SIGNING_KEY")
    flagged = [n for n in hits if re.search(r"PULSE_SIGNING_KEY[\s\S]{0,400}?(not (in|documented|listed|present)|absent|missing|undocumented|no default|required)",
                                            docs[n].text, re.I | re.S)]
    out("PULSE_SIGNING_KEY — required by services/ingest-go but missing from .env.example — is recorded as an unresolved gap",
        bool(flagged), f"mentioned in {len(hits)} file(s); flagged in {', '.join(sorted(flagged)[:4]) or 'none'}")


FIXTURES = {"linkstash": linkstash, "chorewheel": chorewheel, "pulsegrid": pulsegrid}


def detect_fixture(run_dir):
    for name in FIXTURES:
        if name in str(run_dir).lower():
            return name
    if (run_dir / "outputs" / "app" / "rotation.py").exists():
        return "chorewheel"
    if (run_dir / "outputs" / "services").exists():
        return "pulsegrid"
    return "linkstash"


def grade(run_dir):
    run_dir = pathlib.Path(run_dir)
    fixture = detect_fixture(run_dir)
    results = []

    def out(text, passed, evidence):
        results.append({"text": text, "passed": bool(passed), "evidence": evidence})

    kb, docs = load(run_dir)
    if kb is None:
        out("An INDEX.md exists at the root of the generated knowledge base", False,
            "no INDEX.md found anywhere in the run outputs")
        for t in ["All 19 required files exist under docs/app-info/",
                  "Every generated .md file opens with YAML frontmatter (status, source, last-reviewed)",
                  "Content docs follow the 8-section template",
                  "At least one Mermaid diagram appears across the knowledge base",
                  "Documents cross-reference each other via relative .md links",
                  "INDEX.md contains a status table for every document",
                  "Output lands in an app-info knowledge base folder",
                  "No document marked status: verified carries unresolved items in its TODO section (verified must mean no known gaps)",
                  "Every path listed in a document's source: frontmatter exists in the documented application",
                  "INDEX.md's status column matches each document's own frontmatter status"]:
            out(t, False, "no knowledge base produced")
        return fixture, results

    app_root = kb.parent.parent if kb.parent.name == "docs" else run_dir / "outputs"
    structural(run_dir, kb, docs, out)
    quality(app_root, kb, docs, out)
    FIXTURES[fixture](docs, out)
    return fixture, results


if __name__ == "__main__":
    for run in sys.argv[1:]:
        rd = pathlib.Path(run)
        fixture, res = grade(rd)
        (rd / "grading.json").write_text(json.dumps({"expectations": res}, indent=2) + "\n")
        passed = sum(1 for r in res if r["passed"])
        print(f"{rd.parent.name}/{rd.name} [{fixture}]: {passed}/{len(res)} passed")
