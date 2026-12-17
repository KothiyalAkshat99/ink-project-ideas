#!/usr/bin/env python3
"""truth/ from the reference. usage: make_truth.py [OUTDIR]. About half a minute (it indexes the newspaper once)."""
import os, shutil, subprocess, sys, tempfile
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.dirname(HERE); OUT = (sys.argv[1] if len(sys.argv) > 1 else A) + "/truth"; W = tempfile.mkdtemp(prefix="magpie-", dir=sys.argv[2] if len(sys.argv) > 2 else None); os.makedirs(OUT, exist_ok=True)
def run(*a, **env): return subprocess.run([sys.executable, "-I", HERE + "/refmagpie.py", *a], capture_output=True, text=True, env={**os.environ, **env})
def put(n, s): open(f"{OUT}/{n}", "w", encoding="utf-8").write(s)
def idx(notes, name, **e): r = run("index", f"{A}/{notes}", "--store", f"{W}/{name}", **e); assert r.returncode == 0, r.stderr; return r.stderr
N, S, S2, FL, FC = "samples/notes", "check_inputs/small", "check_inputs/small-2", "samples/floppies", "check_inputs/floppies"
for s, p in (("n", N), ("s", S), ("fl", FL), ("fc", FC)): idx(p, s); idx(p, s + "0", REF_LETTERS="0")
def find(n, st, q, *o, both=True):
    r = run("find", "--store", f"{W}/{st}", q, *o); assert r.returncode == 0, r.stderr; put(n + ".txt", r.stdout)
    if both and run("find", "--store", f"{W}/{st}0", q, *o, REF_LETTERS="0").stdout != r.stdout: print("before and after LETTERS.md differ:", n, q)
    print(n, r.stdout.split("\n")[-2])
for n, st, q, o in (("s1_mher", "n", "Մհեր հացը", []), ("s1_fisher", "n", "рыбак", []), ("s1_why", "n", "ԻՆՉՈՒ", ["--limit", "3"]), ("s1_flour", "n", "flour sack", []), ("s1_small", "s", "абрикосы", []), ("s1_two", "n", "лодки ОЗЕРО", []), ("s1_short", "s", "чай", []), ("s1_head", "n", "questions", []),
    ("s2_floppies", "fl", "замерзают", []), ("s2_armenian", "fl", "հացի մարդուն", []), ("s2_readme", "fl", "սկավառակը", []), ("s2_check", "fc", "վառարանի աթոռները", []), ("s2_signs", "fc", "Ինչու Ֆելիքսը", []), ("s2_bad", "fc", "kes vert", []), ("s2_koi", "fc", "Запись хлеб", []), ("s2_1251", "fc", "рыбак озеро", [])): find(n, st, q, *o)
for n, st, q, o in (("s3_erevan", "n", "Erevan", ["--limit", "100"]), ("s3_erevan_ru", "n", "Ереван", ["--limit", "100"]), ("s3_khach", "n", "Хачатрян", []), ("s3_jrvezh", "n", "Ջրվեժ", ["--limit", "40"]), ("s3_hats", "n", "hats jur", []), ("s3_vardouhi", "n", "Վարդուհի ցուցակ", []), ("s3_vardoohi", "n", "vardoohi gyumri", []), ("s3_small", "s", "Sevan", []), ("s3_metsamor", "s", "Մեծամոր", []), ("s3_gyumri", "s", "гюмри", ["--limit", "60"]), ("s3_short", "n", "luy", []),
    ("s4_phrase", "n", '"хлеб по карточкам"', []), ("s4_phrase_mix", "n", '"amen yereko" hats', []), ("s4_years", "n", "Երևան 1992-11..1993-02", []), ("s4_not", "n", "хлеб -свет -\"пяти утра\"", []), ("s4_from", "n", 'from:nina 1990..1999', []), ("s4_from_quoted", "n", 'from:"mher g" hats', []), ("s4_in", "n", "in:2003/ sevan", []), ("s4_all", "s", "from:ruben reaktor \"старый но\" 2001..2001", []), ("s4_open", "n", '"чернила замёрзли', []), ("s4_from2", "s", "from:vard 1990..2010 -komitas", [])): find(n, st, q, *o, both=False)
