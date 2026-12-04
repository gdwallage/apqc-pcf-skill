#!/usr/bin/env python3
"""APQC PCF toolkit: look up, search, validate, roll up, export and draw the framework.

Reads the cached datasets in ../data (see frameworks.json). Nothing here fetches from the web.
Run `python pcf.py --help` or `python pcf.py <command> --help`.
"""
import argparse, csv, json, math, re, sys
from collections import defaultdict, Counter
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
LEVELS = {1: "Category", 2: "Process Group", 3: "Process", 4: "Activity", 5: "Task", 6: "Sub-task (level 6)"}


def lvl(n):
    return LEVELS.get(n, f"Level {n}")


# ----------------------------------------------------------------------------- data
class Framework:
    def __init__(self, path, entry):
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
        self.meta, self.entry = raw["meta"], entry
        self.nodes = raw["nodes"]
        self.by_num = {n["num"]: n for n in self.nodes}
        self.by_id = defaultdict(list)
        self.kids = defaultdict(list)
        for n in self.nodes:
            if n.get("pcf_id"):
                self.by_id[n["pcf_id"]].append(n)
            if n["parent"]:
                self.kids[n["parent"]].append(n)
        self.label = f'{self.meta["name"]} v{self.meta["version"]}'
        self.max_level = max(n["level"] for n in self.nodes)
        oc = self.meta.get("operating_categories", 6)
        self.operating = None if oc is None else int(oc)         # None: the edition does not state an operating/support split

    def resolve(self, ref):
        """Accept '9.2.1', '9', '9.0', '10743'. Returns list of nodes (shared IDs can return several)."""
        ref = str(ref).strip().rstrip(".")
        if ref in self.by_id:                      # 5-digit APQC IDs and any local IDs
            return list(self.by_id[ref])
        if re.fullmatch(r"\d{1,2}", ref):
            ref = ref + ".0"
        n = self.by_num.get(ref)
        return [n] if n else []

    def path(self, node):
        out, cur = [], node
        while cur:
            out.append(cur)
            cur = self.by_num.get(cur["parent"]) if cur["parent"] else None
        return list(reversed(out))

    def descendants(self, node, depth=None):
        res = []
        def walk(n, d):
            for k in self.kids.get(n["num"], []):
                res.append(k)
                if depth is None or d + 1 < depth:
                    walk(k, d + 1)
        walk(node, 0)
        return res

    def title(self, n):
        return n.get("name_clean") or n["name"]

    def notice(self):
        """APQC attribution, plus the derivative notice for locally built frameworks (must travel with every output)."""
        a = self.meta.get("attribution", "")
        d = self.meta.get("derivative_notice")
        return f"{a} {d}".strip() if d else a

    def short(self):
        """Short label used in reference tags: '' for cross-industry, else the industry (or id) name."""
        if self.meta.get("kind") == "cross-industry":
            return ""
        return (self.meta.get("industry") or self.meta["framework_id"].replace("apqc-pcf-", "").replace("-", " ")).strip()

    def tag_prefix(self):
        if self.meta.get("kind") == "custom":
            return f'Derived PCF {self.meta["framework_id"]} v{self.meta["version"]}'
        sh = self.short()
        return f'APQC PCF{(" " + sh) if sh else ""} v{self.meta["version"]}'


def load_config():
    """Framework-selection settings: shipped data/config.json, then ./pcf_custom/config.json (or $PCF_CUSTOM_DIR), then environment.
    ask_for_framework: whether the assistant should ask which industry applies when the user has not said.
    default_framework: framework used when none is named (null = cross-industry).  suggest: frameworks offered first when asking."""
    import os
    cfg = {"ask_for_framework": True, "default_framework": None, "suggest": []}
    sources = []
    paths = [DATA / "config.json"] + [d / "config.json" for d in custom_dirs()]
    for p in paths:
        try:
            if p.exists():
                cfg.update({k: v for k, v in json.loads(p.read_text(encoding="utf-8")).items() if k in cfg}); sources.append(str(p))
        except Exception:
            pass
    if os.environ.get("PCF_FRAMEWORK"):
        cfg["default_framework"] = os.environ["PCF_FRAMEWORK"]; sources.append("env PCF_FRAMEWORK")
    if os.environ.get("PCF_ASK_FRAMEWORK"):
        cfg["ask_for_framework"] = os.environ["PCF_ASK_FRAMEWORK"].strip().lower() in ("1", "true", "yes", "on"); sources.append("env PCF_ASK_FRAMEWORK")
    cfg["_sources"] = sources
    return cfg


def custom_dirs():
    import os
    dirs = []
    if os.environ.get("PCF_CUSTOM_DIR"):
        dirs.append(Path(os.environ["PCF_CUSTOM_DIR"]))
    dirs.append(Path.cwd() / "pcf_custom")
    return dirs


def registry():
    """Shipped frameworks plus any locally built ones (./pcf_custom or $PCF_CUSTOM_DIR)."""
    reg = json.loads((DATA / "frameworks.json").read_text())
    seen_dirs = set()
    for d in custom_dirs():
        d = d.resolve()
        if d in seen_dirs:
            continue
        seen_dirs.add(d)
        p = d / "frameworks.json"
        if p.exists():
            for e in json.loads(p.read_text()):
                e = dict(e); e["file"] = str((d / e["file"]).resolve()); e["_custom"] = True
                reg.append(e)
    return reg


def pick_entry(reg, framework=None, version=None):
    """framework may be 'id', 'id@version', a short name ('banking', 'upstream'), or part of the industry name."""
    cand = [e for e in reg if e.get("status") == "loaded"]
    if framework and "@" in framework:
        framework, version = framework.split("@", 1)
    if framework:
        f = framework.lower().strip()
        exact = [e for e in cand if e["id"].lower() in (f, "apqc-pcf-" + f)]
        if not exact:
            exact = [e for e in cand if f in e["id"].lower() or f in (e.get("industry") or "").lower()]
        if len({e["id"] for e in exact}) > 1:
            sys.exit(f"'{framework}' is ambiguous: " + ", ".join(sorted({e['id'] for e in exact})))
        cand = exact
    if version:
        cand = [e for e in cand if e["version"] == version]
    if not cand:
        ids = ", ".join(f'{e["id"]}@{e["version"]}' for e in reg)
        sys.exit(f"No loaded framework matches '{framework or ''}{('@' + version) if version else ''}'. Registry: {ids}")
    if not framework:
        cx = [e for e in cand if e.get("kind") == "cross-industry"]
        cand = cx or cand
    key = lambda e: [int(x) if x.isdigit() else 0 for x in re.split(r"[.\-]", e["version"])]
    return sorted(cand, key=key)[-1]


def load(framework=None, version=None):
    if framework and framework.endswith(".json") and Path(framework).exists():
        return Framework(Path(framework), {"id": "file", "version": "?", "file": framework})
    if not framework:
        d = load_config().get("default_framework")
        if d:
            try:
                framework = d
                pick_entry(registry(), framework, version)
            except SystemExit:
                sys.stderr.write(f"warning: configured default framework '{d}' is not loaded; using cross-industry\n"); framework = None
    entry = pick_entry(registry(), framework, version)
    path = Path(entry["file"]) if Path(entry["file"]).is_absolute() else DATA / entry["file"]
    return Framework(path, entry)


def fmt(n, ids=True, clean=True):
    nm = (n.get("name_clean") or n["name"]) if clean else n["name"]
    return f'{n["num"]}  {nm}' + (f'  ({n["pcf_id"] or "no ID"})' if ids else "")


def tag(fw, n):
    """Canonical reference tag for documentation fields / sidecars."""
    return f'{fw.tag_prefix()} {n["num"]} [{n["pcf_id"] or "no-id"}] {fw.title(n)}'


# ----------------------------------------------------------------------------- search
SYN = {"ap": ["accounts", "payable"], "ar": ["accounts", "receivable"], "hr": ["human", "resources"],
       "kpi": ["measures", "performance", "indicators"], "kpis": ["measures", "performance", "indicators"],
       "grc": ["governance", "risk", "compliance"], "itsm": ["service", "management", "it"],
       "p2p": ["procure", "purchase", "payable"], "o2c": ["order", "customer", "invoice", "receivable"],
       "r2r": ["general", "accounting", "reporting"], "sla": ["service", "level", "agreement"],
       "rfp": ["request", "proposal"], "bcp": ["business", "continuity"], "dr": ["recovery"],
       "ehs": ["environmental", "health", "safety"], "esg": ["sustainability"], "erm": ["enterprise", "risk"],
       "kyc": ["customer", "credit", "account", "applications"], "cx": ["customer", "experience"],
       "onboard": ["onboarding"], "hire": ["recruit", "select", "candidates"], "invoice": ["invoice", "billing", "bill"],
       "payroll": ["payroll", "pay"], "incident": ["incident", "issues", "problems"], "ticket": ["requests", "issues", "incident"],
       "helpdesk": ["user", "support", "issues"], "complaint": ["complaints"], "vendor": ["supplier", "suppliers"],
       "procurement": ["procure", "sourcing", "purchasing", "suppliers"], "budget": ["budget", "budgeting", "planning"],
       "change": ["change"], "cmdb": ["configuration", "asset", "records"], "audit": ["audit", "audits", "auditing"],
       "overdue": ["delinquent", "collections"], "chase": ["delinquent", "collections"], "dunning": ["delinquent", "collections"],
       "collect": ["collections"], "debt": ["delinquent", "collections"], "refund": ["adjustments", "returns"],
       "return": ["returns"], "returns": ["returns", "return"], "recruit": ["recruit", "source", "candidates"],
       "forecast": ["forecast", "forecasts"], "onboarding": ["onboarding"], "offboard": ["offboarding", "separation"],
       "leaver": ["separation", "offboarding"], "joiner": ["onboarding", "hire"], "mover": ["promotion", "redeploy"],
       "patch": ["maintenance", "remediation"], "vulnerability": ["threats", "risk", "security"], "cyber": ["security", "threat"],
       "backup": ["backup", "recovery"], "demand": ["demand", "forecast"], "warehouse": ["warehousing", "inventory"],
       "shipping": ["ship", "transport", "delivery"], "refund": ["adjustments", "returns"], "kyc": ["customer", "account", "applications"],
       "contract": ["contracts", "agreements"], "onboard": ["onboarding"],
       "close": ["period", "adjustments", "reconcile", "ledger"], "closing": ["period", "adjustments", "reconcile", "ledger"],
       "month": ["period"], "monthly": ["period"], "disaster": ["continuity", "resilience", "recovery"],
       "patch": ["maintenance", "remediation", "service", "solution"], "patching": ["maintenance", "remediation", "service", "solution"],
       "vulnerability": ["threats", "security", "assessments", "risk"], "vulnerabilities": ["threats", "security", "assessments", "risk"],
       "gdpr": ["privacy", "data", "protection"], "privacy": ["privacy", "data", "protection"], "board": ["board", "directors"],
       "pen": ["penetration"], "pentest": ["penetration", "testing"], "mfa": ["multi", "factor", "authentication"],
       "sso": ["single", "sign", "federation"], "sox": ["internal", "controls"], "esg": ["sustainability", "reporting"],
       "okr": ["objectives", "measures"], "roadmap": ["roadmap", "plan"]}
STOP = {"the", "a", "an", "of", "to", "and", "or", "for", "in", "on", "with", "by", "our", "we", "is", "are", "how", "do",
        "management", "manage", "managing", "process", "processes", "programme", "program", "handling"}


# The PCF is written in US English; normalise common British spellings in queries.
UKUS = {"licence": "license", "licences": "licenses", "organisation": "organization", "organisations": "organizations",
        "organisational": "organizational", "programme": "program", "programmes": "programs", "centre": "center", "centres": "centers",
        "prioritise": "prioritize", "prioritisation": "prioritization", "analyse": "analyze", "analysing": "analyzing", "behaviour": "behavior",
        "catalogue": "catalog", "optimise": "optimize", "optimisation": "optimization", "minimise": "minimize", "utilisation": "utilization",
        "standardise": "standardize", "recognise": "recognize", "authorise": "authorize", "authorisation": "authorization", "cheque": "check",
        "cheques": "checks", "labour": "labor", "favour": "favor", "colour": "color", "defence": "defense", "judgement": "judgment",
        "enquiry": "inquiry", "enquiries": "inquiries", "stocktake": "inventory", "sustainability": "sustainability", "fulfil": "fulfill",
        "fulfilment": "fulfillment", "modelling": "modeling", "travelling": "traveling", "cancelled": "canceled", "instalment": "installment"}


