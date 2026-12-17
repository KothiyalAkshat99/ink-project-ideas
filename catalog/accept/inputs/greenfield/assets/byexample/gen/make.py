#!/usr/bin/env python3
"""All files, seeded. Each file with examples has a rule Lucas has in mind (RULES below); check_inputs/want/ (files the tool compares) and truth/ are what check_inputs/tools/steps.py makes of it. usage: make.py [OUTDIR]"""
import csv, io, os, random, sys, unicodedata
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(A, "check_inputs/tools")); sys.dont_write_bytecode = True
from steps import Rule
OUT = sys.argv[1] if len(sys.argv) > 1 else A
def put(p, b):
    p = os.path.join(OUT, p); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "wb").write(b if isinstance(b, bytes) else b.encode("utf-8"))
def text(rows, sep=",", end="\n"):
    f = io.StringIO(); csv.writer(f, delimiter=sep, lineterminator=end).writerows(rows); return f.getvalue()
FIRST = "Ana Lucas João Maria José Francisca Antônio Severina Rafael Juliana Ivo Beatriz Caio Luzia Davi Thaís Ednaldo Rosângela Gil Cícera Wellington Iara Otávio Neide".split(); MID = "Clara Paulo Luiz Vitória Henrique Regina Célia Augusto".split(); LAST = "Silva Santos Pimentel Souza Lima Costa Oliveira Ferreira Albuquerque Barros Cavalcanti Nogueira Arruda Melo Lins Wanderley Queiroz Brito Teixeira Xavier".split()
STREET = ["Rua da Aurora", "Rua do Sol", "Av. Conselheiro Aguiar", "Rua da Hora", "Av. Boa Viagem", "Rua Padre Carapuceiro", "Estrada do Arraial", "Rua do Futuro", "Rua Real da Torre", "Av. Caxangá", "Rua da Moeda", "Travessa do Veras"]; HOOD = ["Boa Vista", "Boa Viagem", "Casa Forte", "Espinheiro", "Torre", "Graças", "Santo Amaro", "Pina", "Várzea", "Casa Amarela"]; TOWN = [("Recife", "PE"), ("Olinda", "PE"), ("Caruaru", "PE"), ("João Pessoa", "PB"), ("Campina Grande", "PB"), ("Maceió", "AL"), ("Natal", "RN"), ("Juazeiro do Norte", "CE"), ("Petrolina", "PE")]
R = {}   # name -> rule text
def rule(n, cols, into, *steps): R[n] = "".join(f"column: {c}\n" for c in cols.split("+")) + f"into: {into}\n" + "".join(f"{i} {s}\n" for i, s in enumerate(steps, 1)); return Rule(R[n])
def table(path, r, head, rows, ex, sep=",", end="\n", keep=False, enc="utf-8", pre=b"", tname=None):
    """rows without the target column; target is written as last column, filled only for the rows in ex (from 1); truth has all"""
    ci = [head.index(c) for c in r.cols]; H = head + [r.into]; full = [r.run([x[i] for i in ci]) for x in rows]
    for i in ex: assert full[i - 1], (path, i)
    put(path, pre + text([H] + [x + [full[i] if i + 1 in ex else ""] for i, x in enumerate(rows)], sep, end).encode(enc)); t = tname or os.path.basename(path).split(".")[0]
    put(f"check_inputs/want/{t}.csv", pre + text([H] + [x + [full[i] or ""] for i, x in enumerate(rows)], sep, end).encode(enc)); bad = [i + 1 for i, f in enumerate(full) if f is None]
    put(f"check_inputs/want/{t}.txt", f"cost {r.cost()}\nfilled {len(rows) - len(ex) - len(bad)}, not fitting {len(bad)}" + (": rows " + " ".join(map(str, bad)) if bad else "") + "\n"); return H, full