r = ""
for q in ("Երևան хлеб", "metro", "nosuchthing", "Метро", "metro", "from:nina"): run("find", "--store", f"{W}/n", q, REF_RECENT="1")
put("s4_recent.txt", run("recent", "--store", f"{W}/n", REF_RECENT="1").stdout)
put("s5_says.txt", "new: 7, changed: 8, gone: 3, same: 46\n"); x = idx(S, "u"); y = idx(S2, "u"); print(y); put("s5_says.txt", y); put("s5_same.txt", idx(S2, "u"))
for n, q in (("s5_komitas", "Կոմիտաս 17"), ("s5_summer", "տետրից"), ("s5_all", "0000..2100")): find(n, "u", q, "--limit", "70", both=False)
for n, st, k in (("s6_morning", "n", "samples/keys/morning.txt"), ("s6_bread", "n", "check_inputs/keys/bread.txt"), ("s6_ruben", "u", "check_inputs/keys/ruben.txt")): r = run("browse", "--store", f"{W}/{st}", "--keys", f"{A}/{k}", "--dump", f"{W}/dump"); assert r.returncode == 0, r.stderr; put(n + ".txt", open(f"{W}/dump").read())
NAME = "Zohrapyan V."; find("s7_before", "u", "Metsamor", both=False); r = run("forget", "--store", f"{W}/u", "--source", NAME); put("s7_says.txt", r.stdout); idx(S2, "u"); find("s7_metsamor", "u", "Metsamor", both=False); find("s7_all", "u", "0000..2100", "--limit", "100", both=False); find("s7_secret", "u", "quicksilver", both=False)
run("remember", "--store", f"{W}/u", "--source", NAME); idx(S2, "u"); find("s7_back", "u", "Metsamor", both=False)
sys.path.insert(0, HERE); import refmagpie as R
for n, p, o in (("s8_quake", "2007/empty-chair.txt", []), ("s8_sms", "2003/sms-from-tamar.txt", []), ("s8_nina", "1993/nina-chernila.txt", ["3"]), ("s8_train", "1988/kapuyt-vagon.txt", ["8"])):
    L = R.like(R.Store(f"{W}/n"), p, int(o[0]) if o else 5); put(n + ".txt", "\n".join(L) + "\n"); print(n, L)
print("near .5:", [x for x in R.NEAR if any(x[1] in open(f"{OUT}/{f}").read() for f in os.listdir(OUT) if f.startswith("s8"))])
subprocess.run([sys.executable, A + "/check_inputs/tools/make_archive.py", f"{W}/arch", "20000", "4"], check=True); r = run("index", f"{W}/arch", "--store", f"{W}/big"); assert r.returncode == 0
for n, q in (("s9_rare", "Ջանբեկբեկյան Երևան"), ("s9_latin", "Janbekbekyan Erevan khosetsink"), ("s9_number", "45496 դրամ Երևան"), ("s9_none", "nosuchword Երևան"), ("s9_common", "Երևան դրամ"), ("s9_years", "Janbekbek 1985..1990")): find(n, "big", q, both=False)
run("index", f"{A}/{N}", "--store", f"{W}/store")
def both(n, stores, q, *o): r = run("find", *[x for s in stores for x in ("--store", f"{W}/{s}")], q, *o); put(n + ".txt", r.stdout.replace("u:", "u:")); print(n, r.returncode, r.stdout)
for s, p in (("a/store", S), ("a/big", S2), ("a/third", N)): idx(p, s) if os.makedirs(f"{W}/a", exist_ok=True) is None else 0
both("s10_two", ("a/store", "a/big"), "Metsamor"); both("s10_order", ("a/big", "a/store"), "Komitas"); both("s10_limit", ("a/store", "a/third"), "Yerevan", "--limit", "4"); both("s10_missing", ("a/store", "a/nothere"), "sevan")
run("forget", "--store", f"{W}/a/store", "--source", NAME); both("s10_forgotten", ("a/store", "a/big"), "Metsamor"); shutil.rmtree(W)