def stem(w):
    for suf in ("ations", "ation", "ings", "ing", "ies", "ed", "es", "s"):
        if len(w) > len(suf) + 3 and w.endswith(suf):
            w = w[: -len(suf)] + ("y" if suf == "ies" else "")
            break
    return w.rstrip("ei") if len(w) > 5 else w          # reconciliation / reconcile -> reconcil


def toks(s):
    return [UKUS.get(w, w) for w in re.findall(r"[a-z0-9]+", s.lower()) if w not in STOP]


def search(fw, query, n=15, levels=None, cat=None, scope=None):
    q = []
    for w in toks(query):
        q.append(w)
        q.extend(SYN.get(w, []))
    qs = [stem(w) for w in q]
    qset = set(qs)
    phrase = " ".join(toks(query))
    base = (fw.resolve(scope) or [None])[0] if scope else None
    pool = fw.descendants(base) + [base] if base else fw.nodes
    scored = []
    anc_cache = {}
    for node in pool:
        if levels and node["level"] not in levels:
            continue
        if cat and node["num"].split(".")[0] != str(cat):
            continue
        nt = [stem(w) for w in toks(fw.title(node))]
        if not nt:
            continue
        hit = sum(1 for w in qset if w in nt)
        if hit == 0:
            continue
        # ancestors give context, at lower weight
        if node["num"] not in anc_cache:
            anc = [stem(w) for a in fw.path(node)[:-1] for w in toks(fw.title(a))]
            anc_cache[node["num"]] = set(anc)
        ctx = sum(1 for w in qset if w in anc_cache[node["num"]] and w not in nt)
        score = hit * 3 + ctx * 0.6
        score += 4 if phrase and phrase in " ".join(toks(fw.title(node))) else 0
        score -= 0.15 * len(nt)                      # prefer tight matches over long names
        score += 0.4 * hit / len(qset)               # coverage of the query
        scored.append((score, node))
    scored.sort(key=lambda x: (-x[0], x[1]["level"]))
    return scored[:n]


# ----------------------------------------------------------------------------- commands
def cmd_info(a):
    reg = registry()
    print(f"Registered frameworks ({len(reg)}):")
    print(f"  {'id@version':<44} {'kind':<14} {'nodes':>5} {'cats':>4} {'levels':>6}  notes")
    for e in reg:
        try:
            m = json.loads((DATA / e["file"]).read_text(encoding="utf-8"))["meta"] if not Path(e["file"]).is_absolute() else json.loads(Path(e["file"]).read_text())["meta"]
        except Exception as ex:
            print(f"  {e['id']+'@'+e['version']:<44} UNREADABLE ({ex})"); continue
        notes = []
        if m.get("definitions"): notes.append("definitions")
        if m.get("aligned_to"): notes.append("aligned to " + m["aligned_to"])
        if m.get("origin") == "local-derived": notes.append("derived from " + str(m.get("base", {}).get("id")) + (" (draft)" if m.get("status_note") else ""))
        print(f"  {e['id']+'@'+e['version']:<44} {e.get('kind',''):<14} {m['total']:>5} {m['categories']:>4} {max(int(k) for k in m['counts']):>6}  {'; '.join(notes)}")
    fw = load(a.framework, a.version)
    m = fw.meta
    print(f'\nSelected dataset: {fw.label}  ({m.get("publisher","")}, {m.get("published","")})')
    print(f'Source: {m.get("source_document","-")}\nSHA-256: {m.get("source_sha256","-")}\nContent: {m.get("content","")}')
    print("Counts by level:", {lvl(int(k)): v for k, v in m["counts"].items()}, "total", m["total"])
    if m.get("contributors"): print("Contributors:", "; ".join(m["contributors"]), "| aligned to:", m.get("aligned_to"))
    fl = [n for n in fw.nodes if n.get("flags")]
    print(f"{len(fl)} nodes carry source-quirk flags (see references/source-quirks.md).")


_NACE_DEFS = None


def _nace_definition(pcf_id):
    """Definition text for an ID from the NACE corrosion edition (the only loaded source with definitions), or None."""
    global _NACE_DEFS
    if _NACE_DEFS is None:
        _NACE_DEFS = {}
        for e in registry():
            if e["id"] == "apqc-pcf-corrosion-nace":
                for n in _fw_from_entry(e).nodes:
                    if n.get("pcf_id") and n.get("definition"):
                        _NACE_DEFS.setdefault(n["pcf_id"], n["definition"])
    return _NACE_DEFS.get(pcf_id)


def show_node(fw, n, a):
    print("  >  ".join(f'{p["num"]} {fw.title(p)}' for p in fw.path(n)))
    print(f'{fmt(n)}   [Level {n["level"]}: {lvl(n["level"])}]')
    if n.get("name_clean"):
        print(f'  printed in source as: "{n["name"]}"')
    for f in n.get("flags", []):
        print(f"  ! {f}")
    if n.get("definition"):
        print("  definition (" + ("as printed in " + fw.meta["framework_id"]) + "): " + n["definition"].replace("\n\n", "\n  "))
    elif n.get("pcf_id") and fw.meta.get("framework_id") != "apqc-pcf-corrosion-nace":
        d = _nace_definition(n["pcf_id"])
        if d:
            print("  definition (via the NACE corrosion edition, matched on ID; APQC-style wording from the v7.2.1 era, may carry corrosion-specific phrasing; "
                  "the element's meaning in this framework may differ if its name changed): " + d.replace("\n\n", "\n  "))
    for note in n.get("industry_notes", []):
        print("  industry note: " + note)
    kids = fw.kids.get(n["num"], [])
    if kids:
        print(f"  children ({len(kids)}):")
        for k in kids:
            print("   ", fmt(k))
    print(f'  tag: {tag(fw, n)}')


def cmd_show(a):
    fw = load(a.framework, a.version)
    rc = 0
    for ref in a.refs:
        nodes = fw.resolve(ref)
        if not nodes:
            print(f"NOT FOUND: {ref} (not in {fw.label})"); rc = 1; continue
        if a.json:
            print(json.dumps([dict(n, tag=tag(fw, n)) for n in nodes], indent=1)); continue
        for n in nodes:
            show_node(fw, n, a); print()
    sys.exit(rc)


def cmd_tree(a):
    fw = load(a.framework, a.version)
    nodes = fw.resolve(a.ref) if a.ref else [None]
    if not nodes:
        sys.exit(f"NOT FOUND: {a.ref}")
    root = nodes[0]
    top = [n for n in fw.nodes if n["level"] == 1] if root is None else [root]
    for t in top:
        base = t["level"]
        print(fmt(t, a.ids))
        for d in fw.descendants(t, a.depth):
            print("  " * (d["level"] - base) + fmt(d, a.ids))


def cmd_search(a):
    fw = load(a.framework, a.version)
    levels = {int(x) for x in a.level.split(",")} if a.level else None
    res = search(fw, a.query, a.n, levels, a.cat, a.scope)
    if a.json:
        print(json.dumps([dict(score=round(s, 2), **n, breadcrumb=" > ".join(p["num"] for p in fw.path(n))) for s, n in res], indent=1)); return
    if not res:
        print("No matches. Try other nouns/verbs (PCF uses verb-noun names), widen --level, or drop --cat."); return
    for s, n in res:
        crumbs = " > ".join(f'{p["num"]} {fw.title(p)}' for p in fw.path(n)[:-1])
        print(f'{s:5.1f}  L{n["level"]}  {fmt(n)}\n         in: {crumbs}')


REF_RE = re.compile(r"(?:APQC[ \t]+)?(?:Derived[ \t]+)?PCF(?:[ \t]+(?P<lab>[A-Z][A-Za-z ,&/()-]{1,70}?|[a-z][a-z0-9]+(?:-[a-z0-9]+)+))?(?:[ \t]+v(?P<ver>\d+(?:\.\d+)*))?[ \t]+(?P<num>\d{1,2}(?:\.\d+)+)[ \t]*(?:\[(?P<id>[\w-]{3,})\])?[ \t]*(?P<name>[^\n<\"\\]*)")


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def check_ref(fw, num, pid, name, ver, where):
    """Return list of (severity, message)."""
    out = []
    n = fw.by_num.get(num)
    if ver and ver != fw.meta["version"]:
        out.append(("WARN", f'{where}: tagged v{ver} but loaded dataset is v{fw.meta["version"]} (numbers may differ; trust the 5-digit ID)'))
    if not n:
        out.append(("ERROR", f"{where}: number {num} does not exist in {fw.label}"))
        if pid and pid != "no-id" and fw.by_id.get(pid):
            out.append(("HINT", f'{where}: ID {pid} is {fmt(fw.by_id[pid][0])} in {fw.label}'))
        return out
    if pid and pid != "no-id" and pid != (n.get("pcf_id") or ""):
        out.append(("ERROR", f'{where}: {num} is ID {n.get("pcf_id") or "(none)"} ({fw.title(n)}), not {pid}'))
    if name:
        nm = norm(name)
        if nm and nm not in (norm(n["name"]), norm(fw.title(n))) and not norm(fw.title(n)).startswith(nm[:25]):
            out.append(("WARN", f'{where}: name "{name.strip()}" differs from PCF "{fw.title(n)}" (fine if intentional: keep org wording, keep PCF wording in the tag)'))
    if not out:
        out.append(("OK", f"{where}: {fmt(n)}"))
    return out


def walk_json(o, fn, path="$"):
    if isinstance(o, dict):
        fn(o, path)
        for k, v in o.items():
            walk_json(v, fn, f"{path}.{k}")
    elif isinstance(o, list):
        for i, v in enumerate(o):
            walk_json(v, fn, f"{path}[{i}]")


def _norm_label(x):
    return re.sub(r"[^a-z0-9]+", " ", (x or "").lower()).strip()


class _FwCache:
    def __init__(self, default):
        self.default, self.cache = default, {}
        self.reg = [e for e in registry() if e.get("status", "loaded") == "loaded"]

    def get(self, entry):
        k = (entry["id"], entry["version"], entry["file"])
        if k not in self.cache:
            self.cache[k] = _fw_from_entry(entry) if "_custom" in entry or True else None
        return self.cache[k]

    def pick(self, label, ver):
        """Return (framework, warning_or_None)."""
        d = self.default
        if label:
            f = _norm_label(label)
            cand = [e for e in self.reg if _norm_label(e.get("industry")) == f or _norm_label(e["id"].replace("apqc-pcf-", "")) == f or _norm_label(e["id"]) == f]
            if not cand:
                words = set(f.split())
                cand = [e for e in self.reg if words and words <= set((_norm_label(e.get("industry")) + " " + _norm_label(e["id"].replace("apqc-pcf-", ""))).split())]
            ids = {e["id"] for e in cand}
            if len(ids) > 1:
                return None, f"label '{label}' matches several frameworks ({', '.join(sorted(ids))}); use the full tag from pcf.py show"
            if not cand:
                return d, f"label '{label}' matches no loaded framework; checked against {d.label}"
            if ver:
                vc = [e for e in cand if e["version"] == ver]
                if vc: return self.get(vc[0]), None
                return self.get(sorted(cand, key=lambda e: e["version"])[-1]), f"tagged '{label}' v{ver} but only v{', v'.join(sorted(e['version'] for e in cand))} is loaded"
            return self.get(sorted(cand, key=lambda e: e["version"])[-1]), None
        if ver and ver != d.meta["version"]:
            vc = [e for e in self.reg if e["id"] == d.meta["framework_id"] and e["version"] == ver]
            if vc: return self.get(vc[0]), None
            return d, f"tagged v{ver} but loaded dataset is v{d.meta['version']} (numbers may differ; trust the 5-digit ID)"
        return d, None


