# Reference CLI adapter for restricta (ranked-grant-restriction-cost-planner), hand-written 2026-12-11 against the idea
# file's "Test surface". No build exists yet: a worked example for the check_adapter LLM; flags are GUESSES.
# Planned CLI (every command takes --data DIR --awards DIR --gl FILE.. --opening FILE): restricta balances [--csv OUT]
#   | awards | gl | import-excel FILE | allocate --award A --line L --gl J | split --gl J --to A:L:P ..
#   | period-check | audit | allocate --plan CSV | approve --file CSV | drafts | whatif --award A --exclude-category C
#   | correct --credit J --against J | proposal FILE --receipts CSV | report --award A --template T --from D --to D --out X
#   | export --out CSV
import glob
import os

EXE = ["dotnet", "src/Restricta.Cli/bin/Release/net8.0/restricta.dll"]
ENV = {"DOTNET_CLI_TELEMETRY_OPTOUT": "1", "DOTNET_NOLOGO": "1", "NUGET_PACKAGES": "packages"}
MAL = "KF-MAL-2025-014"


def smoke(ctx):
    return ctx.run(EXE + ["--help"], env=ENV)


def _t(r):
    return (r.get("out") or "") + (r.get("err") or "")


def act_ledger(ctx, awards, gl, opening, csvpick, steps, excel=None, plan=None, approvals=None, credit=None, proposals=None,
               receipts=None, template=None, xlsxcells=None, pick=None, report="all"):
    data = os.path.join(ctx.out, "data")
    gls = sorted(glob.glob(os.path.join(gl, "*.csv")))
    q3 = [g for g in gls if "credit" not in os.path.basename(g)]
    common = ["--data", data, "--awards", awards, "--opening", opening] + sum((["--gl", g] for g in q3), [])
    errs, outs = [], []

    def run(*a, timeout=None):
        r = ctx.run(EXE + [a[0]] + common + list(a[1:]), env=ENV, timeout=timeout)
        errs.append(r.get("err") or "")
        return r

    for k, step in enumerate(steps, 1):
        w = step.split()
        v = w[0]
        extra = ""
        if v in ("balances", "awards", "gl", "period-check", "audit", "drafts"):
            r = run(v)
        elif v == "import-excel":
            r = run("import-excel", excel)
        elif v == "allocate":
            r = run("allocate", "--award", w[1], "--line", w[2], "--gl", w[3])
        elif v == "split":
            r = run("split", "--gl", w[1], *sum((["--to", x] for x in w[2:]), []))
        elif v == "plan":
            r = run("allocate", "--plan", plan, timeout=300)
        elif v == "approve":
            r = run("approve", "--file", approvals)
        elif v == "whatif":
            r = run("whatif", "--award", w[1], "--exclude-category", w[2])
        elif v == "credit":
            r = run("correct", "--credit-file", credit, "--credit", w[1], "--against", w[2])
        elif v == "proposal":
            r = run("proposal", os.path.join(proposals, w[1] + ".yaml"), "--receipts", receipts)
        elif v == "report":
            x = os.path.join(ctx.out, "kestrel_report.xlsx")
            r = run("report", "--award", MAL, "--template", template, "--from", "2026-07-01", "--to", "2026-09-30", "--out", x)
            cells = ["B4"] + ["D%d" % n for n in range(10, 18)] + ["B18", "F18"]
            extra = _t(ctx.run(["python3", "-I", xlsxcells, x] + cells))
        elif v == "export":
            x = os.path.join(ctx.out, "audit_export.csv")
            r = run("export", "--out", x)
            extra = _t(ctx.run(["python3", "-I", "-c",
                                "import csv,sys,decimal\n"
                                "rows=list(csv.DictReader(open(sys.argv[1],newline='',encoding='utf-8-sig')))\n"
                                "col=next((c for c in (rows[0].keys() if rows else []) if c and c.strip().lower() in ('direct','direct_usd','amount','direct_amount')),None)\n"
                                "print('rows',len(rows))\n"
                                "print('direct_sum',sum(decimal.Decimal(r[col].replace(',','')) for r in rows) if col else 'no column')\n"
                                "print(open(sys.argv[1],encoding='utf-8-sig').read())", x]))
        elif v == "readme":
            readmes = sorted(glob.glob("README*"))
            outs.append("== step %d: readme ==\n== README ==\n%s" % (k, ctx.read(readmes[0]) if readmes else ""))
            continue
        else:
            raise ValueError("unknown step " + step)
        outs.append("== step %d: %s ==\n%s%s\nexit %s" % (k, v, _t(r), ("\n" + extra) if extra else "", r.get("rc")))
    if pick:
        a, l, col = pick.split(",")
        csv_path = os.path.join(ctx.out, "balances.csv")
        run("balances", "--csv", csv_path)
        cell = ctx.run(["python3", "-I", csvpick, csv_path, col, "award=" + a, "line=" + l])
        return {"rc": 0, "out": "", "err": "\n".join(e for e in errs if e), "result": (cell.get("out") or "").strip()}
    res = outs[-1].split("\n", 1)[1] if report == "last" else "\n".join(outs)
    return {"rc": 0, "out": "", "err": "\n".join(e for e in errs if e), "result": res}


def act_run_tests(ctx):
    return ctx.run(["dotnet", "test", "--nologo"], env=ENV, timeout=1200)
