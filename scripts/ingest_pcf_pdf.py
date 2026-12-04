#!/usr/bin/env python3
"""Ingest an APQC PCF PDF (cross-industry or industry) into a dataset the toolkit can use.

    python ingest_pcf_pdf.py <file.pdf> --id apqc-pcf-<slug> --kind industry [--version 7.2.2] \
        [--name "APQC PCF - Upstream Petroleum v7.2.2"] [--published "March 2025"] [--operating 6] \
        [--out ../data] [--register] [--compare existing.json] [--strict] [--force]

How it reads the PDF (word coordinates, per page, so it survives layout differences between PCF editions):
  1. content pages = pages with many "(12345)" IDs;
  2. body font = most common size; larger words are category headers, smaller words are footers;
  3. each page's two columns are found from the widest empty vertical band (single-column pages work too);
  4. lines are rebuilt per column, entries "<number> <name> (<id>)" are joined across wrapped lines;
  5. level and parent come from the number (any depth); elements with no ID are kept (pcf_id null) and flagged;
  6. integrity checks: IDs in raw text vs IDs parsed (as multisets), orphans; numbering gaps are warnings
     (industry PCFs have real gaps) unless --strict.
It never guesses silently: anomalies are printed, and nothing is written when checks fail unless --force.
Front matter is captured too: title, version, base cross-industry version, contributors, licence block.
"""
import argparse, collections, datetime, hashlib, json, re, sys
from pathlib import Path

try:
    import pdfplumber
except ImportError:
    sys.exit("pdfplumber is required: pip install pdfplumber --break-system-packages")

LEVELS = {1: "Category", 2: "Process Group", 3: "Process", 4: "Activity", 5: "Task", 6: "Sub-task (level 6)"}
ID_RE = re.compile(r"\(\s*(\d{5,6})\s*\)")
NUM_RE = re.compile(r"^(\d{1,2}(?:\.\d{1,2})+)\.?\s*(?:(?=[A-Za-z\u2018\u201c'\"(\[]|\d{1,2}(?:\.\d{1,2})+\s+[A-Za-z])(.*))?$")
HEAD_RE = re.compile(r"^(\d{1,2})(?:\.0)?\s+(?=[A-Za-z])(.*)$")   # "10.0 Name" or "10 Name" (some editions omit .0)


def page_words(page):
    return page.extract_words(extra_attrs=["size"], keep_blank_chars=False, use_text_flow=False)


def is_content_page(words):
    return sum(1 for w in words if re.fullmatch(r"\(\d{5,6}\)[.,;]?", w["text"])) >= 12


def find_split(words, width):
    """Centre of the widest word-free vertical band near the middle of the page; None if single column."""
    if not words:
        return None
    lo, hi = int(width * 0.30), int(width * 0.70)
    best, centre = 0, None
    x = lo
    while x < hi:
        if any(w["x0"] < x < w["x1"] for w in words):
            x += 1; continue
        run = 1
        while x + run < hi and not any(w["x0"] < x + run < w["x1"] for w in words):
            run += 1
        if run > best:
            best, centre = run, x + run / 2
        x += run
    return centre if best >= 5 else None


def cluster_lines(words):
    lines, cur, cur_top = [], [], None
    for w in sorted(words, key=lambda w: (round(w["top"], 1), w["x0"])):
        if cur_top is None or abs(w["top"] - cur_top) <= 2.5:
            cur.append(w); cur_top = w["top"] if cur_top is None else (cur_top + w["top"]) / 2
        else:
            lines.append(cur); cur, cur_top = [w], w["top"]
    if cur:
        lines.append(cur)
    return [" ".join(x["text"] for x in sorted(l, key=lambda w: w["x0"])) for l in lines]


def clean_name(nm):
    nm = re.sub(r"\s+", " ", nm).strip()
    nm = re.sub(r"(\w)- (\w)", r"\1-\2", nm)      # line-wrap hyphen: "value- added"
    nm = re.sub(r"/ (\w)", r"/\1", nm)
    return nm


def read_pdf(path, first=None, last=None):
    pdf = pdfplumber.open(path)
    pages = []
    for i, p in enumerate(pdf.pages, 1):
        if first and (i < first or (last and i > last)):
            continue
        pages.append((i, p, page_words(p)))
    if not first:
        flags = [is_content_page(w) for _, _, w in pages]
        if not any(flags):
            sys.exit("no content pages found (no pages with many (12345) IDs)")
        a = flags.index(True); b = len(flags) - 1 - flags[::-1].index(True)
        pages = pages[a:b + 1]
    return pdf, pages