def cmd_validate(a):
    default = load(a.framework, a.version)
    cache = _FwCache(default)
    errors = warns = oks = 0
    for f in a.files:
        p = Path(f)
        if not p.exists():
            print(f"ERROR {f}: file not found"); errors += 1; continue
        text = p.read_text(encoding="utf-8", errors="replace")
        msgs = []
        if p.suffix.lower() == ".json":
            try:
                obj = json.loads(text)
            except Exception as e:
                print(f"ERROR {f}: invalid JSON ({e})"); errors += 1; continue
            fv = (obj.get("framework_versions", {}) or {}).get("apqc_pcf", {}) if isinstance(obj, dict) else {}
            side_ver, side_fw = (fv or {}).get("version"), (fv or {}).get("framework")
            def visit(d, path):
                hid = d.get("hierarchy_id") or d.get("pcf")
                if not hid: return
                num = re.sub(r"^(?:(?:APQC |Derived )?PCF\s*)?", "", str(hid).strip(), flags=re.I).strip().rstrip(".")
                pid = str(d.get("pcf_id")) if d.get("pcf_id") else None
                fw, warn = cache.pick(d.get("pcf_framework") or side_fw, d.get("pcf_version") or side_ver)
                if fw is None:
                    msgs.append(("ERROR", f"{f} {path}: {warn}")); return
                if warn: msgs.append(("WARN", f"{f} {path}: {warn}"))
                if num in fw.by_id and not re.fullmatch(r"\d{1,2}(\.\d+)+", num):
                    nodes = fw.resolve(num)
                    if nodes: num, pid = nodes[0]["num"], pid or nodes[0]["pcf_id"]
                if re.fullmatch(r"\d{1,2}", num): num += ".0"
                msgs.extend(check_ref(fw, num, pid, d.get("pcf_name"), None, f"{f} {path}"))
            walk_json(obj, visit)
        else:
            for m in REF_RE.finditer(text):
                line = text.count("\n", 0, m.start()) + 1
                name = re.split(r"\s{2,}|&lt;|\s*[;|]", m.group("name"))[0]
                fw, warn = cache.pick(m.group("lab"), m.group("ver"))
                where = f"{f}:{line}"
                if fw is None:
                    msgs.append(("ERROR", f"{where}: {warn}")); continue
                if warn: msgs.append(("WARN", f"{where}: {warn}"))
                msgs.extend(check_ref(fw, m.group("num"), m.group("id"), name, None, where))
        if not msgs:
            print(f"NOTE {f}: no PCF references found (expected e.g. 'APQC PCF v{default.meta['version']} 9.2.2 [10743] Invoice customer', 'APQC PCF Banking v8.0 ...', or sidecar 'hierarchy_id')")
        for sev, msg in msgs:
            if sev == "OK" and not a.verbose:
                oks += 1; continue
            print(f"{sev:5} {msg}")
            errors += sev == "ERROR"; warns += sev == "WARN"
            oks += sev == "OK"
    print(f"\n{oks} ok, {warns} warnings, {errors} errors  (default framework {default.label}; per-tag frameworks resolved from labels)")
    sys.exit(1 if errors else 0)


def read_map(path):
    p = Path(path)
    if p.suffix.lower() == ".json":
        d = json.loads(p.read_text())
        return d if isinstance(d, list) else d.get("items", [])
    if p.suffix.lower() in (".xlsx", ".xlsm"):
        import openpyxl
        ws = openpyxl.load_workbook(p, read_only=True).active
        rows = list(ws.iter_rows(values_only=True))
        hdr = [str(h or "").strip().lower() for h in rows[0]]
        return [dict(zip(hdr, r)) for r in rows[1:]]
    with open(p, newline="", encoding="utf-8-sig") as f:
        return [{(k or "").strip().lower(): v for k, v in r.items()} for r in csv.DictReader(f)]


def cmd_rollup(a):
    fw = load(a.framework, a.version)
    items = read_map(a.mapfile)
    refcols = ("pcf", "pcf_ref", "pcf_id", "hierarchy_id", "ref", "number")
    namecols = ("item", "name", "process", "title", "bpmn", "file")
    mapped = defaultdict(list); bad = []
    for it in items:
        label = next((str(it[c]) for c in namecols if it.get(c)), "(unnamed)")
        raw = next((str(it[c]) for c in refcols if it.get(c)), "")
        refs = [r.strip() for r in re.split(r"[;,|]", raw) if r.strip()]
        if not refs:
            bad.append((label, "no PCF reference")); continue
        for r in refs:
            r = re.sub(r"^PCF\s*", "", r, flags=re.I)
            nodes = fw.resolve(r)
            if not nodes: bad.append((label, f"{r} not found in {fw.label}")); continue
            mapped[nodes[0]["num"]].append(label)
    scope = (fw.resolve(a.scope) or [None])[0] if a.scope else None
    if a.scope and not scope: sys.exit(f"scope {a.scope} not found")
    groups = [n for n in (fw.descendants(scope) if scope else fw.nodes) if n["level"] == a.level]
    if scope and scope["level"] == a.level: groups = [scope]

    def covered(g):
        hits = list(mapped.get(g["num"], []))
        for d in fw.descendants(g): hits += mapped.get(d["num"], [])
        return hits
    rows = [(g, covered(g)) for g in groups]
    res = dict(framework=fw.label, level=lvl(a.level), total_groups=len(rows),
               covered_groups=sum(1 for _, h in rows if h), items=len(items),
               bad_refs=[dict(item=i, problem=p) for i, p in bad],
               groups=[dict(num=g["num"], pcf_id=g["pcf_id"], name=fw.title(g), count=len(h), items=sorted(set(h))) for g, h in rows])
    if a.format == "json":
        print(json.dumps(res, indent=1)); return
    print(f'# Coverage roll-up: {fw.label}, by {lvl(a.level)}' + (f' under {scope["num"]}' if scope else "") + "\n")
    print(f'{res["covered_groups"]} of {res["total_groups"]} {lvl(a.level).lower()}s have at least one mapped item ({len(items)} items read).\n')
    print("| Ref | PCF ID | Name | Items | Mapped to it |\n|---|---|---|---|---|")
    for g, h in rows:
        print(f'| {g["num"]} | {g["pcf_id"]} | {fw.title(g)} | {len(set(h))} | {"; ".join(sorted(set(h))[:6])}{" ..." if len(set(h))>6 else ""} |')
    if bad:
        print("\n## Items with unusable references")
        for i, p in bad: print(f"- {i}: {p}")


def cmd_export(a):
    fw = load(a.framework, a.version)
    roots = []
    for r in a.refs:
        ns = fw.resolve(r)
        if not ns: sys.exit(f"NOT FOUND: {r}")
        roots.append(ns[0])
    if not roots:
        roots = [n for n in fw.nodes if n["level"] == 1]
    sel = []
    for r in roots:
        sel.append(r)
        sel += fw.descendants(r, a.depth)
    sel = [n for n in sel if n["level"] <= a.max_level]
    top = max(5, fw.max_level)
    hdr = ["PCF number", "PCF ID", "Level", "Level name", "L1 Category", "L2 Process group", "L3 Process", "L4 Activity", "L5 Task"] + (["L6"] if top >= 6 else []) + ["Name"]
    reg = ["Process owner", "Organisation process name", "BPMN file / diagram", "Status", "Maturity", "Notes"] if a.register else []
    if a.rad:      # Concentra-style: activity type tag and RAD (Responsible / Approve / Deliver) roles
        reg += ["Activity type (strategic / operational / transactional)", "Responsible", "Approve", "Deliver"]
    if a.actions:  # Pearson-style action-item list: mapped to the PCF number, with owner, date, priority
        reg += ["Action item", "Action owner", "Due date", "Priority (high ~30d / medium ~60d / low ~90d)"]
    rows = []
    for n in sel:
        chain = fw.path(n)
        cells = [fw.title(chain[i]) if i < len(chain) else "" for i in range(top)]
        rows.append([n["num"], n["pcf_id"] or "", n["level"], lvl(n["level"]), *cells, fw.title(n), *([""] * len(reg))])
    attr = f'{fw.label}. {fw.notice()}'
    a.format = a.format or (Path(a.output).suffix.lstrip(".").lower() if a.output and Path(a.output).suffix.lower() in (".xlsx", ".csv", ".md") else "xlsx")
    out = a.output or ("pcf_export." + a.format)
    if a.format == "csv":
        with open(out, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f); w.writerow(hdr + reg); w.writerows(rows)
    elif a.format == "md":
        with open(out, "w", encoding="utf-8") as f:
            f.write("| " + " | ".join(["PCF number", "PCF ID", "Level", "Name"] + reg) + " |\n|" + "---|" * (4 + len(reg)) + "\n")
            for r in rows: f.write(f"| {r[0]} | {r[1]} | {r[3]} | {r[4 + top]} |" + " |" * len(reg) + "\n")
            f.write(f"\n_{attr}_\n")
    else:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill, Alignment
        wb = Workbook(); ws = wb.active; ws.title = "PCF"
        ws.append(hdr + reg)
        for c in ws[1]:
            c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="1F3A5F"); c.alignment = Alignment(wrap_text=True, vertical="center")
        for r in rows: ws.append(r)
        widths = [12, 9, 6, 14, 28, 34, 38, 38, 38] + ([38] if top >= 6 else []) + [48] + [24] * len(reg)
        from openpyxl.utils import get_column_letter
        for i, w_ in enumerate(widths): ws.column_dimensions[get_column_letter(i + 1)].width = w_
        ws.freeze_panes = "A2"; ws.auto_filter.ref = ws.dimensions
        n2 = wb.create_sheet("Attribution"); n2["A1"] = attr; n2["A1"].alignment = Alignment(wrap_text=True); n2.column_dimensions["A"].width = 120
        wb.save(out)
    print(f"wrote {out}: {len(rows)} rows ({fw.label}). Keep the APQC attribution with any copy or derivative.")
    if fw.meta.get("kind") == "custom":
        print("Note: this is a locally derived framework; say so in the deliverable (see its meta.derivative_notice).")



def cmd_diff(a):
    """Crosswalk two loaded datasets on the stable 5-digit ID (industry vs cross-industry, or v7 vs v8)."""
    def spec(x):
        i, _, v = x.partition("@")
        return load(i or None, v or None)
    A, B = spec(a.left), spec(a.right)
    ia = {}; ib = {}
    for n in A.nodes: ia.setdefault(n["pcf_id"], n)
    for n in B.nodes: ib.setdefault(n["pcf_id"], n)
    both = sorted(set(ia) & set(ib), key=lambda i: [int(x) for x in ia[i]["num"].split(".")])
    renum = [i for i in both if ia[i]["num"] != ib[i]["num"]]
    renamed = [i for i in both if norm(A.title(ia[i])) != norm(B.title(ib[i]))]
    only_a = [i for i in ia if i not in ib]; only_b = [i for i in ib if i not in ia]
    print(f"A = {A.label} ({len(ia)} distinct IDs)\nB = {B.label} ({len(ib)} distinct IDs)")
    print(f"in both by ID: {len(both)} | same number: {len(both) - len(renum)} | renumbered: {len(renum)} | renamed: {len(renamed)} | only in A: {len(only_a)} | only in B: {len(only_b)}")
    def show(title, ids, fa=True, fb=True):
        if not ids: return
        print(f"\n## {title} (showing up to {a.limit})")
        for i in ids[: a.limit]:
            x, y = ia.get(i), ib.get(i)
            if x and y: print(f"  [{i}] A {x['num']} {A.title(x)}  ->  B {y['num']} {B.title(y)}")
            else:
                n = x or y; print(f"  [{i}] {n['num']} {(A if x else B).title(n)}")
    show("Renumbered (same ID, different number)", renum)
    show("Renamed (same ID, different wording)", renamed)
    show("Only in A", only_a); show("Only in B", only_b)
    if a.csv:
        with open(a.csv, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f); w.writerow(["pcf_id", "status", "A number", "A name", "B number", "B name"])
            for i in sorted(set(ia) | set(ib)):
                x, y = ia.get(i), ib.get(i)
                st = "only A" if not y else "only B" if not x else ("same" if x["num"] == y["num"] and norm(A.title(x)) == norm(B.title(y)) else "changed")
                w.writerow([i, st, x["num"] if x else "", A.title(x) if x else "", y["num"] if y else "", B.title(y) if y else ""])
        print(f"\nwrote {a.csv}")