def person(q): a = q.choice(FIRST) + (" " + q.choice(MID) if q.random() < .35 else ""); b = " ".join(q.sample(LAST, 2 if q.random() < .4 else 1)); return a, b
# ---- s1
q = random.Random(81); C = [["%04d" % (3100 + 7 * i), "", q.choice(TOWN)[0]] for i in range(60)]
for i, c in enumerate(C): a, b = person(q); c[1] = f"{b}, {a}"
C[0][1] = "Pimentel, Lucas"; C[1][1] = "Souza Lima, Ana Clara"; C[2][1] = "Costa, Ivo"; C[13][1] = "Cavalcanti Iara"; C[41][1] = "Loja 14"
r = rule("customers", "raw", "clean", 'take piece 2 by ","', 'write " "', 'take piece 1 by ","'); table("samples/customers.csv", r, ["id", "raw", "city"], C, (1, 2))
def phone(q): d = q.choice(("81", "87", "83", "82", "11")); n = f"9{q.randint(6000, 9999)}" if q.random() < .7 else str(q.randint(2100, 3999)); m = "%04d" % q.randint(0, 9999); return q.choice(("({}) {}-{}", "{} {}-{}", "{}-{}-{}", "({}){} {}", "{}/{}.{}")).format(d, n, m)
P = [[a, phone(q)] for a, _ in (person(q) for _ in range(45))]; P[0][1] = "(81) 98812-4471"; P[1][1] = "81 3421-9090"; P[2][1] = "87/99614.0032"; P[7][1] = "ramal 214"; P[30][1] = "não tem"
r = rule("phones", "raw", "clean", 'write "+55 "', "take number 1", 'write " "', "take number 2", 'write " "', "take number 3"); table("samples/phones.csv", r, ["who", "raw"], P, (1, 2, 3))
X = [[f"{q.choice(('PE', 'PB', 'AL'))}-{q.randint(2021, 2025)}/{q.randint(1, 99999):05d} rev.{q.randint(1, 12)}"] for _ in range(50)]; X[0][0] = "PE-2024/00318 rev.2"; X[1][0] = "PB-2023/41207 rev.11"
r = rule("orders", "raw", "short", "take number 2", 'write "-"', 'take number 3', 'write " ("', 'take all, first 2, small', 'write ")"'); table("check_inputs/orders.csv", r, ["raw"], X, (1, 2))
X = [[f"{q.randint(1, 28):02d}/{q.randint(1, 12):02d}/{q.randint(2019, 2025)} {q.randint(0, 23):02d}:{q.randint(0, 59):02d}", "ok"] for _ in range(50)]; X[0][0] = "14/03/2025 08:22"; X[1][0] = "02/11/2023 17:05"
r = rule("dates", "when", "iso", "take number 3", 'write "-"', "take number 2", 'write "-"', "take number 1"); table("check_inputs/dates.csv", r, ["when", "state"], X, (1, 2))
X = [[f"{plain}.{l2}@{q.choice(('sertao-agua', 'mangue', 'frevo-tec'))}.example"] for plain, l2 in ((unicodedata.normalize("NFD", q.choice(FIRST)).encode("ascii", "ignore").decode().lower(), q.choice(LAST).lower()) for _ in range(40))]; X[0][0] = "rafael.barros@mangue.example"; X[1][0] = "ivo.nogueira@frevo-tec.example"
r = rule("users", "mail", "shown", 'take piece 1 by ".", Capital', 'write " "', 'take piece 2 by ".", first 1, BIG', 'write "."'); table("check_inputs/users.csv", r, ["mail"], X, (1, 2))
put("check_inputs/never.csv", "raw,clean\nCosta,Lima\nBarros,Lima\nMelo,Ana\nBrito,\n")
# ---- s2
def again(path, r, head, rows, tname, into_at=None, sep=",", end="\n", enc="utf-8", pre=b"", tail=True):
    full = [r.run([x[head.index(c)] for c in r.cols]) for x in rows]; H = list(head); T = [list(x) for x in rows]
    if r.into in H: [x.__setitem__(H.index(r.into), f or "") for x, f in zip(T, full)]
    else: H.append(r.into); [x.append(f or "") for x, f in zip(T, full)]
    a, b = text([head] + rows, sep, end), text([H] + T, sep, end); put(path, pre + (a if tail else a[:-len(end)]).encode(enc)); put(f"check_inputs/want/{tname}.csv", pre + (b if tail else b[:-len(end)]).encode(enc, "replace")); bad = [i + 1 for i, f in enumerate(full) if f is None]
    put(f"check_inputs/want/{tname}.txt", f"filled {len(rows) - len(bad)}, not fitting {len(bad)}" + (": rows " + " ".join(map(str, bad)) if bad else "") + "\n")