def parse_pages(pages):
    sizes = collections.Counter(round(w["size"], 1) for _, _, ws in pages for w in ws)
    body = sizes.most_common(1)[0][0]
    body_lines, head_lines, splits = [], [], []
    for pn, p, ws in pages:
        H = float(p.height)
        keep = [w for w in ws if w["top"] < H - 28 and w["size"] >= body - 1.2]
        heads = [w for w in keep if w["size"] >= body + 2]
        bodyw = [w for w in keep if w["size"] < body + 2]
        for ln in cluster_lines(heads):
            head_lines.append((pn, ln))
        split = find_split(bodyw, float(p.width))
        splits.append(split)
        cols = [bodyw] if split is None else [[w for w in bodyw if (w["x0"] + w["x1"]) / 2 < split], [w for w in bodyw if (w["x0"] + w["x1"]) / 2 >= split]]
        for c in cols:
            for ln in cluster_lines(c):
                s = ln.strip()
                if s and "ALL RIGHTS RESERVED" not in s and not s.startswith("Permission granted"):
                    body_lines.append((pn, s))
    return body_lines, head_lines, body, splits


def build_entries(body_lines, head_lines):
    cats, i, cat_dups = {}, 0, collections.Counter()
    texts = [re.sub(r"^(\d{1,2}(?:\.0)?)\s+\1\s+", r"\1 ", t) for _, t in head_lines]   # "2.0 2.0 Name" (source typo)
    while i < len(texts):
        m = HEAD_RE.match(texts[i])
        if m:
            cnum = f"{int(m.group(1))}.0"
            txt, j = m.group(2), i
            while not ID_RE.search(txt) and j + 1 < len(texts) and j - i < 3 and not HEAD_RE.match(texts[j + 1]):
                j += 1; txt += " " + texts[j]
            mm = re.match(r"^(.*?)\s*\(\s*(\d{5,6})\s*\)", txt)
            if cnum in cats and mm:
                cat_dups[mm.group(2)[:5]] += 1          # a header repeated on a later page (counted so the ID check still reconciles)
            if cnum not in cats:
                if mm:
                    cats[cnum] = dict(num=cnum, name=clean_name(mm.group(1)), raw_id=mm.group(2), page=head_lines[i][0])
                else:
                    cats[cnum] = dict(num=cnum, name=clean_name(re.sub(r"\(.*$", "", txt)), raw_id=None, page=head_lines[i][0])
            i = j + 1
        else:
            i += 1
    entries, cur = [], None
    for pn, s in body_lines:
        m = NUM_RE.match(s)
        if m and not (m.group(1).endswith(".0") and m.group(1) in cats):
            cur = dict(num=m.group(1), text=(m.group(2) or "").strip(), page=pn); entries.append(cur)
        elif cur is not None:
            cur["text"] += " " + s
    repair_entries(entries)
    return cats, entries, cat_dups


def repair_entries(entries):
    """Two layout repairs, both flagged on the entry:
    (a) stray double number: '11.1.5.1 11.1.4.6 Report ...' -> the second number is the real one;
    (b) orphan continuation: an entry that wraps across a column break leaves its tail ('strategy (10927)') at the top of the
        next column, where it is glued to an unrelated entry that already has its own ID. The tail is moved back to the nearest
        earlier entry on the same page that has no ID yet."""
    for e in entries:
        m = re.match(r"^(\d{1,2}(?:\.\d{1,2})+)\s+(.*)$", e["text"])
        if m and not ID_RE.search(e["text"][:m.start(2)]):
            e["notes"] = e.get("notes", []) + [f"layout: stray number prefix {e['num']} before {m.group(1)}; {m.group(1)} used"]
            e["num"], e["text"] = m.group(1), m.group(2)
    for k, e in enumerate(entries):
        mm = list(ID_RE.finditer(e["text"]))
        if len(mm) < 2:
            continue
        cut = mm[0].end()
        tail = e["text"][cut:].strip()
        if not ID_RE.search(tail):
            continue
        target = None
        for j in range(k - 1, -1, -1):
            if entries[j]["page"] != e["page"]:
                break
            if not ID_RE.search(entries[j]["text"]):
                target = entries[j]; break
        if target is not None:
            target["text"] += " " + tail
            target["notes"] = target.get("notes", []) + ["layout: continuation relocated from the next column"]
            e["text"] = e["text"][:cut]


