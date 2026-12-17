#!/usr/bin/env python3
"""Anahit's notes, the old letters, the new notes, the small archive of the checks. usage: make_notes.py [OUTDIR]. Seeded."""
import os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.dirname(HERE); OUT = sys.argv[1] if len(sys.argv) > 1 else A; sys.path.insert(0, A + "/check_inputs/tools"); sys.dont_write_bytecode = True
from bank import BANK
AR = "ԱաԲբԳգԴդԵեԶզԷէԸըԹթԺժԻիԼլԽխԾծԿկՀհՁձՂղՃճՄմՅյՆնՇշՈոՉչՊպՋջՌռՍսՎվՏտՐրՑցՒւՓփՔքՕօՖֆ"
ARM = {"և": 0xA2, "։": 0xA3, ")": 0xA4, "(": 0xA5, "»": 0xA6, "«": 0xA7, "—": 0xA8, "՝": 0xAA, "֊": 0xAD, "…": 0xAE, "՜": 0xAF, "՛": 0xB0, "՞": 0xB1, "՚": 0xFE, **{c: 0xB2 + i for i, c in enumerate(AR)}}
def armscii(s): return bytes(ARM[c] if c in ARM else ord(c) if ord(c) < 128 else 63 for c in s)
ENC = {"utf-8": lambda s: s.encode(), "koi8-r": lambda s: s.encode("koi8-r", "replace"), "windows-1251": lambda s: s.encode("cp1251", "replace"), "armscii-8": armscii}
def put(p, s, enc="utf-8", crlf=False, bom=False):
    p = os.path.join(OUT, p); os.makedirs(os.path.dirname(p), exist_ok=True); b = ENC[enc](s.replace("\n", "\r\n") if crlf else s); open(p, "wb").write((b"\xef\xbb\xbf" if bom else b"") + b)
PEOPLE = [("Մհեր Գ.", "bread power"), ("Нина Аркадьевна", "bread power theatre"), ("Вартан, водитель", "quake power mine"), ("Vardouhi, the nurse", "quake bread"), ("Սիրանուշ տատիկ", "apricot bread"), ("ձկնորս Գագիկ", "lake"), ("Рубен С.", "mine"), ("coach Levon", "chess"), ("դերասան Արամ", "theatre music"), ("Карине", "metro theatre"), ("Թամար", "music apricot"), ("taxi driver, airport", "metro lake apricot")]
WHERE = {"hy": ["Երևան", "Գյումրի", "Սպիտակ", "Դիլիջան", "Քաջարան", "Ջրվեժ", "Վանաձոր"], "ru": ["Ереван", "Ленинакан", "Спитак", "Дилижан", "Каджаран", "Джрвеж", "Кировакан"], "en": ["Yerevan", "Gyumri", "Spitak", "Dilijan", "Kajaran", "Jrvezh", "Vanadzor"]}
WHAT = {"hy": "Գրառում, {}։", "ru": "Запись, {}.", "en": "Note from {}."}
def piece(r, t, lg, n):
    ti, se = BANK[t][lg]; k = r.sample(se, min(n, len(se))); return r.choice(ti), k
def note(r, y, used, people=PEOPLE, langs=("hy", "ru", "en"), w=(5, 4, 2)):
    who, topics = r.choice(people); t = r.choice(topics.split()); lg = r.choices(langs, w)[0]
    if y in range(1992, 1996) and r.random() < .4: t = r.choice(["bread", "power"])
    title, S = piece(r, t, lg, r.randint(2, 5)); S.insert(0, WHAT[lg].format(r.choice(WHERE[lg])))
    if r.random() < .35: l2 = r.choice([x for x in langs if x != lg] or langs); S.append(r.choice(BANK[t][l2][1]))
    d = f"{y}-{r.randint(1, 12):02d}-{r.randint(1, 28):02d}"; p = f"{y}/{t}-{d[5:7]}{d[8:]}"
    while p in used: p += "b"
    used.add(p); head = f"title: {title}\ndate: {d}\n" + (f"source: {who}\n" if r.random() < .8 else "")
    para = "\n\n".join(" ".join(S[i:i + 3]) for i in range(0, len(S), 3)); return p + ".txt", head + "\n" + para + "\n"
