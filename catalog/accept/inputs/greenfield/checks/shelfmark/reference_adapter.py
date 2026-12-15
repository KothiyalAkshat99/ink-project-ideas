# Reference CLI adapter for shelfmark, written by hand against the PLANNED test surface in ideas/shelfmark.md (no build
# exists in the green-field fork). A worked example for the check_adapter LLM; every command is the plan's.
# Adapter format: gf/checks/adapter.py (BUILD, smoke, act_<name>, UNSUPPORTED; ctx from gf/checks/harness.py).
#
# Planned CLI (cobra, French names): shelfmark --data DIR import FILE.mrc | search Q [--field F] | show ID | list
#   [--source S] | doublons | isbn-rapport | export --iso2709 ID | lecteurs import FILE | prets import FILE |
#   pret BARCODE CARTE DATE | retour BARCODE DATE | prolonger BARCODE DATE | reserver BARCODE CARTE DATE |
#   payer CARTE MONTANT DATE | amendes CARTE | appels DATE | retards DATE | lecteur CARTE | cherche-lecteur NOM |
#   guichet (desk mode, stdin) | rayon COTES | etiquettes FILE -o PDF --csv CSV | stickers FILE --csv CSV |
#   exemplaires FILE | calendrier FILE | ouvertures YYYY-MM | rappels DATE | inventaire DIR | backup FILE |
#   restore FILE | sante
# GUESSES (marked): every spelling after s1; the desk-mode key sequence (menu 1 = prêt, 2 = retour).
import os

ENV = {"GOFLAGS": "-mod=vendor", "GOPROXY": "off", "GOTOOLCHAIN": "local"}
BUILD = "go build -tags libsqlite3 -o shelfmark ."
BIN = ["./shelfmark"]


def smoke(ctx):
    return ctx.run(BIN + ["--help"])


def _s(ctx, *args, stdin=None, data=None):
    data = data or os.path.join(ctx.out, "data")
    return ctx.run(BIN + ["--data", data] + [str(a) for a in args], stdin=stdin)


def act_library_replay(ctx, setup, steps, show):
    st = {"data": os.path.join(ctx.out, "data")}
    msgs = []

    def run(*a, **k):
        r = _s(ctx, *a, data=st["data"], **k)
        if r["rc"] != 0:
            msgs.append(r["out"] + r["err"])
        return r

    su = setup or {}
    for f in su.get("catalogue", []):
        run("import", f)
    if su.get("lecteurs"):
        run("lecteurs", "import", su["lecteurs"])
    if su.get("loans"):
        run("prets", "import", su["loans"])
    if su.get("copies"):
        run("exemplaires", su["copies"])
    if su.get("calendar"):
        run("calendrier", su["calendar"])
    backup = os.path.join(ctx.out, "sauvegarde.db")
    for s in steps or []:
        if "pret" in s:
            run("pret", *s["pret"])
        elif "retour" in s:
            run("retour", *s["retour"])
        elif "prolonger" in s:
            run("prolonger", *s["prolonger"])
        elif "reserver" in s:
            run("reserver", *s["reserver"])
        elif "payer" in s:
            run("payer", *s["payer"])
        elif "desk" in s:
            lines = []
            for op in s["desk"]:                                            # GUESS: menu numbers
                if "pret" in op:
                    lines += ["1", op["pret"][0], op["pret"][1]]
                elif "retour" in op:
                    lines += ["2", op["retour"][0]]
            run("guichet", "--date", s["date"], stdin="\n".join(lines) + "\n")
        elif s.get("merge_first_sure_group"):
            run("doublons", "--fusionner", "1")
        elif s.get("undo_last_merge"):
            run("doublons", "--annuler")
        elif s.get("backup"):
            run("backup", backup)
        elif s.get("restore_into_fresh"):
            st["data"] = os.path.join(ctx.out, "data_restored")
            run("restore", backup)
        elif s.get("restore_damaged"):
            run("backup", backup)
            ctx.run(["truncate", "-s", "4096", backup])
            run("restore", backup)
        elif s.get("plant_orphan_loan"):
            ctx.run(["sqlite3", os.path.join(st["data"], "shelfmark.db"),        # GUESS: file and table names
                     "INSERT INTO loans(item_id, card, out_date, due_date) VALUES (999999, 'L0002', '2026-11-04', "
                     "'2026-11-25')"])
        elif s.get("desk_open_background"):
            pass                                                            # needs a background process: harness side
    kind, _, arg = str(show).partition(":")
    if kind == "search_field":
        f, _, q = arg.partition(":")
        r = _s(ctx, "search", "--field", f, q, data=st["data"])
    elif kind == "labels_pdf_text":
        pdf = os.path.join(ctx.out, "etiquettes.pdf")
        _s(ctx, "etiquettes", arg, "-o", pdf, data=st["data"])
        r = ctx.run(["pdftotext", "-layout", pdf, "-"])
    elif kind == "labels_csv":
        csvp = os.path.join(ctx.out, "etiquettes.csv")
        _s(ctx, "etiquettes", arg, "-o", os.path.join(ctx.out, "e.pdf"), "--csv", csvp, data=st["data"])
        r = ctx.run(["cat", csvp])
    elif kind == "stickers_csv":
        csvp = os.path.join(ctx.out, "codes.csv")
        _s(ctx, "stickers", arg, "--csv", csvp, data=st["data"])
        r = ctx.run(["cat", csvp])
    elif kind in ("export_iso2709_sha", "export_iso2709_cmp"):
        out = os.path.join(ctx.out, "rec.mrc")
        _s(ctx, "export", "--iso2709", arg, "-o", out, data=st["data"])
        r = ctx.run(["sha256sum", out]) if kind.endswith("sha") else ctx.run(
            ["sh", "-c", "python3 -c 'import sys;d=open(sys.argv[1],\"rb\").read().split(b\"\\x1d\");"
             "print([x for x in d if sys.argv[2].encode() in x][0]+b\"\\x1d\"==open(sys.argv[3],\"rb\").read() or "
             "sys.exit(1))' \"$1\" \"$2\" \"$3\"", "sh", "SOURCE_FILE", arg, out])      # GUESS: harness fills SOURCE
    elif kind == "import_timed":
        r = _s(ctx, "import", arg, data=st["data"])
    else:
        cmd = {"list": ["list"], "list_count": ["list", "--count"], "list_source": ["list", "--source", arg],
               "import_report": ["import", "--rapport"], "search": ["search", arg], "show": ["show", arg],
               "isbn_report": ["isbn-rapport"], "dupes": ["doublons"], "dupes_count": ["doublons", "--count"],
               "loans": ["prets"], "lecteur": ["lecteur", arg], "lecteur_search": ["cherche-lecteur", arg],
               "fines": ["amendes", arg], "phone_list": ["appels", arg], "retards": ["retards", arg],
               "availability": ["dispo", arg], "shelf": ["rayon", arg], "opening_days": ["ouvertures", arg],
               "closure_reminders": ["rappels", arg], "stocktake": ["inventaire", arg], "nouveautes": ["nouveautes"],
               "health": ["sante"]}[kind]
        r = _s(ctx, *cmd, data=st["data"])
    if msgs:
        r["result"] = "\n".join(msgs) + "\n" + (r.get("out") or "")
    return r


def act_read_project_file(ctx, name):
    return ctx.read(name)


UNSUPPORTED = {}