T2 = [[f"{b}, {a}", q.choice(TOWN)[0], ""] for a, b in (person(q) for _ in range(35))]; T2[4][2] = "??"; T2[9][0] = "Ednaldo"
again("samples/tomorrow.csv", Rule(R["customers"]), ["raw", "city", "clean"], T2, "tomorrow"); put("check_inputs/rules/customers.rule", R["customers"])
hand = rule("hand", "nota", "etiqueta", "take word 1, first 3, BIG", 'write " \\"nº "', "take number 1 from the end", 'write "\\" \\\\ "', 'take piece 1 by "/" from the end, Capital'); put("check_inputs/rules/hand.rule", "# by hand, Lucas\ncolumn: nota\ninto: etiqueta\n\n7 take word 1, first 3, BIG\n7 write \" \\\"nº \"\n1 take number 1 from the end\nwrite \"\\\" \\\\ \"\n2 take piece 1 by \"/\" from the end, Capital\n")
N = [[str(i), f"{q.choice(('entrega', 'troca', 'devolução', 'visita', 'ok'))} {q.randint(10, 99)} pedido {q.randint(1000, 9999)} / {q.choice(HOOD).upper()}"] for i in range(40)]; N[6][1] = "visita sem pedido"; again("check_inputs/notes.csv", hand, ["n", "nota"], N, "notes")
put("check_inputs/rules/broken.rule", "column: raw\ninto: clean\n1 take word 2\n2 write \" \"\n3 take wrod 1\n")
# ---- s3
q = random.Random(82); L = [["Protocolo", "Cliente", "Assunto", "Fone"]]
for i in range(40): a, b = person(q); L.append([str(700200 + i), f"{b}, {a}", q.choice(("sem sinal", "conta errada", "quer mudar de plano", "ligação cai", "pediu retorno; tarde", 'disse "nunca mais"', "não ouve;\r\nretornar segunda")), phone(q)])
L[1][3] = "(81) 98812-4471"; L[2][3] = "81 3421-9090"; L[3][3] = "87/99614.0032"; L[12][3] = "não informou"; ph = Rule(R["phones"].replace("raw", "Fone").replace("clean", "Novo")); R["fone"] = R["phones"].replace("raw", "Fone").replace("clean", "Novo")
table("samples/exports/phone-system.csv", ph, L[0], L[1:], (1, 2, 3), ";", "\r\n", enc="cp1252", tname="phone-system"); put("check_inputs/rules/fone.rule", R["fone"])
price = rule("price", "Valor", "Euro", 'write "€ "', "take number 1", 'write "." ', "take number 2"); Y = [[q.choice(("Ração", "Coleira", "Areia; 4 kg", 'Escova "macia"')), f"R$ {q.randint(3, 400)},{q.randint(0, 99):02d}"] for _ in range(30)]; put("check_inputs/rules/price.rule", R["price"]); again("check_inputs/price.csv", price, ["Produto", "Valor"], Y, "price", sep=";", end="\r\n", enc="cp1252", tail=False)
bom = rule("bom", "raw", "clean", 'take piece 2 by ","', 'write "; "', 'take piece 1 by ","'); put("check_inputs/rules/bom.rule", R["bom"]); again("check_inputs/bom.csv", bom, ["raw", "x"], [[f"{b}, {a}", q.choice(("1;2", "", "a"))] for a, b in (person(q) for _ in range(20))], "bom", pre=b"\xef\xbb\xbf")
arrow = rule("arrow", "raw", "clean", "take number 1", 'write " → "', "take number 2"); put("check_inputs/rules/arrow.rule", R["arrow"]); again("check_inputs/arrow.csv", arrow, ["raw", "n"], [["Ação 12 / 14", "1"], ["Opção 3 / 9", "2"], ["nada", ""]], "arrow", sep=";", end="\r\n", enc="cp1252")
# forgive
F = [[f"{b}, {a}"] for a, b in (person(q) for _ in range(30))]; F[0][0] = "Pimentel, Lucas"; F[1][0] = "Souza Lima, Ana Clara"; F[2][0] = "Barros, Iara"; F[3][0] = "Melo Brito, Caio"; cu = Rule(R["customers"])
def typo(path, wrong, tname, ex):
    H, full = ["raw", "clean"], [cu.run(x) for x in F]; put(path, text([H] + [x + [wrong.get(i + 1, full[i]) if i + 1 in ex else ""] for i, x in enumerate(F)])); put(f"check_inputs/want/{tname}.csv", text([H] + [x + [f] for x, f in zip(F, full)]))