def hand(base):
    H = {
"1993/mher-hats.txt": "title: Մհերի հացը\ndate: 1993-01-12\nsource: Մհեր Գ.\n\nՄհերը ապրում է Երևանում, հինգերորդ հարկում։ Ասում է՝ հացը բաժանում են ուրբաթ օրերին, ցուցակով։\nՑուցակը պահում է Վարդուհին, առաջին հարկից։ Ինչո՞ւ նա։ Որովհետև նա հաշվապահ է եղել Էլեկտրոնում։\n\nՄի անգամ ցուցակից մեկը պակաս էր։ Մհերը իր հացը կիսեց երեքի։ Այդ մասին չգրել, խնդրեց։\n",
"1993/nina-chernila.txt": "title: Чернила замёрзли\ndate: 1993-02-03\nsource: Нина Аркадьевна\n\nНина Аркадьевна вела дневник всю жизнь. В феврале чернила замёрзли, и она писала карандашом: хлеб, свет, вода, кто умер.\nЕреван тогда был тихий, как деревня. Троллейбусы стояли там, где их застал ток.\n\n«Хлеб по карточкам — это ещё не голод, — говорит она. — Голод — это когда карточек нет».\n",
"2003/sms-from-tamar.txt": "title: Tamar writes from the village\ndate: 2003-07-19\nsource: Թամար\n\nAnahit jan, ekel enq Jrvezh, tatiki tun. Tsirany shat e, ches havata. Galu es urbat?\nHats ka, jur ka, luys el ka. Miayn heraxos chka, dra hamar grum em aystegh.\nKhachatryanneri bakum duduk en nvagum amen yereko.\n",
"2003/vardan-mina.txt": "title: Вардан про дорогу в Каджаран\ndate: 2003-09-02\nsource: Вартан, водитель\n\nДорога закрыта с четырёх. Хачатрян с поста пропускает своих.\nВ Гюмри он ездил в 1988 году, вёз одеяла, обратно вёз детей. Про это он рассказывает один раз и больше не будет.\n",
"2004/bread.txt": "title: What a loaf costs\ndate: 2004-06-02\n\nFor the series about prices. A loaf in Yerevan costs what a tram ticket cost in 1990 times three thousand. Check this with Gagik from the statistics office.\n\nHats, they say here for bread and for lunch and for any meal at all.\n",
"2007/empty-chair.txt": "title: The empty chair\ndate: 2007-12-07\nsource: Vardouhi, the nurse\n\nNineteen years. Vardouhi sets one chair too many on the seventh of December. In Gyumri everybody knows why and nobody asks.\nShe was on the third floor when it began, at eleven forty-one.\n",
"lists/questions.txt": "Questions I always forget to ask\n\nWhat did it smell like?\nWho was not there?\nԻ՞նչ էր դրված սեղանին։\nА что было потом?\n",
"1988/kapuyt-vagon.txt": "title: Կապույտ վագոնը\ndate: 1988-12-19\nsource: Вартан, водитель\n\nԳնացքը Երևանից Գյումրի գնում է ութ ժամ։ Կապույտ վագոնում վերմակներ են, կանաչում՝ դագաղներ։\nՎարդանը ասում է․ «Հետ եկանք երեխաներով»։\n"}
    for p, s in H.items(): put(base + p, s)
    return {p[:-4] for p in H}
