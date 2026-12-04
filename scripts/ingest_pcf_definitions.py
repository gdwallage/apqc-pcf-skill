#!/usr/bin/env python3
"""Ingest an APQC "definitions edition" of a PCF (single column; each element has a definition) into a dataset.

Built for the NACE Corrosion Process Classification Framework v1.1.1 (a PCF with definitions, selected KPIs and
industry-specific guidance), and reusable for any PDF with the same pattern:

    python ingest_pcf_definitions.py <file.pdf> --id apqc-pcf-<slug> --industry "Corrosion management" \
        --first-page 4 --last-page 259 [--version 1.1.1] [--published "December 2018"] [--out ../data] [--register]

Reading rules (checked on the NACE edition; verify the report before trusting another PDF):
  - element headings are set in a distinct heading font ("<number> <name> (<5-digit id>)", may wrap, may lack an ID);
  - the first indent level under a heading is the generic definition; text indented further (>= 20pt) is
    industry-specific guidance and is stored separately as industry_notes;
  - category intro pages carry a description, "Key Performance Indicators:" bullets and a "Process Insight:" paragraph;
  - running headers "( 1.1 ... continued )" and footers are dropped.
Elements without an ID are kept and flagged (industry-specific additions).
"""
import argparse, collections, datetime, hashlib, json, re, sys
from pathlib import Path

try:
    import pdfplumber
except ImportError:
    sys.exit("pdfplumber is required: pip install pdfplumber --break-system-packages")

LEVELS = {1: "Category", 2: "Process Group", 3: "Process", 4: "Activity", 5: "Task", 6: "Sub-task (level 6)"}
HEAD = re.compile(r"^(\d{1,2}(?:\.\d{1,2})*)\s+(.+?)\s*(?:\(\s*(\d{5,6})\s*\)?)?\s*$")   # tolerates "(20846" and "(16404 )" in the source


def page_lines(page, heading_font):
    ws = page.extract_words(extra_attrs=["size", "fontname"], keep_blank_chars=False)
    ws = [w for w in ws if w["top"] < float(page.height) - 30]
    rows, cur, top = [], [], None
    for w in sorted(ws, key=lambda w: (round(w["top"], 1), w["x0"])):
        if top is None or abs(w["top"] - top) <= 2.5:
            cur.append(w); top = w["top"] if top is None else (top + w["top"]) / 2
        else:
            rows.append(cur); cur, top = [w], w["top"]
    if cur:
        rows.append(cur)
    out = []
    for r in rows:
        r.sort(key=lambda w: w["x0"])
        text = re.sub(r"\s+", " ", " ".join(w["text"] for w in r)).strip()
        if not text or text.startswith("Permission granted") or re.match(r"^\(.*continued\s*\)$", text) or "ALL RIGHTS RESERVED" in text:
            continue
        out.append(dict(top=r[0]["top"], x0=r[0]["x0"], size=max(w["size"] for w in r), font=r[0]["fontname"], text=text,
                        heading=heading_font in r[0]["fontname"]))
    return out


def is_degenerate(page):
    ws = page.extract_words(extra_attrs=["size"])
    return len(ws) > 50 and len({round(w["top"]) for w in ws}) <= 2


def stream_page_lines(page, flagged):
    """Pages whose text layer lost its geometry (all words at one position): rebuild from content-stream order."""
    ws = page.extract_words(extra_attrs=["size"])
    txt = " ".join(w["text"] for w in ws)
    txt = re.sub(r"PB\s+Permission granted to photocopy.*?RESERVED\.", " ", txt)
    txt = re.sub(r"\(\s*\d+(?:\.\d+)*[^()]*continued\s*\)", " ", txt)
    pat = re.compile(r"(?<!\d)(?<!\d\.)(\d{1,2}(?:\.\d{1,2}){2,})\s+([A-Z][^()]*?)\s*\((\d{5,6})\)")
    marks = list(pat.finditer(txt))
    out, top = [], 100.0
    for k, m in enumerate(marks):
        end = marks[k + 1].start() if k + 1 < len(marks) else len(txt)
        body = txt[m.end():end].strip()
        out.append(dict(top=top, x0=90, size=10, font="GillSans-rebuilt", text=f"{m.group(1)} {m.group(2)} ({m.group(3)})", heading=True)); top += 15
        if body:
            out.append(dict(top=top, x0=96, size=10, font="rebuilt", text=body, heading=False)); top += 15
        flagged.add(m.group(1))
    return out