def cmd_tenets(a):
    """APQC's Seven Tenets of Process Management aligned to PCF nodes; --check verifies every reference exists."""
    fw = load(a.framework, a.version)
    d = json.loads((DATA / "seven_tenets_alignment.json").read_text(encoding="utf-8"))
    bad = 0
    if a.json_out:
        print(json.dumps(d, indent=1)); return
    print(d["meta"]["title"]); print("Source:", d["meta"]["tenets_source"], "\n")
    for t in d["tenets"]:
        if a.tenet and str(a.tenet).lower() not in (str(t["n"]), t["name"].lower()): continue
        print(f'{t["n"]}. {t["name"]}: {t["definition"]}')
        for act in t["activities"]:
            n = (fw.resolve(act["pcf"]) or [None])[0]
            if not n: bad += 1
            print(f'   - {act["text"]}  ->  ' + (f'{n["num"]} [{n["pcf_id"]}] {fw.title(n)}' if n else f'MISSING {act["pcf"]}') + f'   ({act["match"]})')
        print("   value: " + "; ".join(t["value"]) + "\n")
    print("Nodes in 13.1 not named on the slides: " + "; ".join(d["pcf_13_1_not_surfaced_on_slides"]))
    if a.check:
        print(f"\ncheck: {'all references exist' if not bad else str(bad) + ' missing'} in {fw.label}")
        sys.exit(1 if bad else 0)


def load_glossary():
    return json.loads((DATA / "osb_glossary_2024.json").read_text(encoding="utf-8"))


def crosswalk_ref(fw, r):
    """Resolve a glossary PCF reference (old number + stable ID) to the loaded dataset, by ID."""
    ns = fw.by_id.get(r["pcf_id"], [])
    if not ns:
        return dict(status="ID absent in " + fw.label, nodes=[])
    n = ns[0]
    same_name = norm(fw.title(n)) == norm(r["source_name"]) or norm(n["name"]) == norm(r["source_name"])
    status = ("same name" if same_name else "NAME DIFFERS") + (", same number" if r["source_hierarchy_id"] in [x["num"] for x in ns] else ", renumbered")
    return dict(status=status, nodes=ns, same_name=same_name)


def cmd_gloss(a):
    """Look up or search the APQC OSB glossary; resolve its PCF references (printed in v6.0 numbers) to the loaded PCF by ID."""
    fw = load(a.framework, a.version)
    g = load_glossary(); T = g["terms"]
    def show(t, full=True):
        print(f'{t["title"]}   [glossary p.{t["page"]}]')
        d = t["definition"]
        print("  " + (d if full else d[:220] + ("..." if len(d) > 220 else "")).replace("\n\n", "\n  "))
        for r in t.get("pcf_refs", []):
            x = crosswalk_ref(fw, r)
            now = "; ".join(f'{n["num"]} {fw.title(n)}' for n in x["nodes"][:2]) or "-"
            print(f'  PCF link: ID {r["pcf_id"]}, printed as {r["source_version"]} {r["source_hierarchy_id"]} "{r["source_name"]}"  ->  {fw.label.split(" - ")[-1]}: {now}  [{x["status"]}]')
    if a.refs:
        linked = [t for t in T if t.get("pcf_refs")]
        for t in linked:
            for r in t["pcf_refs"]:
                x = crosswalk_ref(fw, r)
                now = "/".join(n["num"] for n in x["nodes"]) or "-"
                print(f'{r["pcf_id"]}  v6 {r["source_hierarchy_id"]:<9} -> {now:<16} {x["status"]:<34} term: {t["title"]}')
                if x["nodes"] and not x.get("same_name", True): print(f'       v6 name: {r["source_name"]}  |  now: {x["nodes"][0]["name"]}')
        return
    if a.pcf:
        ns = fw.resolve(a.pcf)
        if not ns: sys.exit(f"NOT FOUND: {a.pcf}")
        ids = {n["pcf_id"] for n in ns}
        hits = [t for t in T if any(r["pcf_id"] in ids for r in t.get("pcf_refs", []))]
        print(f'{len(hits)} glossary term(s) cite PCF ID {", ".join(sorted(ids))} (only 24 glossary terms carry any PCF reference; absence is not evidence of no related term)')
        for t in hits: show(t); print()
        return
    q = a.query or ""
    ql = q.lower().strip()
    exact = [t for t in T if t["title"].lower() == ql]
    if exact and not a.search:
        show(exact[0]); return
    qt = [stem(w) for w in toks(q)]
    scored = []
    for t in T:
        tt = [stem(w) for w in toks(t["title"])]; dt = [stem(w) for w in toks(t["definition"])]
        th = sum(1 for w in set(qt) if w in tt); dh = sum(1 for w in set(qt) if w in dt)
        if th == 0 and dh == 0: continue
        sc = th * 5 + dh + (4 if ql and ql in t["title"].lower() else 0) + (2 if ql and ql in t["definition"].lower() else 0) - 0.05 * len(tt)
        scored.append((sc, t))
    scored.sort(key=lambda x: -x[0])
    if a.json_out:
        print(json.dumps([dict(score=round(s, 2), **t) for s, t in scored[: a.n]], indent=1)); return
    if not scored: print("No glossary matches."); return
    if len(scored) == 1 or (not a.search and scored[0][0] >= 9 and (len(scored) == 1 or scored[0][0] - scored[1][0] >= 3)):
        show(scored[0][1]); return
    for s, t in scored[: a.n]:
        show(t, full=False); print()


def cmd_sipoc(a):
    """Pre-filled SIPOC skeleton for a PCF node: header, scope, candidate steps from PCF children, empty S/I/O/C and KPI tables."""
    fw = load(a.framework, a.version)
    ns = fw.resolve(a.ref)
    if not ns: sys.exit(f"NOT FOUND: {a.ref}")
    node = ns[0]
    kids = fw.kids.get(node["num"], [])
    warns = []
    if node["level"] <= 2:
        warns.append(f"{node['num']} is a Level {node['level']} {lvl(node['level']).lower()}: too broad for one SIPOC. Pick a Level 3 process (try: pcf.py tree {node['num']} --depth 1).")
    if not kids:
        warns.append(f"{node['num']} has no children in the PCF, so no candidate steps are pre-filled. List the major steps from evidence (the template asks for major steps only, as simple verb-noun blocks, and no more than 7).")
    if len(kids) > a.max_steps:
        warns.append(f"{len(kids)} PCF children exceed the template's 7-block limit ('more than 7 blocks: you are too detailed'). All are listed as candidates: group or choose the major steps, and keep the rest for the detailed map.")
    attr = f'{fw.label}. {fw.notice()}'
    steps = [f'{i}. {fw.title(k)} ({k["num"]} / {k["pcf_id"]})' for i, k in enumerate(kids, 1)]
    TODO = "(from evidence)"
    kpi_tables = [("Input requirement", "Key performance indicator"), ("Output requirement", "Key performance indicator"), ("Process capability", "Key performance indicator")]
    guides = ["Start event / trigger", "End event / outcome", "Policies, regulations, standards", "Other guides (when, why, how)"]
    enablers = ["People / roles", "Systems", "Tools and equipment", "Facilities"]
    a.format = a.format or (Path(a.output).suffix.lstrip(".").lower() if a.output and Path(a.output).suffix.lower() in (".md", ".xlsx") else "md")
    out = a.output or ("sipoc_" + node["num"].replace(".", "_") + "." + a.format)
    if a.format == "md":
        L = [f"# SIPOC: {fw.title(node)}", "", f"**PCF reference:** {tag(fw, node)}  ", "**Scope:** Start: ____  |  Stop: ____ (define from evidence)  ", "**Process owner:** ____  ", "",
             "| Suppliers (mark I/E) | Inputs | Process steps (PCF children, candidates) | Outputs | Customers (mark I/E) |", "|---|---|---|---|---|",
             f"| {TODO} | {TODO} | {'<br>'.join(steps) if steps else TODO} | {TODO} | {TODO} |", "",
             "**Guides** (events that start or end the process; policies, regulations, standards): " + "; ".join(guides), "",
             "**Enablers** (people, systems, facilities, tools, equipment): " + "; ".join(enablers), ""]
        for h1, h2 in kpi_tables:
            L += [f"| {h1} | {h2} |", "|---|---|", "|  |  |", ""]
        L += ["## Notes", *[f"- WARNING: {w}" for w in warns],
              "- Steps are PCF children offered as a checklist. They are not a sequence and count as *inferred* until the process owner confirms them.",
              "- Suppliers, inputs, outputs, customers, requirements and KPIs must come from the people who run the process, not from this skeleton.", "", f"_{attr}_"]
        Path(out).write_text("\n".join(L), encoding="utf-8")
    else:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
        wb = Workbook(); ws = wb.active; ws.title = "SIPOC"
        thin = Side(style="thin", color="999999"); box = Border(left=thin, right=thin, top=thin, bottom=thin)
        hdrfill = PatternFill("solid", fgColor="DCE6F1")
        ws["A1"] = f"SIPOC: {fw.title(node)}"; ws["A1"].font = Font(bold=True, size=14)
        ws["A2"] = "PCF reference: " + tag(fw, node); ws["A3"] = "Scope: Start ____   Stop ____"; ws["A4"] = "Process owner: ____"
        hdr = ["Suppliers (I/E)", "Inputs", "Process steps (PCF children, candidates)", "Outputs", "Customers (I/E)"]
        for c, h in enumerate(hdr, 1):
            cell = ws.cell(row=6, column=c, value=h); cell.font = Font(bold=True); cell.fill = hdrfill; cell.border = box; cell.alignment = Alignment(horizontal="center")
        nrows = max(len(steps), 8)
        for r in range(nrows):
            for c in range(1, 6):
                ws.cell(row=7 + r, column=c).border = box
                ws.cell(row=7 + r, column=c).alignment = Alignment(wrap_text=True, vertical="top")
            if r < len(steps): ws.cell(row=7 + r, column=3, value=steps[r])
        r0 = 7 + nrows + 1
        ws.cell(row=r0, column=1, value="Guides: " + "; ".join(guides)).alignment = Alignment(wrap_text=True)
        ws.cell(row=r0 + 1, column=1, value="Enablers: " + "; ".join(enablers)).alignment = Alignment(wrap_text=True)
        for col, w in zip("ABCDE", (30, 30, 52, 30, 30)): ws.column_dimensions[col].width = w
        k = wb.create_sheet("KPIs"); row = 1
        for h1, h2 in kpi_tables:
            for c, h in enumerate((h1, h2), 1):
                cell = k.cell(row=row, column=c, value=h); cell.font = Font(bold=True); cell.fill = hdrfill; cell.border = box
            for r in range(1, 5):
                for c in (1, 2): k.cell(row=row + r, column=c).border = box
            row += 7
        k.column_dimensions["A"].width = 45; k.column_dimensions["B"].width = 45
        n = wb.create_sheet("Notes"); n.column_dimensions["A"].width = 120
        lines = [*[f"WARNING: {w}" for w in warns], "Steps are PCF children offered as a checklist: not a sequence; inferred until the process owner confirms.",
                 "Suppliers, inputs, outputs, customers, requirements and KPIs must come from the people who run the process.", "", attr]
        for i, t in enumerate(lines, 1):
            n.cell(row=i, column=1, value=t).alignment = Alignment(wrap_text=True)
        wb.save(out)
    for w in warns: print("WARNING:", w)
    print(f"wrote {out}: SIPOC skeleton for {tag(fw, node)} with {len(kids)} candidate step(s)")


# ----------------------------------------------------------------------------- comparing frameworks
def _all_entries(include_custom=True):
    return [e for e in registry() if e.get("status", "loaded") == "loaded" and (include_custom or not e.get("_custom"))]


def _fw_from_entry(e):
    path = Path(e["file"]) if Path(e["file"]).is_absolute() else DATA / e["file"]
    return Framework(path, e)