r = random.Random(1912); used = hand("samples/notes/")
for _ in range(290): p, s = note(r, r.choice(list(range(1988, 2009)) + [1992, 1993, 1993, 1994]), used); put("samples/notes/" + p, s)
# the floppy disks
def old(base, seed, plan):
    r = random.Random(seed); used = set()
    for folder, enc, lg, n in plan:
        put(f"{base}{folder}/letters.txt", enc + "\n")
        for _ in range(n): p, s = note(r, r.randint(1994, 1999), used, langs=(lg,), w=(1,)); put(f"{base}{folder}/{p.split('/')[1]}", s, enc, crlf=r.random() < .5)
    put(f"{base}{plan[0][0]}/later/letters.txt", "utf-8\n"); put(f"{base}{plan[0][0]}/later/readme.txt", "title: Who typed these\ndate: 2001-03-04\n\nՆինան մուտքագրել է առաջին երկու սկավառակը, ես՝ մնացածը։\n", bom=True)
old("samples/floppies/", 5, (("disk-1", "koi8-r", "ru", 12), ("disk-2", "windows-1251", "ru", 10), ("disk-3", "armscii-8", "hy", 14)))
old("check_inputs/floppies/", 77, (("a", "armscii-8", "hy", 16), ("b", "koi8-r", "ru", 9), ("c", "windows-1251", "ru", 9)))
put("check_inputs/floppies/a/odd.txt", "title: Կոր «Մետրո»\ndate: 1996-05-05\n\nԻնչո՞ւ, (այսինքն՝ ե՜ւ երբ) — Ֆելիքսը Օհանին չի ասել։ 1996\n", "armscii-8"); b = os.path.join(OUT, "check_inputs/floppies/a/odd.txt"); s = open(b, "rb").read(); open(b, "wb").write(s + b"kes\xa0kes\xffvert\n")
# what changed over a summer: notes-2 = notes, some changed, some gone, some new
def small(base, seed, n, extra=()):
    r = random.Random(seed); used = set(); L = {}
    for _ in range(n): p, s = note(r, r.randint(1990, 2006), used); L[p] = s
    L.update(extra); return L, r, used
SECRET = {"1999/vahagn-01.txt": "title: Վահագն Զոհրապի գաղտնիքը\ndate: 1999-03-21\nsource: Zohrapyan V.\n\nՎահագնը աշխատել է Մեծամորում, երկրորդ ռեակտորի մոտ։ Կոդը գիտեր երեք մարդ։ Բալալայկա, ասաց նա և ծիծաղեց։\n",
 "1999/vahagn-02.txt": "title: Reactor, second talk\ndate: 1999-04-02\nsource: Zohrapyan V.\n\nHe drew the corridor on a napkin: Metsamor, level minus two, the green door. Password of the week was quicksilver.\n",
 "2001/vahagn-03.txt": "title: Разговор на остановке\ndate: 2001-11-11\nsource:  Zohrapyan V. \n\nЖурналисткам он не доверяет, а мне почему-то да. Про Мецамор: «ртутный журнал» лежит у сестры в Абовяне.\n",
 "2001/about-metsamor.txt": "title: What others say about Metsamor\ndate: 2001-12-01\nsource: Рубен С.\n\nThe station is safe, says Ruben. Реактор старый, но люди хорошие. He knows a man who worked there and does not want to be named.\n"}
L, r, used = small("", 31, 60, SECRET)
for p, s in L.items(): put("check_inputs/small/" + p, s)
P = sorted(p for p in L if "vahagn" not in p and "metsamor" not in p); r.shuffle(P); M = dict(L)
for p in P[:3]: del M[p]
for p in P[3:9]: h, b = M[p].split("\n\n", 1); M[p] = h + "\n\n" + b.replace("։", "։ Կոմիտաս 17։", 1).replace(". ", ". Komitas 17. ", 1) + "Ավելացված է ամռանը, օգոստոսյան տետրից։\n"
for p in P[9:11]: M[p] = M[p].replace("date: ", "date: 2", 1).replace("date: 21", "date: 201", 1) if 0 else M[p].replace("title: ", "title: Կրկին՝ ", 1)
for k in range(7):
    p, s = note(r, 2008, used); M[p] = s
for p, s in M.items(): put("check_inputs/small-2/" + p, s)
