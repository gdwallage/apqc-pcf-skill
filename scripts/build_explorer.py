#!/usr/bin/env python3
"""Build a self-contained, hyperlinked Maturity Explorer page for ANY loaded framework (cross-industry, an industry edition,
or a framework you derived).  Every element becomes a deep-linkable item; each can be given a maturity rating, ratings roll up
the hierarchy (weighted average, weakest link or best) and can be pushed down from any level; CSV export and import.

    python build_explorer.py --framework banking --org "Acme Bank" -o acme_banking_explorer.html
    python build_explorer.py --framework retail --scale my_scale.json     # my_scale.json: [["Label","Description"], ...] (2 to 8 levels)

The result is one self-contained HTML file: open it in any browser (ratings kept on the device, CSV export/import).
On a platform that can host it with a shared database (for example Claude.ai artifacts with capabilities
{db: {}, user: {}, downloads: true}) ratings are shared live, falling back to the device when the store is unreachable.
See references/maturity-explorer.md.  --test-hook keeps a window.__pcfLogic object used only by smoke_test_explorer.py.
"""
import argparse, datetime, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pcf  # noqa: E402  (shared loader: framework names, derived frameworks in ./pcf_custom, config default)


def origin_code(n):
    o = n.get("origin")
    if o == "local": return "L"
    if o == "apqc-grafted": return "G"
    if any(str(f).startswith("local_rename") for f in n.get("flags", [])): return "R"
    return "A"


def evidence_code(n):
    t = n.get("tags", [])
    return "p" if "evidence:public" in t else "i" if "evidence:industry" in t else "v" if "validate:internal" in t else ""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--framework", help="framework name, id@version or path to a dataset .json (default: the configured default, else cross-industry)")
    ap.add_argument("--version"); ap.add_argument("--org", default="the organisation", help="organisation name used in labels, e.g. Acme Corp")
    ap.add_argument("--brand", help="header title, e.g. 'Banking PCF' (default from the framework)")
    ap.add_argument("--scale", help="JSON file with a list of [label, description] pairs, lowest level first (default: 0 to 5 staged scale)")
    ap.add_argument("-o", "--out"); ap.add_argument("--test-hook", action="store_true")
    a = ap.parse_args()
    fw = pcf.load(a.framework, a.version)
    m = fw.meta
    template = (HERE.parent / "assets" / "maturity_explorer_template.html").read_text(encoding="utf-8")
    nodes = []
    for n in fw.nodes:
        oc = origin_code(n)
        nodes.append([n["num"], n.get("pcf_id") or "", n["name"], n["level"], n.get("parent") or "", oc, evidence_code(n),
                      (n.get("definition") or "") if oc == "L" else "", n.get("source", "") if oc == "L" else "", n.get("base_name", "") if oc == "R" else ""])
    spec = m.get("spec") or {}
    urls = spec.get("source_urls") or {}
    src = {k: [v, urls.get(k, "")] for k, v in (spec.get("sources") or {}).items()}
    scale = None
    if a.scale:
        scale = json.loads(Path(a.scale).read_text(encoding="utf-8"))
        if not (isinstance(scale, list) and 2 <= len(scale) <= 8 and all(isinstance(x, list) and len(x) == 2 for x in scale)):
            sys.exit("--scale must be a list of 2 to 8 [label, description] pairs")
    brand = a.brand or ((m.get("industry") + " PCF") if m.get("industry") else "Cross-industry PCF")
    key = re.sub(r"[^a-z0-9]+", "-", f"{m['framework_id']}-{m['version']}".lower()).strip("-")
    payload = dict(nodes=nodes, src=src, title=m.get("name") or m["framework_id"], version=m["version"], attribution=m.get("attribution", ""),
                   notice=m.get("derivative_notice", ""), built=datetime.date.today().isoformat(), brand=brand, org=a.org, key=key)
    if scale: payload["scale"] = scale
    js = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    assert "/*__DATA__*/null" in template, "template placeholder missing"
    out = template.replace("/*__DATA__*/null", js)
    if not a.test_hook:
        out = re.sub(r"window\.__pcfLogic=\{[^\n]*\n", "", out)
    dest = Path(a.out or f"{m['framework_id'].replace('apqc-pcf-', '')}_maturity_explorer.html")
    dest.write_text(out, encoding="utf-8")
    print(f"wrote {dest}: {len(out.encode('utf-8')) // 1024} KB, {len(nodes):,} items, framework {m['framework_id']}@{m['version']}, organisation '{a.org}'")
    print("Open the file in a browser; ratings are kept on this device and exported as CSV. To share ratings live, host it on a platform that offers a shared store (see references/maturity-explorer.md).")


if __name__ == "__main__":
    main()