def _ids(fw):
    return {n["pcf_id"] for n in fw.nodes if n.get("pcf_id")}


def cmd_compare_all(a):
    """How each framework differs from a base (default: cross-industry), joined on the 5-digit ID."""
    base = load(a.base or "cross-industry")
    bids = _ids(base)
    bname = {}
    for n in base.nodes:
        if n.get("pcf_id"): bname.setdefault(n["pcf_id"], norm(base.title(n)))
    rows = []
    for e in _all_entries():
        if e["id"] == base.meta["framework_id"] and e["version"] == base.meta["version"]:
            continue
        fw = _fw_from_entry(e)
        ids = _ids(fw)
        shared, only, baseonly = ids & bids, ids - bids, bids - ids
        renamed = 0
        seen = set()
        for n in fw.nodes:
            pid = n.get("pcf_id")
            if pid in shared and pid not in seen:
                seen.add(pid); renamed += norm(fw.title(n)) != bname[pid]
        noid = sum(1 for n in fw.nodes if not n.get("pcf_id"))
        onl = [n for n in fw.nodes if (not n.get("pcf_id")) or n["pcf_id"] in only]
        bycat = Counter(n["num"].split(".")[0] for n in onl if n["level"] > 1)
        cats = {n["num"].split(".")[0]: fw.title(n) for n in fw.nodes if n["level"] == 1}
        top = ", ".join(f'{c}.0 {cats.get(c, "?")[:28]} ({v})' for c, v in bycat.most_common(3))
        rows.append(dict(id=e["id"].replace("apqc-pcf-", ""), version=e["version"], kind=e.get("kind", ""), nodes=fw.meta["total"], categories=fw.meta["categories"],
                         max_level=fw.max_level, shared_ids=len(shared), pct_of_base=round(100 * len(shared) / max(len(bids), 1), 1), industry_only_ids=len(only),
                         no_id_nodes=noid, base_only_ids=len(baseonly), renamed_vs_base=renamed, top_additions=top,
                         comparable=("yes" if (e["version"] == base.meta["version"] or (e.get("kind") == "custom" and (fw.meta.get("base") or {}).get("id") == base.meta["framework_id"] and (fw.meta.get("base") or {}).get("version") == base.meta["version"])) else f"drift: v{e['version']} vs v{base.meta['version']}")))
    rows.sort(key=lambda r: (r["comparable"] != "yes", -r["industry_only_ids"]))
    if a.json_out:
        print(json.dumps(rows, indent=1)); return
    print(f"Base: {base.label} ({len(bids)} distinct IDs). 'industry-only' = IDs absent from the base. Frameworks on other versions mix version drift with industry difference.\n")
    print(f"{'framework':<30}{'ver':<8}{'nodes':>6}{'cats':>5}{'lvls':>5}{'shared':>7}{'%base':>7}{'only':>6}{'no-ID':>6}{'dropped':>8}{'renamed':>8}  comparable / biggest additions")
    for r in rows:
        print(f"{r['id']:<30}{r['version']:<8}{r['nodes']:>6}{r['categories']:>5}{r['max_level']:>5}{r['shared_ids']:>7}{r['pct_of_base']:>7}{r['industry_only_ids']:>6}{r['no_id_nodes']:>6}{r['base_only_ids']:>8}{r['renamed_vs_base']:>8}  {r['comparable']}; {r['top_additions']}")


def cmd_delta(a):
    """List what an industry framework adds to (or drops from) a base, by ID."""
    base = load(a.base or "cross-industry")
    fw = load(a.framework_arg)
    bids, fids = _ids(base), _ids(fw)
    levels = {int(x) for x in a.level.split(",")} if a.level else {2, 3}
    if a.removed:
        sel = [n for n in base.nodes if n.get("pcf_id") in (bids - fids) and n["level"] in levels]
        src, label = base, f"in {base.label} but not in {fw.label}"
    else:
        sel = [n for n in fw.nodes if ((not n.get("pcf_id")) or n["pcf_id"] not in bids) and n["level"] in levels]
        src, label = fw, f"in {fw.label} but not in {base.label}"
    print(f"{len(sel)} Level {'/'.join(map(str, sorted(levels)))} elements {label}" + (f"  [note: base is v{base.meta['version']}, framework v{fw.meta['version']}]" if base.meta["version"] != fw.meta["version"] else ""))
    cur = None
    for n in sel[: a.limit]:
        top = src.path(n)[0]
        if top["num"] != cur:
            cur = top["num"]; print(f"\n{top['num']} {src.title(top)}")
        par = src.by_num.get(n["parent"])
        print(f"  {n['num']:<10}{src.title(n)}  ({n.get('pcf_id') or 'no ID'})" + (f"   under {par['num']} {src.title(par)[:40]}" if par and par['level'] > 1 and n['level'] > 2 else ""))
    if len(sel) > a.limit: print(f"\n... {len(sel) - a.limit} more (raise --limit)")


_DOMAIN_SYN = {"hospital": ["health", "care", "patient", "clinical", "provider"], "clinic": ["health", "care", "patient", "clinical"], "clinics": ["health", "care", "patient", "clinical"],
               "outpatient": ["patient", "care", "clinical"], "wind": ["generation", "energy", "network"], "solar": ["generation", "energy", "network"], "power": ["generation", "energy", "network"],
               "electricity": ["generation", "energy", "network"], "oil": ["petroleum", "hydrocarbon"], "gas": ["petroleum", "hydrocarbon", "network"], "bank": ["banking", "deposit", "loan", "credit"],
               "insurer": ["insurance", "policy", "claims"], "airline": ["flight", "aircraft", "passenger"], "carmaker": ["vehicle", "automotive"], "school": ["student", "curriculum", "education"],
               "university": ["student", "curriculum", "education"], "council": ["city", "citizen", "constituents"], "supermarket": ["retail", "merchandise", "store"], "pharma": ["clinical", "drug", "trials"],
               "mobile": ["network", "spectrum", "subscriber"], "consultancy": ["consulting", "engagement", "delivery", "advisory"], "consulting": ["engagement", "delivery", "advisory"],
               "integrator": ["implementation", "platform", "engagement", "delivery"], "outsourcing": ["managed", "service", "engagement"], "servicenow": ["platform", "managed", "implementation"],
               "software": ["engineering", "platform", "delivery"], "agency": ["engagement", "delivery"], "staffing": ["resource", "allocation", "bench"], "broadband": ["network", "service"], "tv": ["broadcast", "content"], "studio": ["broadcast", "content"]}


def _token_df():
    """Document frequency of each stemmed word across the names of every loaded framework (cached)."""
    global _DF_CACHE
    try:
        return _DF_CACHE
    except NameError:
        pass
    df, total = Counter(), 0
    for e in _all_entries():
        for n in _fw_from_entry(e).nodes:
            total += 1
            for w in {stem(x) for x in toks(n["name"])}:
                df[w] += 1
    _DF_CACHE = (df, total)
    return _DF_CACHE


def _rank_frameworks(description):
    """Rank every loaded framework for a described business: rows of (score, industry_only_score, all_score, framework, top_industry_only, top_all, n_industry_only)."""
    import math
    base = load("cross-industry"); bids = _ids(base)
    df, total = _token_df()
    q = []
    for w in toks(description):
        q.append(w); q.extend(_DOMAIN_SYN.get(w, [])); q.extend(SYN.get(w, []))
    qs = {stem(w) for w in q}
    idf = {w: math.log(1 + total / (1 + df.get(w, 0))) for w in qs}
    rows = []
    for e in _all_entries():
        fw = _fw_from_entry(e)
        sc_all, sc_only = [], []
        for n in fw.nodes:
            nt = {stem(x) for x in toks(fw.title(n))}
            hit = [idf[w] for w in qs if w in nt]
            if not hit: continue
            sc = sum(hit) * (1 + 0.15 * (len(hit) - 1))
            sc_all.append((sc, n))
            if (not n.get("pcf_id")) or n["pcf_id"] not in bids:
                sc_only.append((sc, n))
        sc_all.sort(key=lambda x: -x[0]); sc_only.sort(key=lambda x: -x[0])
        so = sum(x for x, _ in sc_only[:10]); sa = sum(x for x, _ in sc_all[:10])
        rows.append((so * 2 + sa, so, sa, fw, sc_only[:3], sc_all[:2], len(sc_only)))
    rows.sort(key=lambda r: -r[0])
    return rows


def cmd_bases(a):
    """Which loaded framework is the best starting point for a described industry or business?"""
    rows = _rank_frameworks(a.description)
    print(f'Frameworks ranked for: "{a.description}"\n(score = IDF-weighted name matches; matches on industry-only elements count double. A keyword guide, not a verdict: read the candidates.)\n')
    for tot, so, sa, fw, only, top, nonly in rows[: a.n]:
        print(f"{tot:6.1f}  {fw.meta['framework_id'].replace('apqc-pcf-', ''):<30} v{fw.meta['version']:<7} (industry-only {so:.1f} from {nonly} elements; all {sa:.1f})")
        for sc, n in (only or top):
            print(f"          {n['num']:<10}{fw.title(n)[:72]}  ({n.get('pcf_id') or 'no ID'})")
    best, second = rows[0], (rows[1] if len(rows) > 1 else None)
    nm = best[3].meta["framework_id"].replace("apqc-pcf-", "")
    clear = best[1] >= 40 and (second is None or best[0] >= 1.4 * second[0])
    print()
    if clear:
        print(f"Clear leader: {best[3].meta['framework_id']}@{best[3].meta['version']}. Still verify it: pcf.py --framework {nm} tree 1.0 --depth 1 ; pcf.py delta {nm} --level 2,3. "
              "Prefer a v8.0 edition when two are close: v8.0 industry frameworks keep all cross-industry IDs, older ones carry version drift.")
    elif best[1] < 40:
        print("Weak match: no framework has distinctive industry elements for these words. Start from cross-industry and add the industry's own processes as local elements "
              "(pcf.py scaffold, then build). If one candidate above looks right, check it with pcf.py delta <name> --level 2.")
    else:
        names = ", ".join(r[3].meta["framework_id"].replace("apqc-pcf-", "") for r in rows[:3])
        print(f"Ambiguous: the top candidates are close ({names}). Keywords cannot separate them (for example 'retail bank' matches both retail and banking). "
              "Read each candidate's Level 2 groups (tree 1.0 --depth 1) and its delta, then choose; or ask the client which sector's process language they use.")




# ----------------------------------------------------------------------------- choosing the framework (ask the user) and settings
def _label_of(e):
    fw_meta = e.get("industry") or e["id"].replace("apqc-pcf-", "").replace("-", " ")
    if e.get("kind") == "cross-industry": return "Cross-industry (generic APQC)"
    return e.get("label") or (fw_meta[:30] + ("…" if len(fw_meta) > 30 else ""))


def _short_id(e):
    return e["id"].replace("apqc-pcf-", "")


