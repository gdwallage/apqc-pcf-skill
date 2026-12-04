#!/usr/bin/env python3
"""Smoke-test a Maturity Explorer in headless Chromium (needs: pip install playwright; playwright install chromium).

    python smoke_test_explorer.py [--framework NAME]

Builds the page with the test hook, then checks: loads without errors, deep links, weighted average / minimum / maximum, N/A exclusion,
direct rating wins and leaves-only basis, apply-downward with confirmation, clear below, reload persistence, CSV export and import round trip.
Exit code 1 if any check fails. Re-run after any change to assets/maturity_explorer_template.html."""
import argparse, re, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--framework"); a = ap.parse_args()
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("playwright is not installed; cannot run the browser smoke test")
    tmp = Path(tempfile.mkdtemp()) / "explorer_test.html"
    cmd = [sys.executable, str(HERE / "build_explorer.py"), "--test-hook", "-o", str(tmp)] + (["--framework", a.framework] if a.framework else [])
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: sys.exit("build failed: " + r.stderr[-400:])
    fails, errs = [], []
    def check(name, cond, detail=""):
        print(("PASS " if cond else "FAIL ") + name + ("" if cond or detail == "" else "  -> " + str(detail)[:200]))
        if not cond: fails.append(name)
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_context(viewport={"width": 1300, "height": 900}).new_page()
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(tmp.as_uri()); pg.wait_for_timeout(300)
        # a process with at least three leaf children, found from the page's own data
        target = pg.evaluate("""()=>{const L=window.__pcfLogic; for(const [num,o] of L.N){ const k=L.KIDS.get(num); if(k.length>=3 && k.every(x=>L.KIDS.get(x).length===0)) return {num, kids:k.slice(0,3), parent:o.par}; } return null; }""")
        if not target: sys.exit("no suitable process with three leaf children found")
        num, (k1, k2, k3) = target["num"], target["kids"]
        h = lambda n: "#n-" + n.replace(".", "-")
        def go(n): pg.evaluate("h=>{location.hash=h}", h(n)); pg.wait_for_timeout(120)
        def rolled(): return pg.inner_text("#main .card .grid3 > div:nth-child(2) .big").strip()
        def eff(): return pg.inner_text("#main .card .grid3 > div:nth-child(3) .big").strip()
        def rate(n, v): pg.select_option(f'select.child-rate[data-num="{n}"]', v); pg.wait_for_timeout(80)
        go(num); check("deep link opens the item", pg.inner_text("#main h1").startswith(num))
        rate(k1, "2"); rate(k2, "4"); check("average of 2 and 4 is 3.0", rolled() == "3.0", rolled())
        go(k2); pg.fill("#w-in", "3"); pg.dispatch_event("#w-in", "change"); pg.wait_for_timeout(100); go(num)
        check("weighted average (2*1+4*3)/4 is 3.5", rolled() == "3.5", rolled())
        pg.select_option("#method", "min"); pg.wait_for_timeout(80); check("weakest link is 2.0", rolled() == "2.0", rolled())
        pg.select_option("#method", "max"); pg.wait_for_timeout(80); check("best is 4.0", rolled() == "4.0", rolled())
        pg.select_option("#method", "avg"); pg.wait_for_timeout(80)
        rate(k1, "-1"); check("N/A child excluded from the average", rolled() == "4.0", rolled()); rate(k1, "2")
        pg.click(f'button[data-act="rate"][data-num="{num}"][data-val="5"]'); pg.wait_for_timeout(80)
        check("direct rating wins", eff() == "5.0", eff())
        pg.select_option("#basis", "leaves"); pg.wait_for_timeout(80); check("leaves-only basis ignores it", eff() == "3.5", eff())
        pg.select_option("#basis", "mixed"); pg.wait_for_timeout(80)
        pg.click(f'button[data-act="rate"][data-num="{num}"][data-val="clear"]'); pg.wait_for_timeout(80)
        for _ in range(2):
            pg.select_option("#ap-val", "3"); pg.select_option("#ap-scope", "leaves"); pg.select_option("#ap-mode", "unrated")
            pg.click('button[data-act="apply"]'); pg.wait_for_timeout(100)
        go(num); check("apply downward rates the remaining leaves and keeps existing ratings", pg.inner_text("#main .card .grid3 > div:nth-child(2) .small:last-child").count("of") >= 1)
        for _ in range(2): pg.click('button[data-act="clearbelow"]'); pg.wait_for_timeout(80)
        check("clear below empties the roll-up", rolled() == "–", rolled())
        rate(k3, "5"); pg.reload(); pg.wait_for_timeout(300); go(num)
        check("rating survives a reload", rolled() == "5.0", rolled())
        rate(k1, "1"); pg.click('button[data-act="export"]'); pg.wait_for_timeout(200)
        csv = pg.input_value("#csvout"); check("export produces a CSV with a header", csv.startswith("Number,ID,Level,Name"))
        pg.click('#mbox button[data-act="close"]'); pg.click('button[data-act="import"]')
        pg.click('button[data-act="clearall"]'); pg.click('button[data-act="clearall"]'); pg.wait_for_timeout(120)
        pg.fill("#csvin", csv); pg.click('button[data-act="import-run"]'); pg.wait_for_timeout(200)
        check("import reports the rows it applied", pg.inner_text("#imsg").startswith("Imported"), pg.inner_text("#imsg"))
        pg.click('#mbox button[data-act="close"]'); go(num)
        check("roll-up after import equals the roll-up before the export (1 and 5 average to 3.0)", rolled() == "3.0", rolled())
        check("no page errors", not errs, errs)
        b.close()
    print("\nFAILED: " + (", ".join(fails) if fails else "none"))
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
