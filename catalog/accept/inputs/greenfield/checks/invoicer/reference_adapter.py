# Reference CLI adapter for invoicer, written by hand against the PLANNED test surface in ideas/invoicer.md (no real
# build exists yet in the green-field fork). A worked example for the check_adapter LLM; every command is the plan's.
# Adapter format: gf/checks/adapter.py (BUILD, smoke, act_<name>, UNSUPPORTED; ctx is supplied by gf/checks/harness.py).
#
# Planned CLI: invoicer issue FILE [--date DD.MM.YYYY] | list --year Y | pdf NO | xml NO | storno NO | correct NO FILE |
#   final FILE | take-over PATH | timelog FILES | draft PROJECT --from --to [--issue] | payments FILES | review --list |
#   review confirm|reject NO | review (interactive) | open-items --as-of D | remind NO --on D | statement PROJECT |
#   budget | hours-report YYYY-MM | quarter YYYY-Qn | zm YYYY-Qn | export datev YYYY-Qn | vat-return YYYY-MM |
#   yearclose YYYY | find --client --min --max --text | import-history DIR | eingang DIR | hours add ... | check FILE
#   global: --data DIR (the data store), --office DIR
# GUESSES (marked): every subcommand spelling after s1; where the PDF/XML of a number is written (out/NO.pdf).
import os

BUILD = "dotnet build -c Release --disable-build-servers -p:UseSharedCompilation=false"
BIN = ["dotnet", "Invoicer/bin/Release/net8.0/Invoicer.dll"]   # GUESS: solution layout Invoicer/ + Invoicer.Core/ + Invoicer.Tests/


def smoke(ctx):
    return ctx.run(BIN + ["--help"])


def _inv(ctx, office, *args, stdin=None):
    data = os.path.join(ctx.out, "data")
    return ctx.run(BIN + ["--office", office, "--data", data] + [str(a) for a in args], stdin=stdin)


def _doc(ctx, office, number, ext):
    if number == "last":
        r = _inv(ctx, office, "list", "--last")                         # GUESS: prints the last number
        number = r["out"].strip().split()[-1] if r["out"].strip() else "last"
    out = os.path.join(ctx.out, f"{number}.{ext}")
    _inv(ctx, office, "pdf" if ext == "pdf" else "xml", number, "-o", out)
    return out


def act_replay_office(ctx, office, steps, show):
    msgs = []
    for st in steps or []:
        if "issue" in st:
            r = _inv(ctx, office, "issue", st["issue"], "--date", st["date"])
        elif "take_over" in st:
            r = _inv(ctx, office, "take-over", st["take_over"])
        elif "storno" in st:
            r = _inv(ctx, office, "storno", st["storno"], "--date", st["date"])
        elif "correct" in st:
            r = _inv(ctx, office, "correct", st["correct"], st["request"], "--date", st["date"])
        elif "final" in st:
            r = _inv(ctx, office, "final", st["final"], "--date", st["date"])
        elif "timelogs" in st:
            r = _inv(ctx, office, "timelog", *st["timelogs"])
        elif "draft_hours" in st:
            r = _inv(ctx, office, "draft", st["draft_hours"], "--from", st["from"], "--to", st["to"],
                     *(["--issue", "--date", st.get("date", "")] if st.get("issue") else []))
        elif "payments" in st:
            r = _inv(ctx, office, "payments", *st["payments"])
        elif "decide" in st:
            r = _inv(ctx, office, "review", "confirm" if st.get("accept") else "reject", st["decide"])
        elif "review_interactive" in st:
            r = _inv(ctx, office, "review", stdin=st["review_interactive"])
        elif "add_clients" in st:
            r = _inv(ctx, office, "clients", "add", st["add_clients"])
        elif "rates" in st:
            r = _inv(ctx, office, "rates", st["rates"])
        elif "import_history" in st:
            r = _inv(ctx, office, "import-history", st["import_history"])
        elif "incoming" in st:
            r = _inv(ctx, office, "eingang", st["incoming"])
        elif "hours_add" in st:
            h = st["hours_add"]
            r = _inv(ctx, office, "hours", "add", "--person", h["person"], "--project", h["project"], "--phase",
                     h["phase"], "--date", h["date"], "--duration", h["duration"])
        else:
            continue
        if r["rc"] != 0:
            msgs.append(r["out"] + r["err"])
    kind, _, arg = str(show).partition(":")
    if kind in ("pdf_text", "pdf_info", "pdf_fonts", "pdf_meta", "pdf_attachments", "pdf_check"):
        pdf = _doc(ctx, office, arg, "pdf")
        tool = {"pdf_text": ["pdftotext", "-layout", pdf, "-"], "pdf_info": ["pdfinfo", pdf],
                "pdf_fonts": ["pdffonts", pdf], "pdf_meta": ["pdfinfo", "-meta", pdf],
                "pdf_attachments": ["pdfdetach", "-list", pdf], "pdf_check": ["qpdf", "--check", pdf]}[kind]
        r = ctx.run(tool)
    elif kind == "xml":
        x = _doc(ctx, office, arg, "xml")
        r = ctx.run(["cat", x])
    elif kind == "check":
        x = _doc(ctx, office, arg, "xml")
        r = _inv(ctx, office, "check", x)
    elif kind == "totals":
        r = _inv(ctx, office, "list", "--last", "--csv")                # GUESS
    elif kind == "reminder":
        no, _, day = arg.partition(":")
        out = os.path.join(ctx.out, "mahnung.pdf")
        _inv(ctx, office, "remind", no, "--on", day, "-o", out)
        r = ctx.run(["pdftotext", "-layout", out, "-"])
    elif kind == "find":
        r = _inv(ctx, office, "find", arg)                              # GUESS: the mapping is passed as text
    else:
        cmd = {"list": ["list", "--year", arg], "statement": ["statement", arg], "hours_report": ["hours-report", arg],
               "budget": ["budget"], "review": ["review", "--list"], "open_items": ["open-items", "--as-of", arg],
               "quarter": ["quarter", arg], "zm": ["zm", arg], "datev": ["export", "datev", arg],
               "vat_return": ["vat-return", arg], "gapcheck": ["yearclose", arg], "payables": ["payables"],
               "quotes": ["quote", "list"]}[kind]
        r = _inv(ctx, office, *cmd)
    if msgs:
        r["result"] = "\n".join(msgs) + "\n" + (r.get("out") or "")
    return r


def act_check_einvoice(ctx, file):
    return ctx.run(BIN + ["check", file])


def act_run_tests(ctx):
    return ctx.run(["dotnet", "test", "--disable-build-servers"])


UNSUPPORTED = {}