def cmd_choose(a):
    """Offer the framework choices to put to the user. Ask only if the user has not already said which industry applies."""
    cfg = load_config(); entries = _all_entries()
    by_short = {_short_id(e): e for e in entries}
    menu = []
    for e in entries:
        fw = _fw_from_entry(e)
        menu.append(dict(framework=_short_id(e), label=_label_of(e), edition=e["version"], kind=e.get("kind", ""), elements=fw.meta["total"],
                         status=("draft" if fw.meta.get("status_note") else "published"), industry=e.get("industry", "")))
    opts = []
    def add(short, why):
        e = by_short.get(short)
        if e and short not in [o["framework"] for o in opts]:
            opts.append(dict(label=_label_of(e), framework=short, why=why))
    cands, verdict = [], None
    if a.description:
        rows = _rank_frameworks(a.description); best, second = rows[0], rows[1]
        if best[1] < 40: verdict = "weak"
        elif best[0] >= 1.4 * second[0]: verdict = "clear"; cands = [(_short_id({"id": best[3].meta["framework_id"]}), "clear leader on industry-specific elements")]
        else:
            verdict = "ambiguous"
            cands = [(_short_id({"id": r[3].meta["framework_id"]}), "close call: keywords cannot separate the top candidates") for r in rows[:3] if r[1] >= 40 and r[3].meta.get("kind") != "cross-industry"][:2]
    for sname in cfg.get("suggest", []):
        cands.append((sname, "suggested by this installation"))
    for short, why in cands:
        if len(opts) >= 2: break
        add(short, why)
    add("cross-industry", "APQC’s generic framework: a safe default when the sector is unknown or none fits")
    opts = opts[:3]
    opts.append(dict(label="Another industry", framework=None, why="the user names it; then run pcf.py bases \"<description>\" to find the closest framework, or build one (building-frameworks.md)"))
    q = "Which industry or framework should this work use?"
    if a.json_out:
        print(json.dumps(dict(question=q, verdict=verdict, options=opts, all=menu, ask_for_framework=cfg["ask_for_framework"], default_framework=cfg["default_framework"]), indent=1, ensure_ascii=False)); return
    print(q + "  (ask only if the user has not already said; use the options as tappable choices where the tool exists)\n")
    if verdict: print(f"Keyword match: {verdict}" + ({"clear": " (offer the leader)", "ambiguous": " (offer the two close candidates, or ask the user to describe the business)", "weak": " (no framework has distinctive elements for this description; offer cross-industry, or ask the user to name the sector)"}[verdict]) + "\n")
    for i, o in enumerate(opts, 1):
        print(f"  {i}. {o['label']:<34} " + (f"--framework {o['framework']}" if o["framework"] else "(name it)") + f"   [{o['why']}]")
    print(f"\nSettings: ask_for_framework={cfg['ask_for_framework']}, default_framework={cfg['default_framework'] or 'none (cross-industry)'}" + (f"  (from {', '.join(cfg['_sources'])})" if cfg["_sources"] else ""))
    print("\nAll loaded frameworks:")
    for m in menu:
        print(f"  {m['framework']:<32} {m['label']:<34} v{m['edition']:<7} {m['elements']:>5} elements  {m['status']}")


def cmd_config(a):
    """Show or change the framework-selection settings (saved to ./pcf_custom/config.json, or $PCF_CUSTOM_DIR)."""
    import os
    target = Path(os.environ["PCF_CUSTOM_DIR"]) / "config.json" if os.environ.get("PCF_CUSTOM_DIR") else Path.cwd() / "pcf_custom" / "config.json"
    changed = False
    cur = {}
    if target.exists():
        try: cur = json.loads(target.read_text(encoding="utf-8"))
        except Exception: cur = {}
    if a.set_default is not None:
        if a.set_default.lower() in ("none", "off", "-"):
            cur["default_framework"] = None
        else:
            pick_entry(registry(), a.set_default, None); cur["default_framework"] = a.set_default       # exits with a clear message if not loaded
        changed = True
    if a.ask is not None:
        cur["ask_for_framework"] = (a.ask == "on"); changed = True
    if a.suggest is not None:
        names = [x.strip() for x in a.suggest.split(",") if x.strip()]
        for n in names: pick_entry(registry(), n, None)
        cur["suggest"] = names; changed = True
    if changed:
        target.parent.mkdir(parents=True, exist_ok=True); target.write_text(json.dumps(cur, indent=1), encoding="utf-8"); print(f"saved {target}")
    cfg = load_config()
    print("Effective settings:")
    print(f"  ask_for_framework  {cfg['ask_for_framework']}   (assistant asks which industry applies when the user has not said)")
    print(f"  default_framework  {cfg['default_framework'] or 'none (cross-industry)'}   (used when no --framework is given)")
    print(f"  suggest            {', '.join(cfg['suggest']) or '-'}   (offered first when asking)")
    print("  read from          " + (", ".join(cfg["_sources"]) or "built-in defaults") + f"\n  changes are saved to {target}")


FRAMEWORK_DEPENDENT = {"show", "tree", "search", "validate", "rollup", "export", "sipoc", "landscape"}


def _framework_note(a):
    cfg = load_config()
    if getattr(a, "cmd", None) in FRAMEWORK_DEPENDENT and not a.framework and not cfg.get("default_framework") and cfg.get("ask_for_framework"):
        sys.stderr.write("note: no framework chosen, so the generic cross-industry PCF v8.0 is in use. If the user has not said which industry applies, ask (pcf.py choose); "
                         "set a default with pcf.py config --set-default <name>; silence this with pcf.py config --ask off.\n")


# ----------------------------------------------------------------------------- building new frameworks
import copy as _copy, datetime as _dt, hashlib as _hl

PLACEHOLDER = re.compile(r"<[^>]*>|\bTODO\b|\bTBD\b|\bXXX\b", re.I)


def check_framework(fw, strict=False):
    """Integrity and style checks for any dataset. Returns (errors, warnings)."""
    errors, warns = [], []
    nums = {n["num"] for n in fw.nodes}
    if len(nums) != len(fw.nodes):
        errors.append("duplicate numbers in the node list")
    for n in fw.nodes:
        if n["parent"] and n["parent"] not in nums:
            errors.append(f"orphan: {n['num']} (parent {n['parent']} missing)")
        if not (n.get("name") or "").strip():
            errors.append(f"{n['num']}: empty name")
        elif PLACEHOLDER.search(n["name"]):
            errors.append(f"{n['num']}: placeholder text left in name: {n['name']!r}")
        pid = n.get("pcf_id")
        if n.get("origin") == "local" and pid and re.fullmatch(r"\d{5}", str(pid)):
            errors.append(f"{n['num']}: local element carries a 5-digit ID ({pid}); only APQC issues those")
    byid = defaultdict(list)
    for n in fw.nodes:
        if n.get("pcf_id"): byid[n["pcf_id"]].append(n["num"])
    for n in fw.nodes:
        if n.get("origin") == "local" and len(byid.get(n.get("pcf_id"), [])) > 1:
            errors.append(f"local ID {n['pcf_id']} used more than once")
    for par, kids in fw.kids.items():
        names = Counter(norm(fw.title(k)) for k in kids)
        for nm, c in names.items():
            if c > 1 and nm:
                warns.append(f"{par}: {c} siblings named '{nm[:50]}' (not mutually exclusive)")
        if len(kids) > 15:
            warns.append(f"{par}: {len(kids)} children (more than about 15 usually hides a missing level)")
        idx = sorted(int(k["num"].split(".")[-1]) for k in kids)
        if idx != list(range(1, len(idx) + 1)):
            (errors if strict else warns).append(f"{par}: numbering gap {idx[:12]}")
    for n in fw.nodes:
        w = fw.title(n).split()
        if w and not w[0][0].isupper() and not w[0][0].isdigit():
            warns.append(f"{n['num']}: name does not start with a capital: {fw.title(n)[:40]!r}")
        if n["level"] > 6:
            warns.append(f"{n['num']}: level {n['level']} (deeper than six)")
    for n in fw.nodes:
        if n["level"] > 1 and not n.get("definition") and fw.meta.get("definitions"):
            pass
    return errors, warns


def cmd_check(a):
    fw = load(a.framework_arg)
    errors, warns = check_framework(fw, a.strict)
    print(f"{fw.label}: {len(fw.nodes)} nodes, {fw.meta['categories']} categories")
    for w in warns[:a.limit]: print("  warn:", w)
    if len(warns) > a.limit: print(f"  warn: ... {len(warns) - a.limit} more")
    for e in errors[:a.limit]: print("  ERROR:", e)
    print(f"{len(errors)} errors, {len(warns)} warnings")
    sys.exit(1 if errors else 0)


class _Tree:
    """Mutable tree used while applying build operations. uid -> node dict; children keep order."""
    def __init__(self):
        self.nodes, self.kids, self.roots, self.alias, self.n_new = {}, defaultdict(list), [], {}, 0

    def add(self, uid, node, parent=None, after=None):
        self.nodes[uid] = node
        lst = self.roots if parent is None else self.kids[parent]
        if after is not None and after in lst:
            lst.insert(lst.index(after) + 1, uid)
        else:
            lst.append(uid)
        node["_parent"] = parent

    def subtree(self, uid):
        out = [uid]
        for k in self.kids.get(uid, []):
            out += self.subtree(k)
        return out

    def remove(self, uid):
        for u in self.subtree(uid):
            self.nodes.pop(u, None); self.kids.pop(u, None)
        par = self.nodes.get(self.parent_of(uid))
        lst = self.roots if self.parent_of(uid) is None else self.kids[self.parent_of(uid)]
        if uid in lst: lst.remove(uid)

    def parent_of(self, uid):
        for p, ks in list(self.kids.items()):
            if uid in ks: return p
        return None