def clean(t):
    t = re.sub(r"\s+", " ", t).strip()
    t = re.sub(r"(\w)- (\w)", r"\1-\2", t)
    return t


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pdf"); ap.add_argument("--id", required=True); ap.add_argument("--industry", default=""); ap.add_argument("--name")
    ap.add_argument("--version", default="unknown"); ap.add_argument("--published", default="")
    ap.add_argument("--first-page", type=int, required=True); ap.add_argument("--last-page", type=int, required=True)
    ap.add_argument("--heading-font", default="GillSans", help="substring of the heading font name")
    ap.add_argument("--indent", type=float, default=20.0, help="extra indent (pt) marking industry-specific paragraphs")
    ap.add_argument("--fix", action="append", default=[], metavar="OLD:ID=NEW", help="correct a source numbering typo, e.g. 3.2.2.4:17683=3.3.2.4"); ap.add_argument("--base-version"); ap.add_argument("--operating", type=int, default=6)
    ap.add_argument("--out", default=str(Path(__file__).resolve().parent.parent / "data")); ap.add_argument("--register", action="store_true"); ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    pdf = pdfplumber.open(a.pdf)
    seq, stream_nums = [], set()
    for pn in range(a.first_page, a.last_page + 1):
        pg = pdf.pages[pn - 1]
        lines_ = stream_page_lines(pg, stream_nums) if is_degenerate(pg) else page_lines(pg, a.heading_font)
        if is_degenerate(pg):
            print(f"  note: page {pn} has a damaged text layer; rebuilt from content-stream order (industry notes not separated)")
        for ln in lines_:
            ln["page"] = pn; seq.append(ln)
    # headings (merge wrapped heading lines)
    blocks, cur, i = [], None, 0
    while i < len(seq):
        ln = seq[i]
        m = HEAD.match(ln["text"]) if ln["heading"] else None
        if m and re.match(r"^\d", ln["text"]):
            text = ln["text"]
            while not re.search(r"\(\s*\d{5,6}\s*\)?\s*$", text) and i + 1 < len(seq) and seq[i + 1]["heading"] and not re.match(r"^\d{1,2}(\.\d{1,2})*\s", seq[i + 1]["text"]) and seq[i + 1]["x0"] > 0:
                i += 1; text += " " + seq[i]["text"]
            m = HEAD.match(text)
            cur = dict(num=m.group(1), name=clean(m.group(2)), raw_id=m.group(3), page=ln["page"], lines=[], size=ln["size"])
            blocks.append(cur)
        elif cur is not None:
            cur["lines"].append(ln)
        i += 1
    nodes, cats = [], {}
    problems = []
    fixes = dict(x.split("=", 1) for x in a.fix)
    typo_flag = {}
    for b in blocks:
        key = f"{b['num']}:{(b['raw_id'] or '')[:5]}"
        if key in fixes:
            typo_flag[fixes[key]] = f"source_typo: number printed as {b['num']}; corrected to {fixes[key]} (operator-supplied --fix)"
            b["num"] = fixes[key]
    for b in blocks:
        num = b["num"]
        if re.fullmatch(r"\d{1,2}", num):
            num += ".0"
        lines = b["lines"]
        # category intro: description, KPIs, insight
        if num.endswith(".0"):
            desc, kpis, insight, mode = [], [], [], "desc"
            for ln in lines:
                t = ln["text"]
                if t.startswith("Key Performance Indicators"):
                    mode = "kpi"; continue
                if t.startswith("Process Insight"):
                    mode = "insight"; continue
                if mode == "kpi" and t.startswith("•"):
                    kpis.append(clean(t.lstrip("• ").strip())); continue
                (desc if mode == "desc" else insight if mode == "insight" else desc).append(t)
            cats[num] = dict(description=clean(" ".join(desc)), kpis=kpis, process_insight=clean(" ".join(insight)))
            definition, notes = None, []
        else:
            body = [l for l in lines if l["text"] != "" ]
            if body:
                base = min(l["x0"] for l in body)
            paras, cur_p, last_top = [], None, None
            for l in body:
                new_par = last_top is None or (l["top"] - last_top) > 18 or l["page"] != (cur_p["page"] if cur_p else l["page"])
                ind = l["x0"] > base + a.indent
                if cur_p is None or new_par or ind != cur_p["ind"]:
                    cur_p = dict(text=l["text"], ind=ind, page=l["page"]); paras.append(cur_p)
                else:
                    cur_p["text"] += " " + l["text"]
                last_top = l["top"]
            gen = [clean(p["text"]) for p in paras if not p["ind"]]
            ind_ = [clean(p["text"]) for p in paras if p["ind"]]
            definition, notes = ("\n\n".join(gen) if gen else None), ind_
        nid = b["raw_id"][:5] if b["raw_id"] else None
        parts = num.split(".")
        level = 1 if num.endswith(".0") else len(parts)
        parent = None if level == 1 else (parts[0] + ".0" if len(parts) == 2 else ".".join(parts[:-1]))
        fl = []
        if nid is None and level > 1:
            fl.append("no_id_in_source: element printed without a 5-digit ID (likely an industry-specific addition)")
        if b["raw_id"] and len(b["raw_id"]) == 6:
            fl.append(f"source_typo: ID printed with 6 digits ({b['raw_id']})")
        nd = dict(num=num, pcf_id=nid, name=b["name"], level=level, parent=parent, pdf_page=b["page"])
        if definition: nd["definition"] = definition
        if notes: nd["industry_notes"] = notes
        if num in typo_flag: fl.append(typo_flag[num])
        if num in stream_nums: fl.append("layout: page text layer damaged; definition rebuilt from content-stream order; industry notes not separated")
        if fl: nd["flags"] = fl
        nodes.append(nd)
    seen, uniq = set(), []
    for n in nodes:
        if n["num"] in seen:
            problems.append(f"duplicate number {n['num']} ({n['name'][:40]}) skipped"); continue
        seen.add(n["num"]); uniq.append(n)
    nodes = sorted(uniq, key=lambda n: tuple(int(x) for x in n["num"].split(".")) if not n["num"].endswith(".0") else (int(n["num"].split(".")[0]),))
    nums = {n["num"] for n in nodes}
    orphans = [n["num"] for n in nodes if n["parent"] and n["parent"] not in nums]
    # reconcile IDs against the raw text
    raw = collections.Counter()
    for pn in range(a.first_page, a.last_page + 1):
        t = pdf.pages[pn - 1].extract_text() or ""
        for m in re.finditer(r"\((\d{5,6})\)", t):
            raw[m.group(1)[:5]] += 1
    mine = collections.Counter(n["pcf_id"] for n in nodes if n["pcf_id"])
    missing = {k: (raw[k], mine.get(k, 0)) for k in raw if raw[k] != mine.get(k, 0)}
    counts = dict(sorted(collections.Counter(n["level"] for n in nodes).items()))
    withdef = sum(1 for n in nodes if n.get("definition")); withnotes = sum(1 for n in nodes if n.get("industry_notes"))
    print(f"{len(nodes)} nodes {counts}; {withdef} with definition, {withnotes} with industry notes, {sum(1 for n in nodes if not n['pcf_id'] and n['level']>1)} without ID; categories with KPIs: {sum(1 for c in cats.values() if c['kpis'])}")
    for p in problems[:10]: print("  note:", p)
    if orphans: print("  ERROR orphans:", orphans[:10])
    if missing: print("  ERROR ID mismatch (raw, parsed):", dict(list(missing.items())[:10]))
    if (orphans or missing) and not a.force:
        sys.exit("Integrity errors: nothing written (use --force after reading the report).")
    front = "\n".join((pdf.pages[i].extract_text() or "") for i in range(0, 4))
    base = a.base_version or (re.search(r"Cross Industry PCF version\s+(\d+\.\d+\.\d+)", front).group(1) if re.search(r"Cross Industry PCF version\s+(\d+\.\d+\.\d+)", front) else None)
    lic = re.search(r"(COPYRIGHT AND ATTRIBUTION.*?)(?:ABOUT APQC|ABOUT NACE|$)", "\n".join((pdf.pages[i].extract_text() or "") for i in range(0, 6)), re.S)
    meta = dict(framework_id=a.id, name=a.name or a.id, kind="industry", industry=a.industry, version=a.version, published=a.published, publisher="APQC",
                source_document=Path(a.pdf).name, source_sha256=hashlib.sha256(Path(a.pdf).read_bytes()).hexdigest(), source_pages=len(pdf.pages),
                source_supplied_by="user upload", extracted=datetime.date.today().isoformat(), definitions=True,
                content="names + 5-digit IDs + hierarchy + element definitions (first indent level) + industry-specific notes (further-indented paragraphs) + category KPIs and process insights",
                levels=LEVELS, counts={str(k): v for k, v in counts.items()}, total=len(nodes), categories=sum(1 for n in nodes if n["level"] == 1),
                operating_categories=a.operating, base_cross_industry_version=base, category_info=cats, origin="apqc-published",
                licence_text=re.sub(r"\s+", " ", lic.group(1)).strip()[:1200] if lic else None,
                attribution=("APQC Process Classification Framework (PCF) is an open standard developed by APQC, a nonprofit that promotes benchmarking and best practices worldwide. "
                             "The PCF is intended to facilitate organizational improvement through process management and benchmarking, regardless of industry, size, or geography. "
                             "To download the full PCF or industry-specific versions of the PCF, as well as associated measures and benchmarking, please visit www.apqc.org/pcf."))
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    stem = f"pcf_{a.id.replace('apqc-pcf-', '').replace('-', '_')}_v{a.version}"
    (out / f"{stem}.json").write_text(json.dumps(dict(meta=meta, nodes=nodes), indent=0, ensure_ascii=False))
    print(f"wrote {out / (stem + '.json')}")
    if a.register:
        rp = out / "frameworks.json"
        reg = json.loads(rp.read_text()) if rp.exists() else []
        reg = [e for e in reg if not (e["id"] == a.id and e["version"] == a.version)]
        reg.append(dict(id=a.id, version=a.version, file=f"{stem}.json", kind="industry", industry=a.industry, status="loaded", published=a.published, definitions=True))
        rp.write_text(json.dumps(reg, indent=1)); print("registered in frameworks.json")


if __name__ == "__main__":
    main()
