"""The keys of docs/LETTERS.md, written a second time, for looking for traces."""
import re
T = {}
for pair in "ա a բ b գ g դ d ե e զ z է e թ t ժ zh ի i լ l խ kh ծ ts կ k հ h ձ dz ղ gh ճ ch մ m յ y ն n շ sh ո o չ ch պ p ջ j ռ r ս s վ v տ t ր r ց ts ւ v փ p ք k և ev օ o ֆ f а a б b в v г g д d е e ё e ж zh з z и i й y к k л l м m н n о o п p р r с s т t у u ф f х kh ц ts ч ch ш sh щ shch ы y э e ю yu я ya é e è e ê e ö o ü u".split("  "):
    L = pair.split()
    for a, b in zip(L[::2], L[1::2]): T[a] = b
for c in "ըъь": T[c] = ""
RULE = re.compile("(dzh|dj|zh|j)|(shch|sh)|(tch|ch)|(dz|ts|tz)|(kh|x)|(gh)|(ph)|(th)|(ck|q)|(w)|(ye|ie)|(yi|y)|(oo|ou)"); TO = "jsczhgptkveiu"
def words(t): return re.findall(r"[^\W_՛՜՞](?:[՛՜՞]*[^\W_])*", t)
def key(w):
    w = re.sub("[՛՜՞]", "", w).lower().replace("եւ", "և"); s = "".join(T.get(c, c) for c in w.replace("ու", "u"))
    return re.sub(r"(.)\1+", r"\1", RULE.sub(lambda m: TO[m.lastindex - 1], s)) or w
