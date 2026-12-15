# Reference CLI adapter for traverse, written by hand against the PLANNED test surface in ideas/traverse.md (no build
# exists in the green-field fork). A worked example for the check_adapter LLM; every command is the plan's.
# Adapter format: gf/checks/adapter.py (BUILD, smoke, act_<name>, UNSUPPORTED; ctx from gf/checks/harness.py).
#
# Planned CLI (click): traverse reduce FILE | coords FILE --station ... | inverse --from E N --to E N | facecheck FILE |
#   summary DIR | adjust JOB --control FILE [--method bowditch|transit|lsa] [--frame itm] | adjust-batch DIR |
#   level BOOK --benchmarks FILE [--cr --sights FILE] | twopeg FILE | area POINTS | split PARCEL --area A
#   [--parallel-to-road|--through P] [--remainder-parts N] | schedule POINTS | grid --to itm FILE | ground-to-grid |
#   db upgrade|import|points|near|history|rerun | check DIR [--strict] | volume SURFACE --design FILE |
#   spot SURFACE E N | stakeout --design FILE --station FILE [--pdf OUT] | checkshots FILE | offsets | freestation FILE
# GUESSES (marked): every flag spelling after s1; option names map 1:1 to --kebab-case flags.
import os

BUILD = ("python3 -m venv .venv && .venv/bin/pip install --no-index --find-links vendor/wheels -r requirements.txt "
         "&& .venv/bin/pip install --no-index --no-deps -e .")
BIN = [".venv/bin/traverse"]
CMD = {"reduce": ["reduce"], "coordinates": ["coords"], "inverse": ["inverse"], "face_check": ["facecheck"],
       "summary": ["summary"], "adjust": ["adjust"], "adjust_batch": ["adjust-batch"], "level": ["level"],
       "two_peg": ["twopeg"], "area": ["area"], "split": ["split"], "schedule": ["schedule"],
       "itm_forward": ["grid", "--to", "itm"], "ground_to_grid": ["ground-to-grid"], "register_list": ["db", "points"],
       "register_near": ["db", "near"], "register_history": ["db", "history"], "register_job_rerun": ["db", "rerun"],
       "lsa": ["adjust", "--method", "lsa"], "check_folder": ["check"], "volume": ["volume"], "spot_height": ["spot"],
       "stakeout": ["stakeout"], "check_shots": ["checkshots"], "offset_pegs": ["offsets"],
       "free_station": ["freestation"]}


def smoke(ctx):
    return ctx.run(BIN + ["--help"])


def _flags(options):
    out = []
    for k, v in (options or {}).items():
        flag = "--" + k.replace("_", "-")
        if v is True:
            out.append(flag)
        elif isinstance(v, list):
            for x in v:
                out += [flag, str(x)]
        elif v is not False and v is not None:
            out += [flag, str(v)]
    return out


def act_survey_task(ctx, task, files, options, register_steps=None):
    db = os.path.join(ctx.out, "points.db")
    env_db = ["--db", db]                                                       # GUESS
    for st in register_steps or []:
        if "import_job" in st:
            ctx.run(BIN + env_db + ["db", "import", st["import_job"], "--control", st["control"]])
        elif "import_control" in st:
            ctx.run(BIN + env_db + ["db", "import", st["import_control"]]
                    + (["--revision"] if st.get("as_revision") else []))
    if task == "run_tests":
        return ctx.run([".venv/bin/python", "-m", "pytest", "-p", "no:cacheprovider", "-q"])
    if task == "stakeout_pdf_text":
        pdf = os.path.join(ctx.out, "sheet.pdf")
        ctx.run(BIN + env_db + ["stakeout"] + _flags(options) + ["--pdf", pdf])
        return ctx.run(["pdftotext", "-layout", pdf, "-"])
    return ctx.run(BIN + env_db + CMD[task] + list(files or []) + _flags(options))


UNSUPPORTED = {}