typo("check_inputs/typo.csv", {3: "Iara Baros"}, "typo", (1, 2, 3, 4)); typo("check_inputs/typo2.csv", {1: "Lucsa Pimentel", 4: "Caio Melo Birto"}, "typo2", (1, 2, 3, 4)); put("check_inputs/rules/forgiven.rule", R["customers"].replace("into: clean\n", "into: clean\nforgave: 3\n"))
# ---- s4
q = random.Random(83); D = []
for i in range(50): t, u = q.choice(TOWN); D.append([f"{q.choice(STREET)}, {q.randint(1, 3000)} - {q.choice(HOOD)}, {t} - {u}, {q.randint(50, 58)}{q.randint(0, 999):03d}-{q.randint(0, 999):03d}"])
D[0][0] = "Rua da Aurora, 325 - Boa Vista, Recife - PE, 50050-000"; D[1][0] = "Av. Caxangá, 1472 - Pina, João Pessoa - PB, 58021-030"; D[2][0] = "Rua do Sol, 20 - Santo Amaro, Juazeiro do Norte - CE, 63020-010"
r = rule("addresses", "raw", "label", "take number 2", "take number 3", 'write " | "', 'take piece 3 by "," > piece 1 by "-"', 'write "/"', 'take word 2 from the end, first 2', 'write " | "', 'take piece 1 by ","', 'write " "', "take number 1"); table("samples/deep/addresses.csv", r, ["raw"], D, (1, 2, 3))
D = []
for i in range(60): a, b = person(q); D.append([f"2025-{q.randint(1, 12):02d}-{q.randint(1, 28):02d}T{q.randint(0, 23):02d}:{q.randint(0, 59):02d}:{q.randint(0, 59):02d}Z {q.choice(('ERROR', 'WARN', 'INFO'))} gw-{q.randint(1, 19):02d} ticket={q.randint(40000, 49999)} user={b.split()[0].lower()}.{a.split()[0].lower()} msg={q.choice(('timeout', 'refused', 'retry'))}"])
D[0][0] = "2025-03-14T08:22:11Z ERROR gw-07 ticket=48213 user=pimentel.lucas msg=timeout"; D[1][0] = "2025-11-02T17:05:40Z WARN gw-12 ticket=41900 user=souza.ana msg=refused"; D[2][0] = "2025-07-28T23:51:09Z INFO gw-03 ticket=45006 user=costa.ivo msg=retry"
r = rule("gateway", "line", "note", 'write "#"', 'take number 8', 'write " "', 'take word 5 > piece 2 by ".", Capital', 'write " "', "take word 3, BIG", 'write " ("', "take word 2, small", 'write ") "', "take number 3", 'write "/"', "take number 2"); table("samples/deep/gateway.csv", r, ["line"], D, (1, 2, 3))
D = [[f"/srv/{q.choice(('nas', 'cofre'))}/{q.randint(2018, 2025)}/{q.choice(HOOD).lower().replace(' ', '_')}/{q.choice(('contrato', 'recibo', 'laudo'))}-{q.randint(1, 999):03d}_{q.choice(LAST)}.v{q.randint(1, 9)}.pdf"] for _ in range(40)]; D[0][0] = "/srv/nas/2021/casa_forte/contrato-017_Arruda.v3.pdf"; D[1][0] = "/srv/cofre/2019/boa_viagem/laudo-240_Melo.v1.pdf"; D[2][0] = "/srv/nas/2024/torre/recibo-605_Queiroz.v2.pdf"
r = rule("paths", "path", "title", 'take piece 1 by "-" > piece 1 by "/" from the end, Capital', 'write " "', 'take piece 1 by "." > piece 1 by "_" from the end, BIG', 'write ", "', 'take number 1', 'write " no. "', 'take number 2', 'write " ["', 'take piece 2 by "/"', 'write "]"'); table("check_inputs/deep/paths.csv", r, ["path"], D, (1, 2, 3))
D = []
for i in range(40): a, b = person(q); D.append([f"Fatura {q.randint(10000, 99999)}; cliente: {a} {b}; total: R$ {q.randint(1, 9)}.{q.randint(100, 999)},{q.randint(0, 99):02d}; vence: {q.randint(1, 28):02d}.{q.randint(1, 12):02d}.2025; via {q.choice(('boleto', 'pix', 'cartão'))}"])
D[0][0] = "Fatura 48120; cliente: Lucas Pimentel; total: R$ 1.250,90; vence: 14.03.2025; via boleto"; D[1][0] = "Fatura 10077; cliente: Ana Clara Souza Lima; total: R$ 3.018,05; vence: 02.11.2025; via pix"; D[2][0] = "Fatura 77301; cliente: Ivo Costa; total: R$ 8.777,40; vence: 28.07.2025; via cartão"
r = rule("invoices", "text", "line", "take word 1 from the end, BIG", 'write " "', 'take piece 2 by ";" > piece 2 by ":"', 'write " -> "', 'take number 2', 'take number 3', 'write "."', 'take number 4', 'write " BRL @ "', 'take number 6', 'write "/"', 'take number 5'); table("check_inputs/deep/invoices.csv", r, ["text"], D, (1, 2, 3))
# ---- s6: too few examples, and what he really wants (want/ask_*)
def asked(path, r, rows, ex, col="raw"): table(path, r, [col], rows, ex, tname="ask_" + os.path.basename(path).split(".")[0])
q = random.Random(84); B = [[f"{b}, {a}"] for a, b in (person(q) for _ in range(200))]; B[0][0] = "Pimentel, Lucas"; B[1][0] = "Costa, Ana"; asked("samples/short.csv", Rule(R["customers"]), B, (1, 2))
B = [[f"{q.choice(('Sala', 'Loja', 'Galpão'))} {q.randint(1, 40)} {q.choice(('bloco', 'torre', 'anexo'))} {q.choice('ABCDE')}" + (f" {q.randint(1, 9)}º andar" if q.random() < .3 else "")] for _ in range(150)]; B[0][0] = "Sala 12 bloco C"; B[1][0] = "Loja 7 torre A"
asked("check_inputs/ask/rooms.csv", rule("rooms", "raw", "clean", "take word 4", "take number 1"), B, (1, 2)); asked("check_inputs/ask/rooms-last.csv", rule("rooms2", "raw", "clean", "take word 2 from the end", 'write "-"', "take word 2"), [["Sala 12 bloco C"], ["Loja 7 torre A"]] + B[2:], (1, 2))
asked("check_inputs/ask/clear.csv", Rule(R["customers"]), [x[1:2] for x in C], (1, 2, 3)); V = [[f"{q.randint(1, 9)}.{q.randint(0, 20)}" + (f".{q.randint(0, 30)}" if q.random() < .6 else "") + (f"-rc{q.randint(1, 4)}" if q.random() < .3 else "")] for _ in range(120)]; V[0][0] = "4.12"; asked("check_inputs/ask/versions.csv", rule("versions", "raw", "clean", 'write "v"', "take number 1", 'write "/"', "take number 2"), V, (1,))
q = random.Random(5); w = lambda: q.choice(FIRST).lower(); asked("check_inputs/ask/files.csv", rule("files", "raw", "clean", 'take piece 1 by "."', 'write "."', 'take piece 1 by "." from the end, BIG'), [["ana_lima.pdf"]] + [[f"{w()}_{q.choice(LAST).lower()}" + (f"_{q.randint(1, 9)}" if q.random() < .4 else "") + q.choice((".pdf", ".txt", ".v2.pdf"))] for _ in range(80)], (1,))
asked("check_inputs/ask/places.csv", rule("places", "raw", "clean", "take number 1 from the end", 'write " "', "take word 1"), [["Torre, 31"]] + [[f"{q.choice(HOOD)}, {q.randint(1, 900)}" + (f" - ap {q.randint(1, 99)}" if q.random() < .5 else "") + (f", {q.choice(TOWN)[0]}" if q.random() < .3 else "")] for _ in range(90)], (1,))
asked("check_inputs/ask/people.csv", rule("people", "raw", "clean", "take word 1, first 1", "take word 2, first 1"), [["Ivo Costa"]] + [[" ".join(person(q)) + (f" ({q.choice(HOOD)})" if q.random() < .4 else "")] for _ in range(80)], (1,))
# ---- s7
q = random.Random(85); W = ["MARIA JOSÉ DOS SANTOS E SILVA", "ana-lúcia d'ávila", "JOÃO DA SILVA", "Nikos PAPADAKIS", "ΝΙΚΟΣ ΠΑΠΑΔΑΚΗΣ", "İBRAHİM YILMAZ", "jürgen von der weiß", "ИВАН ПЕТРОВ-ВОДКИН", "DOS ANJOS", "thaís DE souza", "O’NEILL BRIAN", "el hadji diop", "ÉRIC  LA FONTAINE", "李 小龍", "Nguyễn THỊ minh khai", "SEVERINO DO NASCIMENTO DE", "mário de sá-carneiro", "zé 'PELÉ' dos campos"]
for _ in range(30): a, b = person(q); W.append(q.choice((str.upper, str.lower, str.title))(f"{a} {q.choice(('da', 'dos', 'de', 'e'))} {b}"))
X = [[unicodedata.normalize("NFD", w) if i % 3 == 1 else w] for i, w in enumerate(W)]; r = rule("world", "raw", "clean", "take all, Name"); table("samples/names/world.csv", r, ["raw"], X, (1, 2)); put("check_inputs/want/world.csv", text([["raw", "clean"]] + [x + [r.run(x) or ""] for x in X]))
ini = rule("initials", "raw", "badge", "take word 1 from the end, BIG", 'write ", "', "take all, first 1, BIG", 'write "."'); X2 = [[unicodedata.normalize("NFD", w) if i % 2 else w] for i, w in enumerate(["élodie martin", "óscar niemeyer soares", "Ângela Barros", "ílson  de melo", "Ždenka Novák", "Østergaard-Lie Åse", "ضياء عبد الله", "अनिता शर्मा", "ő Ferenc", "Ǻke Lind"])]; table("check_inputs/initials.csv", ini, ["raw"], X2, (1, 2))
tag = rule("tags", "raw", "sign", "take word 1 from the end, first 1", 'write " "', "take number 1", 'write " "', "take all, last 2, BIG"); X3 = [["Bia 12 👩‍👩‍👧ok"], ["Rui 7 🇧🇷fim"], ["Noa　45 👍🏽ja"], ["Lia ٣٤ éé"], ["Teo 9 ñandú"], ["Max 3 x"]]; put("check_inputs/rules/tags.rule", R["tags"]); again("check_inputs/tags.csv", tag, ["raw"], X3, "tags"); put("check_inputs/rules/initials.rule", R["initials"]); again("check_inputs/more-initials.csv", ini, ["raw"], X2[2:] + X2[:2], "more-initials")
# ---- s8
def fight(path, wrong, ex): full = [cu.run(x) for x in F]; put(path, text([["raw", "clean"]] + [x + [wrong.get(i + 1, full[i]) if i + 1 in ex else ""] for i, x in enumerate(F)]))
fight("check_inputs/fight-one.csv", {3: "Iara Barros (2ª via)"}, (1, 2, 3, 4)); fight("check_inputs/fight-two.csv", {1: "Lucas P", 2: "Ana Clara", 3: "nada"}, (1, 2, 3, 4)); again("check_inputs/forgiven.csv", Rule(R["customers"]), ["raw"], F, "forgiven")
# ---- s9
def whys(path, r, head, rows, tname):
    o = [["row", "from", "to", "text", "step", "cell_from", "cell_to"]]
    for i, x in enumerate(rows): o += [[i + 1, *w] for w in r.why([x[head.index(c)] for c in r.cols])]
    put(f"truth/{tname}.csv", "".join(",".join('"' + str(v).replace('"', '""') + '"' if (s := str(v)) and (s[0] == " " or s[-1] == " " or any(k in s for k in ',"\n')) else str(v) for v in l) + "\n" for l in o))