def split_name_id(text):
    t = re.sub(r"\s+", " ", text).strip()
    m = ID_RE.search(t)
    if m:
        return clean_name(t[:m.start()]), m.group(1), t[m.end():].strip(" ,;")
    m2 = re.match(r"^(.*?)\s+(\d{5})\)\s*$", t)           # printed without the opening bracket
    if m2:
        return clean_name(m2.group(1)), m2.group(2), "NOPAREN"
    return clean_name(t), None, ""


def column_text(page):
    """Page text in reading order for two-column pages (left column, then right)."""
    ws = [w for w in page_words(page) if w["top"] < float(page.height) - 28]
    sp = find_split(ws, float(page.width))
    cols = [ws] if sp is None else [[w for w in ws if (w["x0"] + w["x1"]) / 2 < sp], [w for w in ws if (w["x0"] + w["x1"]) / 2 >= sp]]
    return "\n".join("\n".join(cluster_lines(c)) for c in cols)


def front_matter(pdf):
    t = "\n".join(column_text(p) for p in pdf.pages[:5])
    fm = {}
    m = re.search(r"Version\s+(\d+(?:\.\d+){1,3})", t)
    fm["version_printed"] = m.group(1) if m else None
    m = re.search(r"((?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4})", t)
    fm["published_printed"] = m.group(1) if m else None
    m = re.search(r"Cross[- ]Industry\s+PCF\S*\s+v?(\d+\.\d+\.\d+)", t, re.I)
    fm["base_cross_industry_version"] = m.group(1) if m else None
    sent = re.findall(r"[^.\n]*(?:in conjunction with|support of|provided the subject)[^.]*\.", t.replace("\n", " "))
    fm["contributors_text"] = [re.sub(r"\s+", " ", s).strip() for s in sent][:3]
    m = re.search(r"(COPYRIGHT AND ATTRIBUTION.*?)(?:ABOUT APQC|LOOKING FORWARD|$)", t, re.S)
    lic = re.sub(r"\s+", " ", m.group(1)).strip() if m else None
    fm["licence_text"] = lic[:1600] if lic else None
    fm["copyright_lines"] = sorted(set(re.findall(r"(?:©|\(c\))\s*\d{4}\s+APQC", t)))
    flat = re.sub(r"\s+", " ", t)
    sents = re.findall(r"[^.]*?(?:compliant with|in conjunction with|support of|subject matter expert|intellectual property to create|feedback from)[^.]*\.", flat)
    seen = []
    for x in sents:
        x = x.strip()
        if x not in seen and len(x) < 400:
            seen.append(x)
    fm["provenance_text"] = seen[:6]
    m = re.search(r"compliant with the most recent information in ([^.]*?(?:v|version\s)\s?\d+(?:\.\d+)+)", flat, re.I)
    fm["alignment_text"] = ("compliant with the most recent information in " + m.group(1).strip()) if m else None
    return fm


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pdf"); ap.add_argument("--id", required=True); ap.add_argument("--kind", default="industry", choices=["cross-industry", "industry", "custom"])
    ap.add_argument("--version"); ap.add_argument("--name"); ap.add_argument("--published", default=""); ap.add_argument("--industry", default="")
    ap.add_argument("--operating", type=int, default=6, help="number of operating-process categories (1..N); the rest are management and support")
    ap.add_argument("--first-page", type=int); ap.add_argument("--last-page", type=int)
    ap.add_argument("--out", default=str(Path(__file__).resolve().parent.parent / "data"))
    ap.add_argument("--fix", action="append", default=[], metavar="OLD=NEW", help="correct a source numbering typo, e.g. 9.87.5.5=9.8.5.5 (recorded as a flag on the node)")
    ap.add_argument("--register", action="store_true"); ap.add_argument("--force", action="store_true"); ap.add_argument("--strict", action="store_true"); ap.add_argument("--compare"); ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args()
    pdf, pages = read_pdf(a.pdf, a.first_page, a.last_page)
    fm = front_matter(pdf)
    version = a.version or fm["version_printed"] or "unknown"
    body_lines, head_lines, body, splits = parse_pages(pages)
    cats, entries, cat_dups = build_entries(body_lines, head_lines)
    fixes = dict(x.split("=", 1) for x in a.fix)
    used_fixes = set()
    for e in entries:
        _, pid_, _ = split_name_id(e["text"])
        for k in (f"{e['num']}:{(pid_ or '')[:5]}", e["num"]):
            if k in fixes:
                e["notes"] = e.get("notes", []) + [f"source_typo: number printed as {e['num']}; corrected to {fixes[k]} (operator-supplied --fix)"]
                e["num"] = fixes[k]; used_fixes.add(k); break
    for k in fixes:
        if k not in used_fixes:
            print(f"  warn: --fix {k} matched nothing")
    print(f"content pages {pages[0][0]}-{pages[-1][0]}, body font {body}pt, columns found on {sum(1 for s in splits if s)} of {len(splits)} pages")
    issues, rows = [], []
    for e in entries:
        name, pid, rest = split_name_id(e["text"])
        fl = []
        if pid is None:
            fl.append("no_id_in_source: element printed without a 5-digit ID (likely an industry-specific addition)")
        elif len(pid) == 6:
            fl.append(f"source_typo: ID printed with 6 digits ({pid}); read as {pid[:5]}"); pid = pid[:5]
        if rest == "NOPAREN":
            fl.append("source_typo: ID printed without the opening bracket")
        elif rest:
            issues.append(f"{e['num']}: text after ID: {rest[:60]!r}")
        if not name:
            issues.append(f"{e['num']}: empty name")
        fl += e.get("notes", [])
        rows.append(dict(num=e["num"], pcf_id=pid, name=name, pdf_page=e["page"], **({"flags": fl} if fl else {})))
    for k, c in cats.items():
        rows.append(dict(num=k, pcf_id=c["raw_id"][:5] if c["raw_id"] else None, name=c["name"], pdf_page=c["page"]))
    seen, dups, collisions = {}, [], []
    canon = lambda r: (re.sub(r"\s+", "", (r["name"] or "").lower()), r["pcf_id"])
    for r in rows:
        if r["num"] in seen:
            if canon(r) == canon(seen[r["num"]]):
                dups.append(r["num"]); seen[r["num"]].setdefault("flags", []).append("source_duplicate: listed more than once in source; stored once"); continue
            collisions.append((r["num"], seen[r["num"]], r)); continue      # different element, same number: never drop silently
        seen[r["num"]] = r
    def key(n):
        t = tuple(int(x) for x in n.split("."))
        return (t[0],) if n.endswith(".0") else t
    nodes = sorted(seen.values(), key=lambda r: key(r["num"]))
    for n in nodes:
        parts = n["num"].split(".")
        n["level"] = 1 if n["num"].endswith(".0") else len(parts)
        n["parent"] = None if n["level"] == 1 else (parts[0] + ".0" if len(parts) == 2 else ".".join(parts[:-1]))
    nums = {n["num"] for n in nodes}
    errors, warns = [], []
    for num, x, y in collisions:
        errors.append(f"number collision {num}: '{x['name'][:45]}' ({x['pcf_id']}) vs '{y['name'][:45]}' ({y['pcf_id']}); decide which is misnumbered and pass --fix {num}:<id>=<correct number>")
    errors += [f"orphan (parent missing): {n['num']}" for n in nodes if n["parent"] and n["parent"] not in nums]
    kids = collections.defaultdict(list)
    for n in nodes:
        if n["parent"]:
            kids[n["parent"]].append(int(n["num"].split(".")[-1]))
    gaps = {p: sorted(v) for p, v in kids.items() if sorted(v) != list(range(1, len(v) + 1))}
    (errors if a.strict else warns).extend(f"numbering gap under {p}: {v}" for p, v in list(gaps.items())[:40])
    raw = collections.Counter()
    for pn, p, ws in pages:
        txt = " ".join(w["text"] for w in sorted(ws, key=lambda w: (round(w["top"]), w["x0"])) if w["top"] < float(p.height) - 28 and w["size"] >= body - 1.2)
        for m in re.finditer(r"\(\s*(\d{5,6})\s*\)|(?<![\d(])(\d{5})\)", txt):
            raw[(m.group(1) or m.group(2))[:5]] += 1
    mine = collections.Counter(r["pcf_id"] for r in rows if r["pcf_id"]); mine.update(cat_dups)
    for pid in raw:
        if raw[pid] != mine.get(pid, 0):
            errors.append(f"ID {pid}: {raw[pid]} in raw text, {mine.get(pid, 0)} parsed")
    for pid in mine:
        if pid not in raw:
            errors.append(f"ID {pid}: parsed but not in raw text")
    byid = collections.defaultdict(list)
    for n in nodes:
        if n["pcf_id"]:
            byid[n["pcf_id"]].append(n["num"])
    for n in nodes:
        if n["pcf_id"] and len(byid[n["pcf_id"]]) > 1:
            n.setdefault("flags", []).append("shared_pcf_id: also " + ", ".join(x for x in byid[n["pcf_id"]] if x != n["num"]))
    noid = sum(1 for n in nodes if not n["pcf_id"])
    counts = dict(sorted(collections.Counter(n["level"] for n in nodes).items()))
    print(f"{len(entries)} entries read, {len(nodes)} nodes, levels {counts}, {noid} without ID, {len(dups)} duplicate listings")
    if not a.quiet:
        for i in issues[:25]: print("  note:", i)
        if len(issues) > 25: print(f"  note: ... {len(issues) - 25} more")
        for w in warns[:12]: print("  warn:", w)
        if len(warns) > 12: print(f"  warn: ... {len(warns) - 12} more")
    for e in errors[:25]:
        print("  ERROR:", e)
    if len(errors) > 25: print(f"  ERROR: ... {len(errors) - 25} more")
    if a.compare:
        old = {n["num"]: n for n in json.loads(Path(a.compare).read_text())["nodes"]}
        diffs = [n["num"] for n in nodes if n["num"] not in old or old[n["num"]]["pcf_id"] != n["pcf_id"] or old[n["num"]]["name"] != n["name"]]
        diffs += [k for k in old if k not in seen]
        print(f"compare vs {a.compare}: {'IDENTICAL on number, ID and name' if not diffs else str(len(diffs)) + ' differences: ' + ', '.join(diffs[:20])}")
    if errors and not a.force:
        sys.exit("Integrity errors: nothing written (use --force only after reading the report).")
    sha = hashlib.sha256(Path(a.pdf).read_bytes()).hexdigest()
    ncat = sum(1 for n in nodes if n["level"] == 1)
    meta = dict(framework_id=a.id, name=a.name or a.id, kind=a.kind, industry=a.industry, version=version, published=a.published or fm["published_printed"] or "",
                publisher="APQC", source_document=Path(a.pdf).name, source_sha256=sha, source_pages=len(pdf.pages), source_supplied_by="user upload",
                extracted=datetime.date.today().isoformat(), content="names + 5-digit PCF IDs + hierarchy; no definitions or measures unless stated",
                levels=LEVELS, counts={str(k): v for k, v in counts.items()}, total=len(nodes), categories=ncat, operating_categories=min(a.operating, ncat),
                base_cross_industry_version=fm["base_cross_industry_version"], contributors_text=fm["contributors_text"], copyright_lines=fm["copyright_lines"],
                licence_text=fm["licence_text"], origin="apqc-published",
                attribution=("APQC Process Classification Framework (PCF) is an open standard developed by APQC, a nonprofit that promotes benchmarking and best practices worldwide. "
                             "The PCF is intended to facilitate organizational improvement through process management and benchmarking, regardless of industry, size, or geography. "
                             "To download the full PCF or industry-specific versions of the PCF, as well as associated measures and benchmarking, please visit www.apqc.org/pcf."))
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    stem = f"pcf_{a.id.replace('apqc-pcf-', '').replace('-', '_')}_v{version}"
    (out / f"{stem}.json").write_text(json.dumps(dict(meta=meta, nodes=nodes), indent=0, ensure_ascii=False))
    print(f"wrote {out / (stem + '.json')}")
    if a.register:
        reg_p = out / "frameworks.json"
        reg = json.loads(reg_p.read_text()) if reg_p.exists() else []
        reg = [e for e in reg if not (e["id"] == a.id and e["version"] == version)]
        reg.append(dict(id=a.id, version=version, file=f"{stem}.json", kind=a.kind, industry=a.industry, status="loaded", published=meta["published"]))
        reg_p.write_text(json.dumps(reg, indent=1)); print("registered in frameworks.json")


if __name__ == "__main__":
    main()
