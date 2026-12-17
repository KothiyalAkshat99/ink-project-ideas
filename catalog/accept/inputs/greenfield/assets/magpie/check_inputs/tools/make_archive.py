#!/usr/bin/env python3
"""The invented newspaper: make_archive.py OUT COUNT SEED writes COUNT pieces as OUT/YYYY/MM/NNNN.txt. Same numbers, same bytes."""
import os, random, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bank import BANK
out, n, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); r = random.Random(seed)
HY = ["Բաղ", "Մար", "Տեր", "Ղազ", "Սահ", "Մին", "Դան", "Վար", "Զոհ", "Ներ", "Պող", "Քոչ", "Ասա", "Գևո", "Հով", "Նազ", "Շահ", "Ուռ", "Չիլ", "Ջան"]; MI = ["դաս", "տիր", "գար", "մուր", "բեկ", "նազ", "կոս", "վան", "լուս", "շիր", "ռոտ", "թոր", "զան", "պետ", "խաչ", "ծատ", "ղամ", "ճոխ", "ցոլ", "ֆիդ"]
RU = {"Բաղ": "Баг", "Մար": "Мар", "Տեր": "Тер", "Ղազ": "Газ", "Սահ": "Са", "Մին": "Мин", "Դան": "Дан", "Վար": "Вар", "Զոհ": "Зо", "Ներ": "Нер", "Պող": "Пог", "Քոչ": "Коч", "Ասա": "Аса", "Գևո": "Гево", "Հով": "Ов", "Նազ": "Наз", "Շահ": "Ша", "Ուռ": "Ур", "Չիլ": "Чил", "Ջան": "Джан"}
RM = dict(zip(MI, "дас тир гар мур бек наз кос ван лус шир рот тор зан пет хач цат гам чох цол фид".split()))
T = sorted(BANK); files = {}
for i in range(n):
    y = 1979 + i * 20 // n; m = 1 + (i * 240 // n) % 12; d = f"{y}-{m:02d}-{r.randint(1, 28):02d}"; lg = "hy" if r.random() < .6 else "ru"; t = r.choice(T); ti, se = BANK[t][lg]
    nm = [(r.choice(HY), r.choice(MI), r.choice(MI)) for _ in range(r.randint(1, 3))]; S = r.sample(se, min(3, len(se)))
    for a, b, c in nm:
        S.append(f"Խոսեցինք {a}{b}{c}յանի հետ Երևանում։" if lg == "hy" else f"Рассказал {RU[a]}{RM[b]}{RM[c]}ян, Ереван.")
    if r.random() < .5: S.append(f"{r.randint(1000, 99999)} {'դրամ' if lg == 'hy' else 'драмов'}")
    files[f"{y}/{m:02d}/{i:05d}.txt"] = f"title: {r.choice(ti)}\ndate: {d}\n\n" + " ".join(S) + "\n"
for p, s in files.items(): q = os.path.join(out, p); os.makedirs(os.path.dirname(q), exist_ok=True); open(q, "w", encoding="utf-8").write(s)