def cmd_build(a):
    spec = json.loads(Path(a.spec).read_text(encoding="utf-8"))
    for req in ("id", "name", "version"):
        if not spec.get(req):
            sys.exit(f"spec is missing '{req}'")
    if PLACEHOLDER.search(spec["name"]) or PLACEHOLDER.search(spec["id"]):
        sys.exit("spec id/name still contain placeholder text")
    base = load(spec.get("base") or "cross-industry")
    base_path = Path(base.entry["file"]) if Path(base.entry["file"]).is_absolute() else DATA / base.entry["file"]
    base_sha = _hl.sha256(base_path.read_bytes()).hexdigest()
    slug = re.sub(r"[^A-Za-z0-9]+", "", spec.get("id_prefix") or "".join(w[0] for w in re.split(r"[-_ ]+", spec["id"]) if w)).upper()[:6] or "X"
    prefix = f"LOC-{slug}"
    tree = _Tree(); log = []; counters = Counter(); local_n = [0]
    bsig = f"{base.meta['framework_id']}@{base.meta['version']}"
    # 1) copy the base in its own order
    def copy_in(src_fw, uid_prefix, node, parent_uid, after=None, with_children=True, origin="apqc", grafted_from=None, seen_ids=None):
        uid = f"{uid_prefix}{node['num']}"
        nn = {k: v for k, v in node.items() if k not in ("num", "parent", "level", "pdf_page")}
        nn.update(origin=origin, base_num=node["num"], base_framework=f"{src_fw.meta['framework_id']}@{src_fw.meta['version']}")
        if grafted_from: nn["grafted_from"] = grafted_from
        tree.add(uid, nn, parent_uid, after)
        if with_children:
            for k in src_fw.kids.get(node["num"], []):
                copy_in(src_fw, uid_prefix, k, uid, None, True, origin, grafted_from)
        return uid
    for c in [n for n in base.nodes if n["level"] == 1]:
        copy_in(base, "", c, None)
    # continue local numbering after any LOC-<prefix>-nnnn IDs inherited from the base (rebuilds must never reuse an ID)
    for n in tree.nodes.values():
        m = re.fullmatch(re.escape(prefix) + r"-(\d+)", str(n.get("pcf_id") or ""))
        if m: local_n[0] = max(local_n[0], int(m.group(1)))

    def find(ref, what="ref"):
        ref = str(ref).strip()
        if ref.startswith("@"):
            if ref[1:] in tree.alias: return tree.alias[ref[1:]]
            sys.exit(f"unknown alias {ref}")
        if re.fullmatch(r"\d{1,2}", ref): ref += ".0"
        if ref in tree.nodes: return ref
        hits = [u for u, n in tree.nodes.items() if n.get("pcf_id") == ref]
        if len(hits) == 1: return hits[0]
        sys.exit(f"{what} '{ref}' not found in the framework being built (use the BASE framework's number, a 5-digit ID, or @alias)")

    for i, op in enumerate(spec.get("operations", []), 1):
        kind = op.get("op")
        where = f"operation {i} ({kind})"
        if kind == "exclude":
            u = find(op["ref"], where); cnt = len(tree.subtree(u)); nm = tree.nodes[u]["name"]
            tree.remove(u); counters["excluded"] += cnt
            log.append(dict(op="exclude", ref=op["ref"], name=nm, nodes_removed=cnt, reason=op.get("reason", "")))
        elif kind == "rename":
            u = find(op["ref"], where); n = tree.nodes[u]
            if PLACEHOLDER.search(op["name"]): sys.exit(f"{where}: placeholder text in new name")
            n.setdefault("base_name", n["name"]); old = n["name"]; n["name"] = op["name"]
            n.setdefault("flags", []).append(f"local_rename: was '{old}'" + (f" ({op['reason']})" if op.get("reason") else ""))
            counters["renamed"] += 1; log.append(dict(op="rename", ref=op["ref"], was=old, now=op["name"], reason=op.get("reason", "")))
        elif kind == "define":
            u = find(op["ref"], where); n = tree.nodes[u]
            n["definition"] = op["definition"]; n["definition_source"] = op.get("source", "local")
            counters["defined"] += 1; log.append(dict(op="define", ref=op["ref"], source=op.get("source", "local")))
        elif kind == "tag":
            u = find(op["ref"], where); n = tree.nodes[u]
            n["tags"] = sorted(set(n.get("tags", [])) | set(op.get("tags", []))); counters["tagged"] += 1
            log.append(dict(op="tag", ref=op["ref"], tags=op.get("tags", [])))
        elif kind == "add":
            nm = op.get("name", "")
            if not nm or PLACEHOLDER.search(nm): sys.exit(f"{where}: name is empty or still a placeholder: {nm!r}")
            parent = None if op.get("parent", "root") == "root" else find(op["parent"], where)
            after = find(op["after"], where) if op.get("after") else None
            local_n[0] += 1
            lid = op.get("local_id") or f"{prefix}-{local_n[0]:04d}"
            uid = f"~{local_n[0]}"
            node = dict(name=nm, pcf_id=lid, origin="local", local_justification=op.get("justification", ""), flags=["local_element: added in this framework; not issued by APQC"])
            for k in ("definition", "tags", "source", "geography"):
                if op.get(k): node[k] = op[k]
            if op.get("key"): tree.alias[op["key"]] = uid
            tree.add(uid, node, parent, after)
            counters["added"] += 1; log.append(dict(op="add", under=op.get("parent", "root"), name=nm, local_id=lid, justification=op.get("justification", "")))
        elif kind == "move":
            u = find(op["ref"], where); to = None if op.get("to", "root") == "root" else find(op["to"], where)
            if to is not None and to in tree.subtree(u): sys.exit(f"{where}: cannot move a node under itself")
            old_par = tree.parent_of(u)
            (tree.roots if old_par is None else tree.kids[old_par]).remove(u)
            after = find(op["after"], where) if op.get("after") else None
            lst = tree.roots if to is None else tree.kids[to]
            if after and after in lst: lst.insert(lst.index(after) + 1, u)
            else: lst.append(u)
            tree.nodes[u]["_parent"] = to; tree.nodes[u].setdefault("flags", []).append("moved: parent changed from the base")
            counters["moved"] += 1; log.append(dict(op="move", ref=op["ref"], to=op.get("to", "root")))
        elif kind == "graft":
            src = load(op["from"])
            sn = src.resolve(op["ref"])
            if not sn: sys.exit(f"{where}: {op['ref']} not found in {op['from']}")
            sn = sn[0]
            parent = None if op.get("under", "root") == "root" else find(op["under"], where)
            after = find(op["after"], where) if op.get("after") else None
            present = {n.get("pcf_id") for n in tree.nodes.values() if n.get("pcf_id")}
            skipped = []
            maxd = op.get("depth")            # levels below the grafted node to include (0 = the node alone); default all
            def graft(node, par, aft, d=0):
                pid = node.get("pcf_id")
                if pid and pid in present:
                    skipped.append(node["num"]); return None
                uid = copy_in(src, f"g:{src.meta['framework_id']}:", node, par, aft, False, "apqc-grafted", f"{src.meta['framework_id']}@{src.meta['version']} {node['num']}")
                if pid: present.add(pid)
                if op.get("with_children", True) and (maxd is None or d < maxd):
                    for k in src.kids.get(node["num"], []): graft(k, uid, None, d + 1)
                return uid
            graft(sn, parent, after)
            counters["grafted"] += 1
            log.append(dict(op="graft", from_=f"{src.meta['framework_id']}@{src.meta['version']}", ref=op["ref"], name=sn["name"], depth=maxd, skipped_already_present=len(skipped)))
            if skipped: print(f"  note: {where}: {len(skipped)} grafted element(s) already present by ID and were skipped")
        else:
            sys.exit(f"{where}: unknown operation '{kind}' (use exclude, rename, define, tag, add, move, graft)")

    # 2) number the result
    structural = counters["moved"] or counters["grafted"] or counters["added"] or counters["excluded"]
    numbering = spec.get("numbering", "renumber")
    out_nodes = []
    def assign(uid, num, level, parent_num):
        n = tree.nodes[uid]
        rec = {k: v for k, v in n.items() if not k.startswith("_")}
        rec.update(num=num, level=level, parent=parent_num)
        rec["pcf_id"] = n.get("pcf_id")
        out_nodes.append(rec)
        for i, k in enumerate(tree.kids.get(uid, []), 1):
            assign(k, f"{num[:-2] if level == 1 else num}.{i}", level + 1, num)
    for i, r in enumerate(tree.roots, 1):
        assign(r, f"{i}.0", 1, None)
    if numbering == "preserve":
        print("  note: numbering 'preserve' is not supported once nodes are added, moved or removed; the result is renumbered. Base numbers are kept in base_num.")
    out_nodes.sort(key=lambda n: tuple(int(x) for x in n["num"].split(".")) if not n["num"].endswith(".0") else (int(n["num"].split(".")[0]),))
    counts = dict(sorted(Counter(n["level"] for n in out_nodes).items()))
    meta = dict(framework_id=spec["id"], name=spec["name"], kind="custom", origin="local-derived", industry=spec.get("industry", ""), geography=spec.get("geography", ""),
                owner=spec.get("owner", ""), version=str(spec["version"]), status_note=spec.get("status_note", "draft"), created=_dt.date.today().isoformat(),
                base=dict(id=base.meta["framework_id"], version=base.meta["version"], name=base.meta["name"], sha256=base_sha),
                publisher="locally derived from APQC PCF", levels=LEVELS, counts={str(k): v for k, v in counts.items()}, total=len(out_nodes),
                categories=counts.get(1, 0), operating_categories=spec.get("operating_categories", base.meta.get("operating_categories")),
                change_summary=dict(counters), change_log=log, spec=spec, definitions=any(n.get("definition") for n in out_nodes),
                attribution=base.meta.get("attribution", ""), licence_text=base.meta.get("licence_text"),
                derivative_notice=(f"This framework is a locally modified derivative of {base.meta['name']} v{base.meta['version']}. APQC has not reviewed or endorsed the changes. "
                                   "Elements with IDs of the form LOC-... were added locally; five-digit IDs are APQC's. Carry the APQC attribution text with every copy."))
    outdir = Path(a.out or "pcf_custom"); outdir.mkdir(parents=True, exist_ok=True)
    fname = f"custom_{re.sub(r'[^A-Za-z0-9_.-]+', '_', spec['id'])}_v{meta['version']}.json"
    data = dict(meta=meta, nodes=out_nodes)
    tmp = Path(outdir / fname); tmp.write_text(json.dumps(data, indent=0, ensure_ascii=False), encoding="utf-8")
    fw = Framework(tmp, {"id": spec["id"], "version": meta["version"], "file": str(tmp)})
    errors, warns = check_framework(fw)
    print(f"built {spec['id']}@{meta['version']} from {bsig}: {len(out_nodes)} nodes, levels {counts}")
    print("  changes: " + (", ".join(f"{k} {v}" for k, v in counters.items()) or "none") + f"; local elements get IDs {prefix}-0001...")
    for w in warns[:15]: print("  warn:", w)
    if len(warns) > 15: print(f"  warn: ... {len(warns) - 15} more")
    for e in errors[:15]: print("  ERROR:", e)
    if errors:
        tmp.unlink(missing_ok=True)
        sys.exit("Build failed integrity checks: nothing kept. Fix the spec and rebuild.")
    print(f"wrote {tmp}")
    if a.register:
        rp = outdir / "frameworks.json"
        reg = json.loads(rp.read_text()) if rp.exists() else []
        reg = [e for e in reg if not (e["id"] == spec["id"] and e["version"] == meta["version"])]
        reg.append(dict(id=spec["id"], version=meta["version"], file=fname, kind="custom", industry=meta["industry"], status="loaded"))
        rp.write_text(json.dumps(reg, indent=1))
        print(f"registered in {rp} (found automatically when you run pcf.py from {outdir.resolve().parent}, or set PCF_CUSTOM_DIR={outdir.resolve()})")


def cmd_scaffold(a):
    """Print a build spec template; --geography adds anchor points where jurisdiction-specific obligations usually attach."""
    base = load(a.base or "cross-industry")
    spec = dict(id="<new-framework-slug>", name="<Display name>", version="0.1", base=f"{base.meta['framework_id'].replace('apqc-pcf-', '')}@{base.meta['version']}",
                industry=a.industry or "<industry>", geography=a.geography or "", owner="<owner or team>", status_note="draft", numbering="renumber", operations=[])
    ops = spec["operations"]
    ops.append(dict(op="rename", ref="<number in the base>", name="<local wording>", reason="<why>"))
    ops.append(dict(op="exclude", ref="<number in the base>", reason="<not performed in this industry>"))
    ops.append(dict(op="add", parent="<number in the base>", name="<verb-noun element name>", definition="<one sentence>", justification="<evidence: regulation, client document, interview>"))
    if a.geography:
        anchors = [("11.2.2", "regulatory compliance"), ("9.3.4.7", "regulatory reporting"), ("9.9.2", "tax processing"), ("12.2.1", "government relations"), ("7.4", "employee and labor relations"),
                   ("8.3.5", "IT security, privacy and data protection"), ("13.9", "environmental health and safety"), ("13.10", "sustainability reporting"), ("9.11", "global trade services"), ("12.4", "legal and ethical issues")]
        for ref, what in anchors:
            ns = base.resolve(ref)
            if ns:
                ops.append(dict(op="add", parent=ref, name=f"<{a.geography} {what} obligation, verb-noun>", justification=f"<{a.geography} law or regulator; cite it>", geography=a.geography,
                                note=f"anchor: {base.title(ns[0])}. Delete this operation if the jurisdiction adds nothing here."))
    txt = json.dumps(spec, indent=2, ensure_ascii=False)
    if a.output:
        Path(a.output).write_text(txt, encoding="utf-8"); print(f"wrote {a.output}. Replace every <...> value or delete the operation: build refuses placeholders.")
    else:
        print(txt)


# ----------------------------------------------------------------------------- landscape (SVG)
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def wrap(s, width_chars):
    words, lines, cur = s.split(), [], ""
    for w in words:
        if len(cur) + len(w) + (1 if cur else 0) > width_chars and cur:
            lines.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur: lines.append(cur)
    return lines