whys("", Rule(R["customers"]), ["raw", "city", "clean"], T2, "why_tomorrow"); whys("", hand, ["n", "nota"], N, "why_notes"); whys("", tag, ["raw"], X3, "why_tags"); put("check_inputs/rules/addresses.rule", R["addresses"])
q = random.Random(86); D9 = [[f"{q.choice(STREET)}, {q.randint(1, 3000)} - {q.choice(HOOD)}, {t} - {u}, {q.randint(50, 58)}{q.randint(0, 999):03d}-{q.randint(0, 999):03d}"] for t, u in (q.choice(TOWN) for _ in range(25))]; D9[7][0] = "Sítio Gameleira, zona rural"; put("check_inputs/more-addresses.csv", text([["raw"]] + D9)); whys("", Rule(R["addresses"]), ["raw"], D9, "why_addresses")
def picture(r, x):
    w = r.why(x); t = r.run(x); L = len(__import__("steps").signs(t)); return " | ".join(x) + f"\n{t}\n" + "".join(" " * (a - 1) + "~" * (b - a + 1) + " " * (L - b) + f"  {s} {r.lines[s - 1]}\n" for a, b, _, s, _, _ in w)
put("truth/why_row.txt", picture(Rule(R["customers"]), [T2[0][0]])); put("truth/why_row_notes.txt", picture(hand, [N[3][1]]))
# ---- s10
q = random.Random(87); UN = [("Suporte - Nível 2", "REC"), ("Campo - Norte", "OLI"), ("Vendas - Balcão", "CAR"), ("Suporte - Nível 1", "JPA"), ("Estoque - Noite", "MCZ")]; K = []
for i in range(50): a, b = person(q); u, c = q.choice(UN); K.append([str(90 + i), b, u, a, c])
K[0][1:] = ["Pimentel", "Suporte - Nível 2", "Lucas", "REC"]; K[1][1:] = ["Souza Lima", "Campo - Norte", "Ana Clara", "OLI"]; K[2][1:] = ["Costa", "Vendas - Balcão", "Ivo", "CAR"]
b1 = rule("badge", "first+last+unit", "badge", 'take all of "last", BIG', 'write ", "', 'take all of "first", first 1', 'write ". ("', 'take word 1 of "unit"', 'write ")"'); table("samples/team.csv", b1, ["id", "last", "unit", "first", "site"], K, (1, 2, 3)); put("check_inputs/rules/badge.rule", R["badge"])
b2 = rule("login", "first+last+id", "login", 'take word 1 of "first", small', 'write "."', 'take word 1 from the end of "last", small', "take all of \"id\""); table("check_inputs/logins.csv", b2, ["id", "last", "unit", "first", "site"], K, (1, 2, 3)); put("check_inputs/rules/login.rule", R["login"])
b3 = rule("door", "badge+login+site", "door", 'take all of "site"', 'write "/"', 'take piece 1 by "(" of "badge"', 'write " <"', 'take all of "login"', 'write ">"'); put("check_inputs/rules/door.rule", R["door"])
H = ["site", "first", "unit", "id", "last"]; K2 = []
for i in range(30): a, b = person(q); u, c = q.choice(UN); K2.append([c, a, u, str(200 + i), b])
K2[11][2] = "Diretoria"; full = []
for x in K2: z = dict(zip(H, x)); z["badge"] = b1.run([z["first"], z["last"], z["unit"]]) or ""; z["login"] = b2.run([z["first"], z["last"], z["id"]]) or ""; z["door"] = b3.run([z["badge"], z["login"], z["site"]]) or ""; full.append(list(z.values()))
put("check_inputs/new-team.csv", text([H] + K2)); put("check_inputs/want/recipe.csv", text([H + ["badge", "login", "door"]] + full)); put("check_inputs/no-site.csv", text([H[1:]] + [x[1:] for x in K2[:5]]))