def cmd_landscape(a):
    fw = load(a.framework, a.version)
    NAVY, TEAL, PALE, PALE2, INK = "#0B2E55", "#0E7490", "#EAF1F8", "#E6F4F6", "#1B2430"
    BORDER, BORDER2 = "#C9D6E4", "#BFDDE3"
    if getattr(a, "theme", None) == "slate":       # Slate palette: dark navy, steel blue, light grey, black text
        NAVY, TEAL, PALE, PALE2, INK, BORDER, BORDER2 = "#002535", "#0A5A78", "#F4F4F4", "#F4F4F4", "#000000", "#CCCCCC", "#CCCCCC"
    parts = []
    def rect(x, y, w, h, fill, stroke="none", r=6):
        parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}"/>')
    def text(x, y, lines, size, fill=INK, weight="400", anchor="start", lh=None):
        lh = lh or size * 1.25
        for i, l in enumerate(lines):
            parts.append(f'<text x="{x}" y="{y + i * lh:.1f}" font-family="Helvetica, Arial, sans-serif" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{esc(l)}</text>')
        return y + len(lines) * lh
    foot = f'{fw.label}. ' + fw.notice()
    if a.cat:
        cn = fw.resolve(a.cat)[0]
        groups = fw.kids[cn["num"]]
        colw, gap, size = 250, 14, 11
        W = 40 + len(groups) * (colw + gap)
        y0 = 90; cols = []
        maxh = 0
        for g in groups:
            kids = fw.kids.get(g["num"], []) if a.level >= 3 else []
            body = [wrap(f'{k["num"]} {fw.title(k)}', 38) for k in kids]
            h = 54 + sum(len(b) * 14 + 8 for b in body) + 10
            cols.append((g, body, h)); maxh = max(maxh, h)
        H = y0 + maxh + 110
        parts.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="white"/>')
        text(20, 36, [f'{cn["num"]} {fw.title(cn)}'], 22, NAVY, "700")
        text(20, 58, [f'{fw.tag_prefix()}, Level 2 groups' + (' with Level 3 processes' if a.level >= 3 else '')], 12, "#55606E")
        for i, (g, body, h) in enumerate(cols):
            x = 20 + i * (colw + gap)
            rect(x, y0, colw, maxh, PALE, BORDER)
            rect(x, y0, colw, 46, NAVY)
            text(x + 10, y0 + 19, wrap(f'{g["num"]} {fw.title(g)}', 34)[:2], 12.5, "white", "700", lh=15)
            yy = y0 + 62
            for b in body:
                yy = text(x + 12, yy, b, 10.5, INK, lh=13.5) + 8
    else:
        colw, gap = 260, 14
        l1 = [n for n in fw.nodes if n["level"] == 1]
        cut = fw.operating if fw.operating is not None else 0
        ops = [n for n in l1 if int(n["num"].split(".")[0]) <= cut]
        mgt = [n for n in l1 if int(n["num"].split(".")[0]) > cut]
        W = 40 + max(len(ops), 6) * (colw + gap) - gap + 20
        y = 28
        parts.append("@@HEAD@@")
        title = fw.meta.get("name") or fw.label
        y = text(20, y + 8, [f"{title} v{fw.meta['version']}" if "v" + fw.meta["version"] not in title else title], 22, NAVY, "700") + 2
        y = text(20, y, ["Level 1 categories and Level 2 process groups"], 12, "#55606E") + 14
        if ops:
            text(20, y + 4, ["OPERATING PROCESSES"], 11, TEAL, "700"); y += 14
        colh = []
        for c in ops:
            kids = fw.kids[c["num"]]
            colh.append(50 + sum(len(wrap(f'{k["num"]} {fw.title(k)}', 40)) * 13.5 + 8 for k in kids) + 8)
        mh = max(colh) if colh else 0
        for i, c in enumerate(ops):
            x = 20 + i * (colw + gap)
            rect(x, y, colw, mh, PALE, BORDER); rect(x, y, colw, 46, NAVY)
            text(x + 10, y + 19, wrap(f'{c["num"]} {fw.title(c)}', 36)[:2], 12.5, "white", "700", lh=15)
            yy = y + 66
            for k in fw.kids[c["num"]]:
                yy = text(x + 12, yy, wrap(f'{k["num"]} {fw.title(k)}', 40), 10.5, INK, lh=13.5) + 8
        y += (mh + 26) if ops else 0
        text(20, y, ["MANAGEMENT AND SUPPORT SERVICES" if ops else "PROCESS CATEGORIES (this edition does not state an operating / support split)"], 11, TEAL, "700"); y += 10
        for c in mgt:
            kids = fw.kids[c["num"]]
            per_row = 4; cw = (W - 40 - 250 - 12) / per_row
            rows_ = [kids[i:i + per_row] for i in range(0, len(kids), per_row)]
            lens = [max(len(wrap(f'{k["num"]} {fw.title(k)}', int(cw / 6.0))) for k in r) for r in rows_]
            hl = wrap(f'{c["num"]} {fw.title(c)}', 30)[:4]
            h = max(46, 10 + sum(l * 13.5 + 8 for l in lens) + 4, 16 + len(hl) * 15 + 6)
            rect(20, y, 250, h, TEAL)
            text(30, y + 20, hl, 12.5, "white", "700", lh=15)
            rect(282, y, W - 40 - 262, h, PALE2, BORDER2)
            yy = y + 8
            for r, l in zip(rows_, lens):
                for j, k in enumerate(r):
                    text(292 + j * cw, yy + 12, wrap(f'{k["num"]} {fw.title(k)}', int(cw / 6.0)), 10.5, INK, lh=13.5)
                yy += l * 13.5 + 8
            y += h + 10
        H = int(y + 90)
        parts[parts.index("@@HEAD@@")] = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="white"/>'
    # attribution footer (licence condition for derivative works)
    if a.cat:
        yf = H - 70; Wf = W
    else:
        yf = y + 12; Wf = W
    text(20, yf, wrap(foot, int((Wf - 40) / 5.1)), 8.5, "#55606E", lh=11)
    parts.append("</svg>")
    out = a.output or ("pcf_landscape.svg" if not a.cat else f"pcf_{a.cat}_detail.svg")
    Path(out).write_text("\n".join(parts), encoding="utf-8")
    msg = f"wrote {out}"
    if a.png:
        try:
            import cairosvg
            png = str(Path(out).with_suffix(".png"))
            cairosvg.svg2png(url=out, write_to=png, scale=2)
            msg += f" and {png}"
        except Exception as e:
            msg += f" (PNG skipped: {e})"
    print(msg)


# ----------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--framework", help="framework id from data/frameworks.json (default: latest cross-industry)")
    ap.add_argument("--version", help="framework version (default: latest loaded)")
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("info", help="list datasets, counts, provenance"); s.set_defaults(fn=cmd_info)
    s = sp.add_parser("show", help="show node(s) by number (9.2.1) or 5-digit ID (10743)"); s.add_argument("refs", nargs="+"); s.add_argument("--json", action="store_true"); s.set_defaults(fn=cmd_show)
    s = sp.add_parser("tree", help="outline a subtree (no ref = whole framework)"); s.add_argument("ref", nargs="?"); s.add_argument("--depth", type=int); s.add_argument("--ids", action="store_true"); s.set_defaults(fn=cmd_tree)
    s = sp.add_parser("search", help="find candidate PCF nodes for a process description"); s.add_argument("query"); s.add_argument("-n", type=int, default=15)
    s.add_argument("--level", help="e.g. 3 or 3,4"); s.add_argument("--cat", help="restrict to category number, e.g. 9"); s.add_argument("--scope", help="restrict to a subtree, e.g. 9.2"); s.add_argument("--json", action="store_true"); s.set_defaults(fn=cmd_search)
    s = sp.add_parser("validate", help="check PCF references in .bpmn/.md/.txt/.json files against the dataset"); s.add_argument("files", nargs="+"); s.add_argument("-v", "--verbose", action="store_true"); s.set_defaults(fn=cmd_validate)
    s = sp.add_parser("rollup", help="coverage of PCF groups by a mapping file (csv/json/xlsx with item + pcf columns)"); s.add_argument("mapfile"); s.add_argument("--level", type=int, default=2); s.add_argument("--scope"); s.add_argument("--format", choices=["md", "json"], default="md"); s.set_defaults(fn=cmd_rollup)
    s = sp.add_parser("export", help="flatten a subtree to csv/xlsx/md; --register adds register columns"); s.add_argument("refs", nargs="*"); s.add_argument("--depth", type=int); s.add_argument("--max-level", type=int, default=5)
    s.add_argument("--format", choices=["xlsx", "csv", "md"], default=None, help="default: from the -o extension, else xlsx"); s.add_argument("--register", action="store_true"); s.add_argument("--rad", action="store_true", help="add activity-type tag and Responsible/Approve/Deliver columns"); s.add_argument("--actions", action="store_true", help="add action-item, owner, due date and priority columns"); s.add_argument("-o", "--output"); s.set_defaults(fn=cmd_export)
    s = sp.add_parser("diff", help="crosswalk two datasets on 5-digit ID, e.g. 'apqc-pcf-cross-industry@8.0' vs an industry set"); s.add_argument("left"); s.add_argument("right"); s.add_argument("--limit", type=int, default=25); s.add_argument("--csv"); s.set_defaults(fn=cmd_diff)
    s = sp.add_parser("tenets", help="APQC's Seven Tenets of Process Management aligned to PCF nodes"); s.add_argument("tenet", nargs="?", help="1-7 or name"); s.add_argument("--check", action="store_true"); s.add_argument("--json", dest="json_out", action="store_true"); s.set_defaults(fn=cmd_tenets)
    s = sp.add_parser("gloss", help="look up/search the APQC OSB glossary (973 terms); --refs / --pcf resolve its v6.0 PCF links to the loaded PCF"); s.add_argument("query", nargs="?"); s.add_argument("--search", action="store_true", help="search titles and definitions")
    s.add_argument("-n", type=int, default=8); s.add_argument("--refs", action="store_true", help="list all PCF cross-references and their v8.0 crosswalk"); s.add_argument("--pcf", help="terms citing this PCF node (by ID)"); s.add_argument("--json", dest="json_out", action="store_true"); s.set_defaults(fn=cmd_gloss)
    s = sp.add_parser("sipoc", help="pre-filled SIPOC skeleton for a PCF node (candidate steps from PCF children; S/I/O/C left blank for evidence)"); s.add_argument("ref"); s.add_argument("--format", choices=["md", "xlsx"], default=None, help="default: from the -o extension, else md"); s.add_argument("--max-steps", type=int, default=7); s.add_argument("-o", "--output"); s.set_defaults(fn=cmd_sipoc)
    s = sp.add_parser("choose", help="the framework choices to put to the user (ask which industry applies); --json for tappable options"); s.add_argument("description", nargs="?"); s.add_argument("--json", dest="json_out", action="store_true"); s.set_defaults(fn=cmd_choose)
    s = sp.add_parser("config", help="show or change the framework default and the ask-which-industry setting"); s.add_argument("--set-default", metavar="NAME", help="framework to use when none is named ('none' to clear)"); s.add_argument("--ask", choices=["on", "off"], help="whether to ask which industry applies when the user has not said"); s.add_argument("--suggest", metavar="A,B", help="frameworks to offer first when asking"); s.set_defaults(fn=cmd_config)
    s = sp.add_parser("compare-all", help="how every loaded framework differs from a base, joined on ID"); s.add_argument("--base"); s.add_argument("--json", dest="json_out", action="store_true"); s.set_defaults(fn=cmd_compare_all)
    s = sp.add_parser("delta", help="what a framework adds to (or drops from) a base: delta banking --level 2,3 [--removed]"); s.add_argument("framework_arg"); s.add_argument("--base"); s.add_argument("--level", help="e.g. 2,3 (default 2,3)"); s.add_argument("--removed", action="store_true"); s.add_argument("--limit", type=int, default=60); s.set_defaults(fn=cmd_delta)
    s = sp.add_parser("bases", help="rank loaded frameworks as a starting point for a described industry or business"); s.add_argument("description"); s.add_argument("-n", type=int, default=5); s.set_defaults(fn=cmd_bases)
    s = sp.add_parser("check", help="integrity and style checks for any framework (orphans, gaps, placeholders, local-ID rules)"); s.add_argument("framework_arg"); s.add_argument("--strict", action="store_true"); s.add_argument("--limit", type=int, default=25); s.set_defaults(fn=cmd_check)
    s = sp.add_parser("scaffold", help="print a build spec template (add --geography for jurisdiction anchor points)"); s.add_argument("--base"); s.add_argument("--industry"); s.add_argument("--geography"); s.add_argument("-o", "--output"); s.set_defaults(fn=cmd_scaffold)
    s = sp.add_parser("build", help="derive a NEW framework from a base using a JSON spec of operations (exclude, rename, define, tag, add, move, graft)"); s.add_argument("spec"); s.add_argument("-o", "--out", help="output folder (default ./pcf_custom)"); s.add_argument("--register", action="store_true"); s.set_defaults(fn=cmd_build)
    s = sp.add_parser("landscape", help="draw the L1/L2 map (or one category in detail) as SVG/PNG"); s.add_argument("--cat", help="category to detail, e.g. 9"); s.add_argument("--level", type=int, default=3, help="with --cat: 2 or 3")
    s.add_argument("--png", action="store_true"); s.add_argument("--theme", choices=["default", "slate"], default="default", help="colour theme"); s.add_argument("-o", "--output"); s.set_defaults(fn=cmd_landscape)
    a = ap.parse_args(); _framework_note(a); a.fn(a)


if __name__ == "__main__":
    main()
