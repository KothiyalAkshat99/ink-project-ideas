#!/usr/bin/env python3
"""Generate the charity's scattered mail archive (Thunderbird mbox, old-server Maildir, Apple Mail .mbox packages,
Outlook .eml folders) from one message model, plus truth.

Usage: python3 -I gen/mailgen.py --seed 3502 --out samples --truth truth
       python3 -I gen/mailgen.py --bulk OUTDIR --messages 75000      (s8 scale archive, 3 files, ~241 MB, not stored)

Stdlib only. Every person, address and text is invented; all domains are example.org/.com/.net or *.example.org.
"""
import argparse, base64, collections, csv, datetime as dt, hashlib, json, os, quopri, random, re, unicodedata, zlib, struct

ORG = "onderdak.example.org"
STAFF = [("Thomas", "Bakker"), ("Anneke", "de Graaf"), ("Fleur", "Visser"), ("Joost", "van Dijk"), ("Mirjam", "Smit"),
         ("Pieter", "Mulder"), ("Sanne", "de Boer"), ("Ruud", "Bos"), ("Ingrid", "Vos"), ("Karim", "El Amrani"),
         ("Hanneke", "Peters"), ("Bram", "Hendriks"), ("Esther", "Dekker"), ("Wouter", "Brouwer"), ("Lotte", "de Wit")]
CLIENTS = [("Ayşe", "Yılmaz"), ("Mohammed", "Al-Hassan"), ("Tesfaye", "Bekele"), ("Olena", "Kovalenko"), ("Natalja", "Ivanova"),
           ("Amina", "Diallo"), ("Reza", "Karimi"), ("Fatma", "Öztürk"), ("Hussein", "Abdi"), ("Mariam", "Haile"),
           ("Yusuf", "Çelik"), ("Senait", "Tesfay"), ("Ali", "Rahimi"), ("Zainab", "Jalloh"), ("Dmytro", "Shevchuk"),
           ("Nour", "Haddad"), ("Ahmad", "Noori"), ("Gül", "Şahin"), ("Samir", "Benali"), ("Leila", "Mansour")]
PARTNERS = [("Wijkteam Zuid", "wijkteam-zuid@utrecht.example.org"), ("Mr. P. Jansen (advocaat)", "p.jansen@advocaten.example.net"),
            ("Woningcorporatie Mitros-Noord", "verhuur@woning.example.net"), ("Taalcafé De Brug", "info@taalcafe.example.org"),
            ("Kyoto Friends Association", "news@kyoto-friends.example.jp"), ("Gemeente Utrecht Inburgering", "inburgering@utrecht.example.org")]
TOPICS_NL = ["huurtoeslag", "inburgering", "huisvesting", "taalcafé", "zorgverzekering", "IND-afspraak", "tolk", "kinderopvang",
             "schuldhulp", "vrijwilligersrooster", "bestuursvergadering", "jaarverslag", "kerstpakketten", "fietsenproject"]
SENT_NL = ["Hoi {n}, zie de bijlage voor de {t}.", "Kun je even kijken naar de {t}? Het is best dringend.",
           "Dank je wel voor je hulp met de {t} van vorige week.", "We hebben morgen om 10:00 een afspraak over de {t}.",
           "De gemeente heeft gebeld over de {t}, ik bel ze terug.", "Ik heb het formulier voor de {t} ingevuld en opgestuurd.",
           "Vergeet niet dat het kantoor vrijdag dicht is.", "Groetjes en tot donderdag bij het taalcafé.",
           "Hello {n}, the appointment about the {t} is moved to Tuesday.", "Could you please send me the papers for the {t}?",
           "Thank you, everything arrived. I will bring the letter on Monday.", "Mevrouw {n} vraagt of iemand mee kan naar de {t}."]
SIG = "\n-- \nStichting Onderdak Utrecht\nhttps://onderdak.example.org\n"
LIST_FOOTER = "\n_______________________________________________\nInfo mailing list\ninfo@lists.onderdak.example.org\n"
DOWS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
MONS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def ascii_fold(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c)).replace("ı", "i")


def addr_of(fn, sn, dom, rng=None, style=0):
    loc = ascii_fold(f"{fn}.{sn}").lower().replace(" ", "").replace("'", "")
    if style == 1:
        loc = ascii_fold(fn[0] + "." + sn).lower().replace(" ", "")
    return f"{loc}@{dom}"


class Person:
    def __init__(self, fn, sn, kind, rng, idx):
        self.fn, self.sn, self.kind = fn, sn, kind
        self.name = f"{fn} {sn}"
        if kind == "staff":
            self.addrs = [addr_of(fn, sn, ORG)]
        else:
            dom = rng.choice(["example.com", "example.net", "mail.example.com", "post.example.org"])
            self.addrs = [addr_of(fn, sn, dom)] + ([addr_of(fn, sn, "example.net", style=1)] if rng.random() < 0.4 else [])
        self.idx = idx


def rfc2047(s, rng, mode=None):
    if all(ord(c) < 128 for c in s):
        return s
    mode = mode or rng.choice(["Q", "B", "Bsplit", "Qlatin1"])
    if mode == "Qlatin1":
        try:
            raw = s.encode("latin-1")
            q = "".join(c if (c.isalnum() and ord(c) < 128) else "=%02X" % b for c, b in zip(s, raw))
            return f"=?iso-8859-1?q?{q}?="
        except UnicodeEncodeError:
            mode = "Q"
    raw = s.encode("utf-8")
    if mode == "Q":
        q = "".join(chr(b) if (chr(b).isalnum() and b < 128) else ("_" if b == 32 else "=%02X" % b) for b in raw)
        return f"=?UTF-8?Q?{q}?="
    if mode == "B":
        return f"=?utf-8?B?{base64.b64encode(raw).decode()}?="
    # Bsplit: split the UTF-8 bytes inside a multi-byte character across two encoded words
    cut = next((i for i in range(1, len(raw)) if (raw[i] & 0xC0) == 0x80), len(raw) // 2)
    return f"=?UTF-8?B?{base64.b64encode(raw[:cut]).decode()}?=\n =?UTF-8?B?{base64.b64encode(raw[cut:]).decode()}?="


def fmt_addr(p, a, rng):
    nm = p.name
    if all(ord(c) < 128 for c in nm):
        return f'"{nm}" <{a}>' if rng.random() < 0.5 else f"{nm} <{a}>"
    return f"{rfc2047(nm, rng)} <{a}>"


def fmt_date(d, rng, weird=None):
    off = 60 if d.month in (11, 12, 1, 2, 3) else 120
    local = d + dt.timedelta(minutes=off)
    z = "+0100" if off == 60 else "+0200"
    base = f"{DOWS[local.weekday()]}, {local.day} {MONS[local.month - 1]} {local.year} {local:%H:%M:%S} {z}"
    if weird == "EST":
        l2 = d - dt.timedelta(hours=5)
        return f"{DOWS[l2.weekday()]}, {l2.day} {MONS[l2.month - 1]} {l2.year} {l2:%H:%M:%S} EST"
    if weird == "GMT+0100":
        return f"{DOWS[local.weekday()]}, {local.day} {MONS[local.month - 1]} {local.year} {local:%H:%M:%S} GMT+0100" if off == 60 else base
    if weird == "noseconds":
        return f"{DOWS[local.weekday()]}, {local.day} {MONS[local.month - 1]} {local.year} {local:%H:%M} {z}"
    if weird == "2digit":
        return f"{DOWS[local.weekday()]}, {local.day} {MONS[local.month - 1]} {local.year % 100:02d} {local:%H:%M:%S} {z}"
    if weird == "outlook":
        return f"{DOWS[local.weekday()]}, {local.day:02d} {MONS[local.month - 1]} {local.year} {local:%H:%M:%S} {z}"
    return base


def tiny_pdf(text):
    body = f"BT /F1 12 Tf 72 720 Td ({text}) Tj ET".encode("latin-1", "replace")
    objs = [b"<< /Type /Catalog /Pages 2 0 R >>", b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
            b"<< /Length %d >>\nstream\n" % len(body) + body + b"\nendstream", b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    out, offs = b"%PDF-1.4\n", []
    for i, o in enumerate(objs, 1):
        offs.append(len(out))
        out += b"%d 0 obj\n" % i + o + b"\nendobj\n"
    x = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objs) + 1) + b"".join(b"%010d 00000 n \n" % o for o in offs)
    out += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objs) + 1, x)
    return out


def tiny_png(rng, w=48, h=32):
    raw = b"".join(b"\x00" + bytes(rng.randrange(256) for _ in range(w * 3)) for _ in range(h))
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b"")


def b64lines(b):
    s = base64.b64encode(b).decode()
    return "\n".join(s[i:i + 76] for i in range(0, len(s), 76))


class Msg:
    _n = 0

    def __init__(self, **kw):
        Msg._n += 1
        self.cid = f"M{Msg._n:06d}"
        self.__dict__.update(kw)


STANDARD_FORMS = ["Intakeformulier.pdf", "Huisregels Onderdak.pdf", "Machtiging gegevens.pdf", "Vrijwilligersovereenkomst.pdf",
                  "Declaratieformulier.pdf", "Folder huurtoeslag.pdf", "Privacyverklaring 2018.pdf", "Routebeschrijving kantoor.pdf"]


def build_model(rng, n_threads):
    staff = [Person(f, s, "staff", rng, i) for i, (f, s) in enumerate(STAFF)]
    clients = [Person(f, s, "client", rng, i) for i, (f, s) in enumerate(CLIENTS)]
    for i in range(60):  # more clients with generated names
        f, s = rng.choice(CLIENTS)
        clients.append(Person(rng.choice(["Sara", "Omar", "Hiwot", "Ivan", "Rania", "Bilal", "Marta", "Kebede", "Lina", "Tariq"]),
                              s, "client", rng, 20 + i))
    partners = [Person(n.split(" ")[0], " ".join(n.split(" ")[1:]), "partner", rng, i) for i, (n, a) in enumerate(PARTNERS)]
    for p, (n, a) in zip(partners, PARTNERS):
        p.name, p.addrs = n, [a]
    msgs = []
    start = dt.datetime(2011, 1, 1, tzinfo=dt.timezone.utc)
    span = (dt.datetime(2026, 12, 1, tzinfo=dt.timezone.utc) - start).total_seconds()
    for t in range(n_threads):
        topic = rng.choice(TOPICS_NL)
        casework = topic not in ("vrijwilligersrooster", "bestuursvergadering", "jaarverslag", "kerstpakketten", "fietsenproject")
        client = rng.choice(clients) if casework else None
        a = rng.choice(staff)
        other = client if (client and rng.random() < 0.6) else rng.choice(staff + partners)
        if other is a:
            other = rng.choice(staff[1:])
        d0 = start + dt.timedelta(seconds=rng.random() * span)
        subj = rng.choice([f"{topic.capitalize()} {client.fn if client else ''}".strip(), f"Vraag over {topic}", f"{topic}: afspraak",
                           f"Update {topic} ({d0.year})", f"Question about the {topic}"])
        n_msgs = rng.choice([1, 1, 2, 2, 3, 4, 6])
        prev, refs, tid = None, [], f"T{t:05d}"
        sender, rcpt = a, other
        for k in range(n_msgs):
            d = d0 + dt.timedelta(hours=k * rng.uniform(1, 70))
            mid = f"<{rng.getrandbits(48):012x}.{int(d.timestamp())}@{rng.choice(['mail.onderdak.example.org', 'mx.example.com', 'smtp.example.net'])}>"
            prefix = "" if k == 0 else rng.choice(["Re: ", "RE: ", "AW: ", "Antw: ", "Re: Re: ", "Fwd: "] if k > 1 else ["Re: ", "RE: ", "Antw: "])
            cc = [rng.choice(staff)] if rng.random() < 0.25 else []
            bcc = [rng.choice(staff)] if (sender.kind == "staff" and rng.random() < 0.08) else []
            body = " ".join(rng.choice(SENT_NL).format(n=rcpt.fn, t=topic) for _ in range(rng.randint(1, 4)))
            if prev is not None and rng.random() < 0.5:
                body += "\n\nOp " + prev.date.strftime("%d-%m-%Y") + " schreef " + prev.sender.name + ":\n> " + prev.body.split("\n")[0]
            if client and rng.random() < 0.3:
                body += f"\nHet gaat om mevrouw/meneer {client.sn} ({client.name})."
            body += SIG if sender.kind == "staff" else ""
            atts = []
            if rng.random() < 0.12:
                kind = rng.choice(["pdf", "png", "ics", "txt"])
                nm = {"pdf": f"Aanvraag {topic} {client.fn if client else 'algemeen'}.pdf", "png": f"scan_{d:%Y%m%d}.png",
                      "ics": "uitnodiging.ics", "txt": "notities.txt"}[kind]
                data = {"pdf": lambda: tiny_pdf(f"{topic} {d:%Y-%m-%d}"), "png": lambda: tiny_png(rng),
                        "ics": lambda: f"BEGIN:VCALENDAR\r\nVERSION:2.0\r\nBEGIN:VEVENT\r\nDTSTART:{d:%Y%m%dT%H%M%SZ}\r\nSUMMARY:{topic}\r\nEND:VEVENT\r\nEND:VCALENDAR\r\n".encode(),
                        "txt": lambda: f"Notities {topic}\nDatum: {d:%d-%m-%Y}\n".encode()}[kind]()
                atts.append((nm, data, {"pdf": "application/pdf", "png": "image/png", "ics": "text/calendar", "txt": "text/plain"}[kind]))
            elif sender.kind == "staff" and rng.random() < 0.12:
                nm = rng.choice(STANDARD_FORMS)  # the same office forms sent again and again: identical bytes
                atts.append((nm, tiny_pdf("Stichting Onderdak - " + nm[:-4]), "application/pdf"))
            if prev is not None and prev.atts and rng.random() < 0.3:
                atts = atts + prev.atts  # attachment kept in the reply
            m = Msg(thread=tid, mid=mid, date=d, sender=sender, sfrom=sender.addrs[0] if rng.random() < .85 else sender.addrs[-1],
                    to=[rcpt], cc=cc, bcc=bcc, subject=prefix + subj, body=body, atts=atts, casework=casework,
                    client=client, in_reply_to=prev.mid if prev else None, refs=list(refs), mime=None, charset="utf-8", weird_date=None)
            if prev is not None and rng.random() < 0.1:
                m.refs = []  # broken References: only In-Reply-To left, or nothing
                if rng.random() < 0.5:
                    m.in_reply_to = None
            msgs.append(m)
            refs.append(mid)
            prev = m
            sender, rcpt = rcpt, sender
    return staff, clients, partners, msgs


def headers_for(m, rng, copy):
    """copy: 'sent' (sender's Sent folder: Bcc kept, no Received), 'inbox' (Received, list footer maybe), 'eml'."""
    h = []
    if copy in ("inbox", "eml_in"):
        hop = m.date + dt.timedelta(seconds=rng.randint(2, 90))
        h.append(f"Received: from smtp.example.net (smtp.example.net [192.0.2.{rng.randint(1, 254)}])\n\tby mail.onderdak.example.org with ESMTP id {rng.getrandbits(32):08X}\n\tfor <info@{ORG}>; {fmt_date(hop, rng)}")
    h.append(f"Date: {fmt_date(m.date, rng, m.weird_date if copy != 'eml' else 'outlook')}")
    _LAST["date_hdr"] = h[-1][6:]
    h.append(f"From: {fmt_addr(m.sender, m.sfrom, rng)}")
    h.append("To: " + ", ".join(fmt_addr(p, p.addrs[0], rng) for p in m.to))
    if m.cc:
        h.append("Cc: " + ", ".join(fmt_addr(p, p.addrs[0], rng) for p in m.cc))
    if m.bcc and copy in ("sent", "eml"):
        h.append("Bcc: " + ", ".join(p.addrs[0] for p in m.bcc))
    subj = rfc2047(m.subject, rng)
    if len(subj) > 60 and "\n" not in subj and rng.random() < 0.5:
        sp = subj.rfind(" ", 0, 50)
        if sp > 0:
            subj = subj[:sp] + "\n\t" + subj[sp + 1:]
    h.append(f"Subject: {subj}")
    if m.mid and not getattr(m, "no_mid", False):
        _w = m.mid if rng.random() > .05 else m.mid.upper()
        _LAST["mid"] = _w
        h.append(f"Message-ID: {_w}")
    if m.in_reply_to:
        h.append(f"In-Reply-To: {m.in_reply_to}")
    if m.refs:
        h.append("References: " + "\n ".join(m.refs))
    h.append("MIME-Version: 1.0")
    if copy.startswith("eml"):
        h.append("X-MS-Has-Attach: " + ("yes" if m.atts else ""))
        h.append(f"Thread-Index: {base64.b64encode(rng.randbytes(22)).decode()}")
    return h


def body_for(m, rng, copy, footer=False):
    text = m.body + (LIST_FOOTER if footer else "")
    cs = m.charset
    tp = {"ctype": "text/plain", "charset": "", "cte": "", "filename": "", "content_id": "", "disposition": ""}
    if m.mime == "cp1252_as_latin1":
        payload = text.encode("cp1252", "replace")
        part = f"Content-Type: text/plain; charset=iso-8859-1\nContent-Transfer-Encoding: quoted-printable\n\n" + quopri.encodestring(payload).decode("ascii")
        tp.update(charset="iso-8859-1", cte="quoted-printable", dec=payload)
    elif m.mime == "iso2022jp":
        payload = text.encode("iso2022_jp", "replace")
        part = "Content-Type: text/plain; charset=ISO-2022-JP\nContent-Transfer-Encoding: 7bit\n\n" + payload.decode("ascii")
        tp.update(charset="ISO-2022-JP", cte="7bit", dec=payload)
    elif m.mime == "koi8r":
        payload = text.encode("koi8_r", "replace")
        part = "Content-Type: text/plain; charset=koi8-r\nContent-Transfer-Encoding: 8bit\n\n" + payload.decode("latin-1")
        tp.update(charset="koi8-r", cte="8bit", dec8=payload.decode("latin-1"))
    elif m.mime == "utf7":
        payload = text.encode("utf-7")
        part = "Content-Type: text/plain; charset=utf-7\nContent-Transfer-Encoding: 7bit\n\n" + payload.decode("ascii")
        tp.update(charset="utf-7", cte="7bit", dec=payload)
    elif m.mime == "html_only":
        html = "<html><body><p>" + text.replace("&", "&amp;").replace("<", "&lt;").replace("\n", "<br>\n") + "</p></body></html>"
        part = "Content-Type: text/html; charset=utf-8\nContent-Transfer-Encoding: quoted-printable\n\n" + quopri.encodestring(html.encode()).decode("ascii")
        tp.update(ctype="text/html", charset="utf-8", cte="quoted-printable", dec=html.encode())
    else:
        enc = rng.choice(["8bit", "quoted-printable", "base64"]) if any(ord(c) > 127 for c in text) else "7bit"
        raw = text.encode("utf-8")
        if enc == "quoted-printable":
            pl = quopri.encodestring(raw).decode("ascii")
        elif enc == "base64":
            pl = b64lines(raw)
        else:
            pl = raw.decode("latin-1")
        part = f"Content-Type: text/plain; charset=utf-8\nContent-Transfer-Encoding: {enc}\n\n" + pl
        tp.update(charset="utf-8", cte=enc, **({"dec8": pl} if enc == "8bit" else {"dec": raw}))
    if not m.atts and m.mime != "nested":
        _LAST["parts"] = [dict(tp, path="1", leaf=True)]
        return part
    nodes = [{"path": "", "ctype": "multipart/mixed", "leaf": False, "missing_final_boundary": m.mime == "missing_final_boundary"}]
    b1 = f"----=_Part_{rng.getrandbits(40):010x}"
    b2 = f"----=_Alt_{rng.getrandbits(40):010x}"
    out = [f'Content-Type: multipart/mixed; boundary="{b1}"', "", "This is a multi-part message in MIME format.", f"--{b1}"]
    if m.mime == "nested":
        html = "<p>" + text.replace("\n", "<br>") + '</p><img src="cid:logo1">'
        png = tiny_png(rng, 16, 16)
        nodes += [{"path": "1", "ctype": "multipart/alternative", "leaf": False}, dict(tp, path="1.1", leaf=True),
                  {"path": "1.2", "ctype": "multipart/related", "leaf": False},
                  {"path": "1.2.1", "ctype": "text/html", "charset": "utf-8", "cte": "base64", "leaf": True, "dec": html.encode()},
                  {"path": "1.2.2", "ctype": "image/png", "cte": "base64", "content_id": "<logo1>", "leaf": True, "dec": png}]
        out += [f'Content-Type: multipart/alternative; boundary="{b2}"', "", f"--{b2}", part, f"--{b2}",
                "Content-Type: multipart/related; boundary=\"rel_" + b2[6:] + "\"", "", "--rel_" + b2[6:],
                "Content-Type: text/html; charset=utf-8", "Content-Transfer-Encoding: base64", "", b64lines(html.encode()),
                "--rel_" + b2[6:], "Content-Type: image/png", "Content-ID: <logo1>", "Content-Transfer-Encoding: base64", "",
                b64lines(png), "--rel_" + b2[6:] + "--", f"--{b2}--"]
    else:
        out.append(part)
        nodes.append(dict(tp, path="1", leaf=True))
    for k_att, (nm, data, ctype) in enumerate(m.atts):
        out.append(f"--{b1}")
        _rfc2231 = any(ord(c) > 127 for c in nm) or (len(nm) > 30 and rng.random() < 0.5)
        nodes.append({"path": str(k_att + 2), "ctype": ctype, "cte": "base64", "filename": nm, "disposition": "attachment",
                      "filename_rfc2231": _rfc2231, "leaf": True, "dec": data})
        if _rfc2231:
            q = "".join(c if (c.isalnum() and ord(c) < 128) or c in ".-_" else "".join("%%%02X" % b for b in c.encode()) for c in nm)
            chunks = [q[i:i + 28] for i in range(0, len(q), 28)]
            fn = ";\n".join(f" filename*{k}*={'UTF-8' + chr(39) * 2 if k == 0 else ''}{c}" for k, c in enumerate(chunks))
            out += [f"Content-Type: {ctype}", f"Content-Disposition: attachment;\n{fn}"]
        else:
            out += [f'Content-Type: {ctype}; name="{nm}"', f'Content-Disposition: attachment; filename="{nm}"']
        out += ["Content-Transfer-Encoding: base64", "", b64lines(data)]
    _LAST["parts"] = nodes
    if m.mime == "missing_final_boundary":
        return "\n".join(out) + "\n"
    out.append(f"--{b1}--")
    return "\n".join(out) + "\n"


_LAST = {}   # enrichment hook: what the last render() wrote (no RNG use; output unchanged)


def render(m, rng, copy, footer=False):
    global _LAST
    _LAST = {"copy": copy, "footer": footer, "parts": [], "mid": "", "date_hdr": ""}
    out = "\n".join(headers_for(m, rng, copy)) + "\n" + body_for(m, rng, copy, footer)
    _LAST["text"] = out
    return out


def from_line(m):
    d = m.date
    return f"From {m.sfrom} {DOWS[d.weekday()]} {MONS[d.month - 1]} {d.day:2d} {d:%H:%M:%S} {d.year}"


def mbox_escape(text, rd):
    out = []
    for line in text.split("\n"):
        if rd and re.match(r"^>*From ", line):
            out.append(">" + line)
        elif not rd and line.startswith("From "):
            out.append(">" + line)
        else:
            out.append(line)
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=3502)
    ap.add_argument("--out", default="samples")
    ap.add_argument("--truth", default="truth")
    ap.add_argument("--threads", type=int, default=2400)
    ap.add_argument("--bulk", default=None)
    ap.add_argument("--messages", type=int, default=75000)
    ap.add_argument("--bulk-tag", default=None, help="s8: a second, disjoint bulk batch (own seed, own ids/file names), e.g. --bulk-tag nieuw --messages 1000")
    ap.add_argument("--no-enrich", action="store_true", help="skip the 2026-12-07 enrichment outputs")
    a = ap.parse_args()
    rng = random.Random(a.seed)
    if a.bulk:
        return bulk(a, rng)
    staff, clients, partners, msgs = build_model(rng, a.threads)
    # assign messy features
    for m in msgs:
        r = rng.random()
        m.weird_date = rng.choice(["EST", "GMT+0100", "noseconds", "2digit"]) if r < 0.04 else None
        r = rng.random()
        if r < 0.02:
            m.mime = "cp1252_as_latin1"; m.body = m.body.replace("taalcafé", "‘taalcafé’ – €5")
        elif r < 0.025 and m.sender.kind == "client":
            m.mime = "koi8r"; m.body = "Здравствуйте! Спасибо за помощь с документами.\n" + ascii_fold(m.body)
        elif r < 0.03:
            m.mime = "utf7"
        elif r < 0.05:
            m.mime = "html_only"
        elif r < 0.07:
            m.mime = "nested"
        elif r < 0.08 and m.atts:
            m.mime = "missing_final_boundary"
    target = clients[0]  # Ayşe Yılmaz: subject-access request (s7) and later erasure (s9)
    holds = rng.sample([c for c in clients[1:20]], 2)
    others = [m for m in msgs if m.sender.kind == "staff" and m.client is not target and target not in m.to + m.cc and m.date.year >= 2015]
    for m in rng.sample(others, 5):
        m.bcc = [target]  # she was only Bcc'd: visible in the sender's Sent copy only
    tm = [m for m in msgs if m.client is target or target in m.to]
    for m in rng.sample(tm, min(5, len(tm))):
        m.cc = m.cc + [holds[0]]  # her mail that also concerns a person under legal hold
    # newsletter from the Japanese partner (ISO-2022-JP)
    jp = partners[4]
    for k in range(6):
        d = dt.datetime(2015 + k, 4, 1, 9, tzinfo=dt.timezone.utc)
        msgs.append(Msg(thread=f"JP{k}", mid=f"<news{k}@kyoto-friends.example.jp>", date=d, sender=jp, sfrom=jp.addrs[0], to=[staff[0]],
                        cc=[], bcc=[], subject=f"Newsletter {d.year} 春", body="京都の友の会からのお知らせです。\nSpring newsletter, see you at the festival.",
                        atts=[], casework=False, client=None, in_reply_to=None, refs=[], mime="iso2022jp", charset="iso-2022-jp", weird_date=None))
    # broken clients: one mail lists itself in References, and one thread has a reference cycle (parent refers to its reply)
    reps = [m for m in msgs if m.refs and m.date.year >= 2013]
    reps[17].refs = reps[17].refs + [reps[17].mid]
    byid = {m.mid: m for m in msgs}
    par = byid.get(reps[40].in_reply_to)
    if par is not None:
        par.refs = par.refs + [reps[40].mid]
    ref_traps = {"self_reference": reps[17].cid, "cycle": [par.cid if par else None, reps[40].cid]}
    # office copier "scan to mail": a broken client that stamps every mail with the same Message-ID
    for k in range(6):
        d = dt.datetime(2022, 3 + k, 7 + k, 8, 30 + k, tzinfo=dt.timezone.utc)
        mm = Msg(thread=f"SCAN{k}", mid="<1@localhost>", date=d, sender=staff[2], sfrom=f"scanner@{ORG}", to=[staff[1]],
                 cc=[], bcc=[], subject=f"Scan {d:%d-%m-%Y} {k + 1:03d}", body=f"Gescand document {k + 1} van het kopieerapparaat, eerste verdieping.",
                 atts=[(f"scan_{d:%Y%m%d}_{k + 1:03d}.txt", f"scan {k}".encode(), "text/plain")], casework=False, client=None,
                 in_reply_to=None, refs=[], mime=None, charset="utf-8", weird_date=None)
        mm.force_eml = True
        msgs.append(mm)
    msgs.sort(key=lambda m: m.date)
    thomas = staff[0]
    root = os.path.join(a.out, "mail_archive")
    os.makedirs(a.truth, exist_ok=True)
    copies = {m.cid: [] for m in msgs}
    copy_meta = {}   # enrichment: src -> what render() wrote for that copy
    mbox_rec = {}    # enrichment: mbox path -> (parts, crlf, rd)
    md_rec = {}      # enrichment: maildir src -> (folder, sub, flags)

    def add_copy(m, src):
        copies[m.cid].append(src)
        copy_meta[src] = dict(_LAST, cid=m.cid)

    # Thunderbird (office PC, Thomas's profile): Inbox mboxo, Sent mboxrd, Casework mboxo with CRLF
    tb = os.path.join(root, "thunderbird_oude_pc", "Mail", "Local Folders")
    os.makedirs(tb, exist_ok=True)
    inbox, sent, casework = [], [], []
    for m in msgs:
        mine_sent = m.sender is thomas or (m.sender.kind == "staff" and rng.random() < 0.15) or bool(m.bcc)
        to_info = rng.random() < 0.55
        if m.date.year >= 2014 and mine_sent:
            sent.append(m)
        elif m.date.year >= 2014 and to_info:
            (casework if m.casework and rng.random() < 0.35 else inbox).append(m)
    def enc_all(path, lst, rd, crlf=False, copy="inbox", trap=False):
        parts = []
        for i, m in enumerate(lst):
            body = render(m, rng, copy, footer=(copy == "inbox" and rng.random() < 0.3))
            esc = mbox_escape(body, rd)
            if trap:  # the old Thunderbird build did not quote these lines (mboxo ambiguity)
                esc = esc.replace("\n>From the minutes", "\nFrom the minutes")
            parts.append(from_line(m) + "\n" + esc.rstrip("\n") + "\n\n")
            add_copy(m, f"{os.path.relpath(path, root)}#{i + 1}")
        mbox_rec[os.path.relpath(path, root)] = (list(parts), crlf, rd)
        data = "".join(parts)
        if crlf:
            data = data.replace("\n", "\r\n")
        with open(path, "wb") as fh:
            fh.write(data.encode("latin-1", "replace") if all(ord(c) < 256 for c in data) else data.encode("utf-8"))
    for i, m in enumerate(inbox):
        if i % 97 == 5 and m.mime in (None, "nested") and not m.atts:
            m.body += "\n\nFrom the minutes of the last meeting: the office moves in May."
            m.mime = None
    enc_all(os.path.join(tb, "Inbox"), inbox, rd=False, trap=True)
    enc_all(os.path.join(tb, "Sent"), sent, rd=True, copy="sent")
    enc_all(os.path.join(tb, "Casework"), casework, rd=False, crlf=True)
    for f in ("Inbox", "Sent", "Casework"):
        with open(os.path.join(tb, f + ".msf"), "w") as fh:
            fh.write("// <!-- <mdb:mork:z v=\"1.4\"/> -->\n< <(a=c)> // (f=iso-8859-1)\n")
    # Maildir from the old hosting server: info@ mailbox 2011-2016
    md = os.path.join(root, "usb_oude_server", "Maildir")
    folders = {"": [], ".Sent": [], ".Casework": [], ".Archief.2012": []}
    for m in msgs:
        if m.date.year <= 2016 and rng.random() < 0.5:
            fol = ".Sent" if m.sender.kind == "staff" and rng.random() < 0.3 else (".Casework" if m.casework and rng.random() < .4 else
                                                                                    (".Archief.2012" if m.date.year == 2012 else ""))
            folders[fol].append(m)
    for fol, lst in folders.items():
        for sub in ("cur", "new", "tmp"):
            os.makedirs(os.path.join(md, fol, sub) if fol else os.path.join(md, sub), exist_ok=True)
        for i, m in enumerate(lst):
            flags = rng.choice(["S", "RS", "FS", "S", ""])
            sub = "new" if not flags and rng.random() < .3 else "cur"
            nm = f"{int(m.date.timestamp())}.M{rng.randint(100000, 999999)}P{rng.randint(1000, 9999)}.mail.onderdak,S={rng.randint(900, 9000)}" + (f":2,{flags}" if sub == "cur" else "")
            p = os.path.join(md, fol, sub, nm) if fol else os.path.join(md, sub, nm)
            body = render(m, rng, "sent" if fol == ".Sent" else "inbox")
            with open(p, "wb") as fh:
                fh.write(body.encode("latin-1", "replace") if all(ord(c) < 256 for c in body) else body.encode("utf-8"))
            add_copy(m, os.path.relpath(p, root))
            md_rec[os.path.relpath(p, root)] = (fol, sub, flags)
    # Apple Mail packages from a board member (2017-2020)
    ap_dir = os.path.join(root, "apple_mail_bestuur")
    for name, yr in (("Bestuur.mbox", (2017, 2020)), ("Fondsen 2019.mbox", (2019, 2019))):
        lst = [m for m in msgs if yr[0] <= m.date.year <= yr[1] and rng.random() < 0.2]
        d = os.path.join(ap_dir, name)
        os.makedirs(d, exist_ok=True)
        enc_all(os.path.join(d, "mbox"), lst, rd=False)
        with open(os.path.join(d, "table_of_contents"), "wb") as fh:
            fh.write(b"\x00\x00\x00\x01" + rng.randbytes(64))
    # truncated mbox (copy interrupted)
    lst = [m for m in msgs if m.date.year == 2018 and rng.random() < 0.3]
    p = os.path.join(root, "losse_bestanden", "kopie_inbox_2018.mbox")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    enc_all(p, lst, rd=False)
    with open(p, "rb") as fh:
        data = fh.read()
    with open(p, "wb") as fh:
        last = data.rfind(b"\nFrom ") + 1
        cut = max(len(data) - 900, last + (len(data) - last) // 2)  # always inside the last message, never before it
        fh.write(data[:cut])
    trunc_last = lst[-1].cid
    # Outlook EML folders (Anneke's time, 2021-2026): CRLF, 30 % without Message-ID, mass mailing
    anneke = staff[1]
    eml = os.path.join(root, "outlook_export_anneke")
    eml_list = [m for m in msgs if getattr(m, "force_eml", False) or (m.date.year >= 2021 and rng.random() < 0.5)]
    for m in [m for m in eml_list if m.sender.kind == "staff"][5:8]:
        m.atts = m.atts + [("winmail.dat", b"\x78\x9f\x3e\x22" + rng.randbytes(300), "application/ms-tnef")]
    for i, m in enumerate(eml_list):
        if rng.random() < 0.3 and not getattr(m, "force_eml", False):
            m.no_mid = True
        fol = "Postvak IN" if getattr(m, "force_eml", False) else rng.choice(["Postvak IN", "Verzonden items", "Casework\\Huisvesting", "Casework\\Inburgering"]).replace("\\", os.sep)
        os.makedirs(os.path.join(eml, fol), exist_ok=True)
        safe_subj = re.sub(r'[\\/:*?"<>|]', "_", m.subject)[:60] or "(geen onderwerp)"
        p = os.path.join(eml, fol, f"{safe_subj} ({i}).eml")
        body = render(m, rng, "eml" if "Verzonden" in fol else "eml_in").replace("\n", "\r\n")
        with open(p, "wb") as fh:
            fh.write(body.encode("utf-8"))
        add_copy(m, os.path.relpath(p, root))
    # mass mailing: 400 individual copies sharing one Message-ID (mail-merge tool), different To and footer
    os.makedirs(os.path.join(eml, "Verzonden items", "Nieuwsbrief december 2023"), exist_ok=True)
    mass_mid = "<nieuwsbrief-2023-12@onderdak.example.org>"
    mass = []
    for k in range(400):
        fn, sn = rng.choice(CLIENTS + STAFF)
        to = f"{ascii_fold(fn).lower()}.{ascii_fold(sn).lower().replace(' ', '')}{k}@example.com"
        txt = (f"Date: Fri, 15 Dec 2023 10:{k // 60:02d}:{k % 60:02d} +0100\r\nFrom: Stichting Onderdak <nieuwsbrief@{ORG}>\r\nTo: {to}\r\n"
               f"Subject: Nieuwsbrief december 2023\r\nMessage-ID: {mass_mid}\r\nMIME-Version: 1.0\r\nContent-Type: text/plain; charset=utf-8\r\n\r\n"
               f"Beste {fn},\r\n\r\nFijne feestdagen van iedereen bij Onderdak. De kerstpakketten worden op 20 december uitgedeeld.\r\n\r\n"
               f"Uitschrijven: https://{ORG}/uitschrijven?id={k:04d}\r\n")
        with open(os.path.join(eml, "Verzonden items", "Nieuwsbrief december 2023", f"Nieuwsbrief december 2023 ({k}).eml"), "wb") as fh:
            fh.write(txt.encode())
        mass.append({"to": to, "file": f"outlook_export_anneke/Verzonden items/Nieuwsbrief december 2023/Nieuwsbrief december 2023 ({k}).eml"})
    # ------------------------------------------------------------- policy, hold list, erasure target
    pol = os.path.join(root, "beleid")
    os.makedirs(pol, exist_ok=True)
    with open(os.path.join(pol, "bewaarbeleid_2027.txt"), "w", encoding="utf-8") as fh:
        fh.write("# Bewaarbeleid (bestuursbesluit 12-01-2027)\n# map/label ; bewaartermijn\ncasework ; 7 jaar na laatste bericht in de conversatie\n"
                 "nieuwsbrieven ; 2 jaar\nbestuur ; permanent\n# peildatum voor de eerste opschoning: 2027-02-01\n")
    with open(os.path.join(pol, "juridische_bewaarplicht.txt"), "w", encoding="utf-8") as fh:
        fh.write("# Legal hold: niets verwijderen over deze personen (lopende procedure)\n" + "\n".join(f"{p.name} <{p.addrs[0]}>" for p in holds) + "\n")
    with open(os.path.join(pol, "verzoek_inzage_2026-11.txt"), "w", encoding="utf-8") as fh:
        fh.write(f"Inzageverzoek (AVG art. 15) ontvangen 03-11-2026\nNaam: {target.name}\nAdressen die zij gebruikt(e): {', '.join(target.addrs)}\n"
                 "Ook bekend als: Ayse Yilmaz (zonder accenten in oude systemen)\n")
    # ------------------------------------------------------------- truth
    def tx(m):
        return {"cid": m.cid, "thread": m.thread, "message_id": (m.mid or "").lower(), "no_message_id_in_eml_copy": int(getattr(m, "no_mid", False)),
                "date_utc": m.date.strftime("%Y-%m-%dT%H:%M:%SZ"), "from": m.sfrom, "from_name": m.sender.name,
                "to": ";".join(p.addrs[0] for p in m.to), "cc": ";".join(p.addrs[0] for p in m.cc), "bcc": ";".join(p.addrs[0] for p in m.bcc),
                "subject": m.subject, "body_sha256": hashlib.sha256(m.body.encode()).hexdigest(),
                "attachments": ";".join(f"{n}:{hashlib.sha256(d).hexdigest()[:16]}" for n, d, _ in m.atts),
                "mime_quirk": m.mime or "", "date_quirk": m.weird_date or "", "casework": int(m.casework),
                "client": m.client.name if m.client else "", "copies": "|".join(copies[m.cid]), "n_copies": len(copies[m.cid])}
    rows = [tx(m) for m in msgs if copies[m.cid]]
    with open(os.path.join(a.truth, "messages.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, list(rows[0])); w.writeheader(); w.writerows(rows)
    # people involved: SAR set for the target and the erasure set; holds
    def involves(m, p):
        addrs = set(p.addrs)
        return (m.sfrom in addrs or any(set(x.addrs) & addrs for x in m.to + m.cc + m.bcc)
                or ascii_fold(p.name).lower() in ascii_fold(m.body + " " + m.subject).lower())
    sar = [m.cid for m in msgs if copies[m.cid] and involves(m, target)]
    sar_bcc_only = [m.cid for m in msgs if copies[m.cid] and any(set(x.addrs) & set(target.addrs) for x in m.bcc)
                    and not any(set(x.addrs) & set(target.addrs) for x in m.to + m.cc) and m.sfrom not in target.addrs]
    cutoff = dt.datetime(2020, 2, 1, tzinfo=dt.timezone.utc)
    last_in_thread = {}
    for m in msgs:
        last_in_thread[m.thread] = max(last_in_thread.get(m.thread, m.date), m.date)
    held = {m.cid for m in msgs for p in holds if involves(m, p)}
    retention_delete = [m.cid for m in msgs if copies[m.cid] and m.casework and last_in_thread[m.thread] < cutoff and m.cid not in held]
    # 15 search queries with truth sets (reference semantics stated)
    def norm(s):
        return ascii_fold(s).lower()
    def words(m):
        return set(re.findall(r"\w+", norm(m.subject + " " + m.body + " " + " ".join(n for n, _, _ in m.atts))))
    queries = []
    qs = [("huurtoeslag", lambda m: "huurtoeslag" in words(m)),
          ('"IND-afspraak"', lambda m: "ind-afspraak" in norm(m.subject + " " + m.body)),
          ("from:" + target.addrs[0], lambda m: m.sfrom == target.addrs[0]),
          ("Ayse", lambda m: "ayse" in words(m) or any(p is target for p in [m.sender] + m.to + m.cc)),
          ("has:attachment tolk", lambda m: bool(m.atts) and "tolk" in words(m)),
          ("after:2020-01-01 before:2021-01-01 inburgering", lambda m: dt.datetime(2020, 1, 1, tzinfo=dt.timezone.utc) <= m.date < dt.datetime(2021, 1, 1, tzinfo=dt.timezone.utc) and "inburgering" in words(m)),
          ("taalcafe OR taalcafé", lambda m: "taalcafe" in words(m)),
          ("kinderopvang NOT afspraak", lambda m: "kinderopvang" in words(m) and "afspraak" not in words(m)),
          ("to:wijkteam-zuid@utrecht.example.org", lambda m: any("wijkteam-zuid@utrecht.example.org" in x.addrs for x in m.to + m.cc)),
          ("Öztürk", lambda m: "ozturk" in words(m) or any(p.sn == "Öztürk" for p in [m.sender] + m.to + m.cc)),
          ("schuldhulp has:attachment", lambda m: bool(m.atts) and "schuldhulp" in words(m)),
          ("Aanvraag", lambda m: "aanvraag" in words(m)),
          ("cc:" + staff[2].addrs[0], lambda m: any(p is staff[2] for p in m.cc)),
          ('"vrijdag dicht"', lambda m: "vrijdag dicht" in norm(m.body)),
          ("zorgverzekering after:2023-06-01", lambda m: m.date >= dt.datetime(2023, 6, 1, tzinfo=dt.timezone.utc) and "zorgverzekering" in words(m))]
    for q, f in qs:
        queries.append({"query": q, "hits": sorted(m.cid for m in msgs if copies[m.cid] and f(m))})
    json.dump({"note": "cid = canonical message; copies list every source file/offset; date_utc from the model (EST=-0500, GMT+0100=+0100, 2-digit years 20xx)",
               "dedupe_expect": {"canonical_messages": len(rows), "raw_copies_excluding_mass_mail": sum(r["n_copies"] for r in rows),
                                 "colliding_message_id": {"id": "<1@localhost>", "distinct_messages": 6, "note": "copier scan-to-mail stamps every mail with the same id; not duplicates"},
                                 "mass_mailing_shared_message_id": mass_mid, "mass_mailing_copies_are_distinct_messages": 400,
                                 "reference_traps": ref_traps,
                                 "attachment_parts": sum(len(m.atts) for m in msgs if copies[m.cid]),
                                 "attachment_unique_files": len({hashlib.sha256(d).hexdigest() for m in msgs if copies[m.cid] for _, d, _ in m.atts}),
                                 "truncated_mbox_last_message": trunc_last, "jwz_threads": len({m.thread for m in msgs if copies[m.cid]})},
               "mbox_from_line_trap": "Inbox has unescaped body lines 'From the minutes ...' after a blank line: not separators",
               "search_semantics": "words folded (NFD, marks removed, ı->i), case-insensitive, subject+body+attachment names; from:/to:/cc: by address",
               "searches": queries, "sar_target": {"name": target.name, "addresses": target.addrs, "messages": sar, "bcc_only": sar_bcc_only},
               "legal_hold_people": [p.name for p in holds], "retention_cutoff": "2020-02-01 (7 years before 2027-02-01, last message in thread)",
               "retention_delete": retention_delete, "erasure_target": target.name,
               "erasure_blocked_by_hold": [cid for cid in sar if cid in held]},
              open(os.path.join(a.truth, "truth.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    with open(os.path.join(a.truth, "mass_mailing.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, ["to", "file"]); w.writeheader(); w.writerows(mass)
    print("messages", len(rows), "copies", sum(r["n_copies"] for r in rows), "SAR", len(sar), "retention", len(retention_delete))
    if not a.no_enrich:
        enrich(a, locals())


def bulk(a, rng):
    """s8 scale archive: plain mbox files of a.messages messages (~6 KB average), written to a.bulk, not stored.
    --bulk-tag T: a second, disjoint batch (e.g. the s8 "1,000 new messages"): own RNG seed, ids <bulk-T…>, files T_NNN.mbox."""
    os.makedirs(a.bulk, exist_ok=True)
    tag = a.bulk_tag
    if tag:
        rng = random.Random(a.seed * 100003 + zlib.crc32(tag.encode()))
    staff, clients, partners, msgs = build_model(rng, 200)
    per_file = 25000
    n = 0
    k = 0
    while n < a.messages:
        with open(os.path.join(a.bulk, f"{tag}_{k:03d}.mbox" if tag else f"archief_{k:03d}.mbox"), "wb") as fh:
            for i in range(min(per_file, a.messages - n)):
                m = rng.choice(msgs)
                m2 = Msg(**{**m.__dict__})
                m2.mid = f"<bulk-{tag}{n}.{rng.getrandbits(32):08x}@onderdak.example.org>" if tag else f"<bulk{n}.{rng.getrandbits(32):08x}@onderdak.example.org>"
                m2.date = m.date + dt.timedelta(minutes=rng.randint(-50000, 50000))
                m2.body = m.body + "\n" + " ".join(rng.choice(SENT_NL).format(n="", t=rng.choice(TOPICS_NL)) for _ in range(rng.randint(5, 60)))
                m2.atts = m.atts if rng.random() < 0.15 else []
                txt = from_line(m2) + "\n" + mbox_escape(render(m2, rng, "inbox"), False).rstrip("\n") + "\n\n"
                fh.write(txt.encode("utf-8", "replace"))
                n += 1
        k += 1
    print("bulk messages", n, "files", k)


# ===================================================================================== enrichment 2026-12-07
# Additive only: runs after every original output is written, with its own RNGs (ENRICH_SEED + n). The original
# stream is never consumed here, so the original samples/ and truth/ files stay byte-identical.
ENRICH_SEED = 1207_3502


def _fold(s):
    return ascii_fold(s).lower()


def _label(src):
    """Folder label per copy (stated mapping; Dutch Outlook names map onto the existing Inbox/Sent labels)."""
    p = src.split("#")[0].replace(os.sep, "/")
    if p.startswith("thunderbird_oude_pc/"):
        return p.rsplit("/", 1)[1]
    if p.startswith("usb_oude_server/Maildir/"):
        top = p[len("usb_oude_server/Maildir/"):].split("/")[0]
        return {"cur": "Inbox", "new": "Inbox", "tmp": "Inbox", ".Sent": "Sent", ".Casework": "Casework", ".Archief.2012": "Archief/2012"}[top]
    if p.startswith("apple_mail_bestuur/"):
        return p.split("/")[1][:-len(".mbox")]
    if p.startswith("losse_bestanden/"):
        return p.rsplit("/", 1)[1].rsplit(".", 1)[0]
    if p.startswith("outlook_export_anneke/"):
        d = p[len("outlook_export_anneke/"):].rsplit("/", 1)[0]
        for nl, en in (("Postvak IN", "Inbox"), ("Verzonden items", "Sent")):
            if d == nl or d.startswith(nl + "/"):
                d = en + d[len(nl):]
        return d
    raise ValueError(src)


def _source(src):
    """Source unit for the per-source summaries: one mbox file, one Maildir folder, one Outlook folder."""
    p = src.split("#")[0].replace(os.sep, "/")
    if p.startswith("usb_oude_server/Maildir/"):
        top = p[len("usb_oude_server/Maildir/"):].split("/")[0]
        return "usb_oude_server/Maildir" + ("" if top in ("cur", "new") else "/" + top)
    if p.startswith("outlook_export_anneke/"):
        return p.rsplit("/", 1)[0]
    return p


def _kind(src):
    p = src.replace(os.sep, "/")
    return "mbox" if "#" in p else ("maildir" if p.startswith("usb_oude_server/") else "eml")


def _hdr_utc(m, copy):
    """UTC instant of the Date header actually written for this copy (noseconds headers lose the seconds)."""
    w = m.weird_date if copy != "eml" else "outlook"
    d = m.date.replace(microsecond=0)  # model times carry microseconds; headers never do
    return d.replace(second=0) if w == "noseconds" else d


def _parse_hdr_date(s):
    """Independent cross-check parser for the written Date header (stdlib email.utils)."""
    import email.utils
    s2 = re.sub(r"GMT([+-]\d{4})", r"\1", s)
    t = email.utils.parsedate_tz(s2)
    return dt.datetime(*t[:6], tzinfo=dt.timezone.utc) - dt.timedelta(seconds=t[9] or 0)


def _iso(d):
    return d.strftime("%Y-%m-%dT%H:%M:%SZ")


def _sha(b):
    return hashlib.sha256(b).hexdigest()


def _mbox_unquote(b, rd):
    return re.sub(rb"(?m)^>(>*From )", rb"\1", b) if rd else re.sub(rb"(?m)^>From ", b"From ", b)


def _write_csv(path, rows, fields):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def _ole_blob(rng, n):
    # compound-file (OLE2) signature + a plausible header start, then random bytes: not a mail
    return bytes.fromhex("D0CF11E0A1B11AE1") + b"\x00" * 16 + b"\x3e\x00\x03\x00\xfe\xff\x09\x00" + rng.randbytes(n)


def enrich(a, L):
    msgs, copies, copy_meta, mbox_rec, md_rec = L["msgs"], L["copies"], L["copy_meta"], L["mbox_rec"], L["md_rec"]
    staff, clients, partners, holds, target = L["staff"], L["clients"], L["partners"], L["holds"], L["target"]
    root, truth_dir, mass = L["root"], a.truth, L["mass"]
    involves, words, norm, held = L["involves"], L["words"], L["norm"], L["held"]
    sar, retention_delete, trunc_last, last_in_thread = L["sar"], L["retention_delete"], L["trunc_last"], L["last_in_thread"]
    by_cid = {m.cid: m for m in msgs}
    E = {"note": "Enrichment 2026-12-07 truth (generator gen/mailgen.py enrich(); own seeds). Dates are UTC unless a key says "
                 "otherwise. 'older sources' = Thunderbird + Maildir + Apple Mail + losse_bestanden (5,074 copies). Labels follow "
                 "the stated mapping in label_mapping. cid = model message id as in messages.csv."}
    E["label_mapping"] = {"thunderbird Inbox / Maildir cur+new / Outlook 'Postvak IN'": "Inbox",
                          "thunderbird Sent / Maildir .Sent / Outlook 'Verzonden items'": "Sent",
                          "thunderbird Casework / Maildir .Casework": "Casework", "Maildir .Archief.2012": "Archief/2012",
                          "Outlook Casework\\Huisvesting, Casework\\Inburgering": "Casework/Huisvesting, Casework/Inburgering (own labels)",
                          "Outlook Verzonden items\\Nieuwsbrief december 2023": "Sent/Nieuwsbrief december 2023",
                          "apple_mail_bestuur/<X>.mbox": "<X>", "losse_bestanden/kopie_inbox_2018.mbox": "kopie_inbox_2018"}
    ex_root = os.path.join(a.out, "extra")

    # ------------------------------------------------------------------ per-copy raw bytes, ids, dates, parts
    file_bytes = {}

    def fbytes(rel):
        if rel not in file_bytes:
            with open(os.path.join(root, rel), "rb") as fh:
                file_bytes[rel] = fh.read()
        return file_bytes[rel]

    raw = {}
    raw_check_fail = []
    for rel, (parts, crlf, rd) in mbox_rec.items():
        data = "".join(parts)
        enc = "latin-1" if all(ord(c) < 256 for c in data) else "utf-8"
        fb = fbytes(rel)
        off = 0
        for i, prt in enumerate(parts):
            seg = (prt.replace("\n", "\r\n") if crlf else prt).encode(enc, "replace")
            nl = b"\r\n" if crlf else b"\n"
            actual = fb[off:off + len(seg)]
            src = f"{rel}#{i + 1}"
            body = actual[actual.index(nl) + len(nl):]
            if actual == seg:
                body = body[:-len(nl)]  # drop the blank separator line
            else:
                assert rel.endswith("kopie_inbox_2018.mbox") and i == len(parts) - 1, (rel, i)
            r = _mbox_unquote(body, rd)
            exp = copy_meta[src]["text"].rstrip("\n") + "\n"
            exp_b = (exp.replace("\n", "\r\n") if crlf else exp).encode(enc, "replace")
            if actual == seg and r != exp_b:
                raw_check_fail.append(src)
            raw[src] = (r, enc)
            off += len(seg)
        assert off >= len(fb) and fb == ("".join(p.replace("\n", "\r\n") if crlf else p for p in parts).encode(enc, "replace"))[:len(fb)], rel
    for src, cm in copy_meta.items():
        if "#" not in src:
            b = fbytes(src)
            if _kind(src) == "eml":
                enc = "utf-8"
                assert b == cm["text"].replace("\n", "\r\n").encode("utf-8"), src
            else:
                enc = "latin-1" if all(ord(c) < 256 for c in cm["text"]) else "utf-8"
                assert b == cm["text"].encode(enc, "replace"), src
            raw[src] = (b, enc)
    assert not raw_check_fail, raw_check_fail[:5]

    import email, email.policy
    copy_rows, part_rows, parse_mismatch = [], [], []
    hdr_utc = {}
    for m in msgs:
        for src in copies[m.cid]:
            cm = copy_meta[src]
            rb, enc = raw[src]
            hu = _hdr_utc(m, cm["copy"])
            assert _parse_hdr_date(cm["date_hdr"]) == hu, (src, cm["date_hdr"])
            hdr_utc[src] = hu
            fol, sub, flags = md_rec.get(src, ("", "", ""))
            leaves, leaf_rows = [], []
            dbl = False
            for nd in cm["parts"]:
                dec = nd.get("dec")
                if "dec8" in nd:
                    dec = nd["dec8"].encode(enc)
                    if enc == "utf-8" and any(ord(c) > 127 for c in nd["dec8"]):
                        dbl = True
                row = {"src": src, "cid": m.cid, "path": nd["path"], "leaf_no": "", "content_type": nd["ctype"],
                       "charset": nd.get("charset", ""), "transfer_encoding": nd.get("cte", ""), "disposition": nd.get("disposition", ""),
                       "filename": nd.get("filename", ""), "filename_rfc2231": int(bool(nd.get("filename_rfc2231"))),
                       "content_id": nd.get("content_id", ""), "decoded_size": "", "decoded_sha256": "", "stored_size": "", "stored_sha256": "",
                       "missing_final_boundary": int(bool(nd.get("missing_final_boundary"))),
                       "eml_8bit_double_encoded": int(enc == "utf-8" and "dec8" in nd and any(ord(c) > 127 for c in nd["dec8"]))}
                if nd["leaf"]:
                    leaves.append(dec)
                    row.update(leaf_no=len(leaves), decoded_size=len(dec), decoded_sha256=_sha(dec))
                    leaf_rows.append(row)
                part_rows.append(row)
            # independent cross-check with the stdlib parser
            pm = email.message_from_bytes(rb, policy=email.policy.compat32)
            got = [p.get_payload(decode=True) or b"" for p in pm.walk() if not p.is_multipart()]
            nz = lambda b, ct: b.replace(b"\r\n", b"\n").rstrip(b"\n") if ct.startswith("text/") else b
            if len(got) != len(leaves) or any(nz(g, r["content_type"]) != nz(l, r["content_type"]) for g, l, r in zip(got, leaves, leaf_rows)):
                parse_mismatch.append((src, "truncated copy" if m.cid == trunc_last and src.startswith("losse") else (m.mime or "")))
            for g, r in zip(got if len(got) == len(leaves) else [], leaf_rows):
                r["stored_size"], r["stored_sha256"] = len(g), _sha(g)
            copy_rows.append({"src": src, "source": _source(src), "kind": _kind(src), "label": _label(src), "cid": m.cid,
                              "message_id_written": cm["mid"], "date_header": cm["date_hdr"], "date_header_utc": _iso(hu),
                              "has_bcc_header": int(bool(m.bcc) and cm["copy"] in ("sent", "eml")),
                              "has_received": int(cm["copy"] in ("inbox", "eml_in")), "list_footer": int(bool(cm["footer"])),
                              "maildir_subdir": sub, "maildir_flags": flags if sub == "cur" else "",
                              "unread": int(sub != "" and "S" not in flags) if sub else "",
                              "raw_size": len(rb), "raw_sha256": _sha(rb), "truncated": int(src.endswith("kopie_inbox_2018.mbox#%d" % len(mbox_rec["losse_bestanden/kopie_inbox_2018.mbox"][0])) and m.cid == trunc_last),
                              "eml_8bit_double_encoded": int(dbl)})
    # newsletter copies (written outside render())
    for k, mm in enumerate(mass):
        rel = mm["file"]
        b = fbytes(rel)
        hb, _, bb = b.partition(b"\r\n\r\n")
        copy_rows.append({"src": rel, "source": _source(rel), "kind": "eml", "label": _label(rel), "cid": f"NEWS{k:03d}",
                          "message_id_written": "<nieuwsbrief-2023-12@onderdak.example.org>", "date_header": f"Fri, 15 Dec 2023 10:{k // 60:02d}:{k % 60:02d} +0100",
                          "date_header_utc": f"2023-12-15T09:{k // 60:02d}:{k % 60:02d}Z", "has_bcc_header": 0, "has_received": 0, "list_footer": 0,
                          "maildir_subdir": "", "maildir_flags": "", "unread": "", "raw_size": len(b), "raw_sha256": _sha(b), "truncated": 0,
                          "eml_8bit_double_encoded": 0})
        part_rows.append({"src": rel, "cid": f"NEWS{k:03d}", "path": "1", "leaf_no": 1, "content_type": "text/plain", "charset": "utf-8",
                          "transfer_encoding": "", "disposition": "", "filename": "", "filename_rfc2231": 0, "content_id": "",
                          "decoded_size": len(bb), "decoded_sha256": _sha(bb), "stored_size": len(bb), "stored_sha256": _sha(bb),
                          "missing_final_boundary": 0, "eml_8bit_double_encoded": 0})
    assert sum(r["truncated"] for r in copy_rows) == 1
    _write_csv(os.path.join(truth_dir, "copies.csv"), copy_rows, list(copy_rows[0]))
    _write_csv(os.path.join(truth_dir, "parts.csv"), part_rows, list(part_rows[0]))
    E["copies_csv"] = {"rows": len(copy_rows), "note": "one row per raw copy (6,237 + 400 newsletter). raw_sha256 = stored raw "
                       "message: Maildir/EML file bytes; mbox = bytes after the From_ line up to (not incl.) the blank separator line, "
                       "From-unquoted per dialect (mboxrd: one '>' off '^>+From '; mboxo: '^>From ' -> 'From '), CRLF kept for the CRLF "
                       "mbox; truncated copy = bytes present. message_id_written = as in the file (5 % upper-cased; blank = no header).",
                       "stdlib_parser_crosscheck_mismatches": len(parse_mismatch),
                       "stdlib_parser_mismatch_by_quirk": dict(sorted(collections.Counter(q for _, q in parse_mismatch).items()))}
    E["parts_csv"] = {"rows": len(part_rows), "note": "per copy, the MIME tree in file order. path: '' = multipart root, '1' = the "
                      "single body of a non-multipart mail, else IMAP-style section numbers. leaf_no = 1-based order of leaf parts "
                      "(for 'show --part N'). decoded_* = the generator's payload after transfer decoding, before charset decoding (LF line ends, no "
                      "trailing newline added by the mbox writer); stored_* = the same part as the stdlib parser decodes it from the stored "
                      "raw copy (CRLF in the CRLF mbox and in .eml, mbox-added final newline): text parts match decoded_* after CRLF->LF and "
                      "stripping trailing newlines; binary parts match exactly. inline cid images "
                      "(content_id set, no disposition) are not attachments (s3 rule)."}

    older = lambda s: _kind(s) != "eml"
    cids_older = [m.cid for m in msgs if any(older(s) for s in copies[m.cid])]
    cids_all = [m.cid for m in msgs if copies[m.cid]]

    # ================================================================== S1
    rng1 = random.Random(ENRICH_SEED + 1)
    s1_sources = ["thunderbird_oude_pc/Mail/Local Folders/Inbox", "thunderbird_oude_pc/Mail/Local Folders/Sent",
                  "thunderbird_oude_pc/Mail/Local Folders/Casework", "usb_oude_server/Maildir", "usb_oude_server/Maildir/.Sent",
                  "usb_oude_server/Maildir/.Casework", "usb_oude_server/Maildir/.Archief.2012"]
    all_sources = s1_sources + ["apple_mail_bestuur/Bestuur.mbox/mbox", "apple_mail_bestuur/Fondsen 2019.mbox/mbox",
                                "losse_bestanden/kopie_inbox_2018.mbox"]
    per_src = {}
    for r in copy_rows:
        if r["source"] in all_sources:
            d = per_src.setdefault(r["source"], {"messages": 0, "oldest_utc": "9999", "newest_utc": "0000"})
            d["messages"] += 1
            d["oldest_utc"] = min(d["oldest_utc"], r["date_header_utc"])
            d["newest_utc"] = max(d["newest_utc"], r["date_header_utc"])
    flags = {}
    for src, (fol, sub, fl) in md_rec.items():
        f = flags.setdefault(_source(src), {"messages": 0, "S": 0, "R": 0, "F": 0, "T": 0, "in_new": 0, "unread": 0})
        f["messages"] += 1
        for c in "SRFT":
            f[c] += c in fl and sub == "cur"
        f["in_new"] += sub == "new"
        f["unread"] += "S" not in fl or sub == "new"
    # planted tmp/ files (half-delivered mail): must not be listed
    tmp_files = []
    for fol, n in (("", 2), (".Casework", 1)):
        for j in range(n):
            m = rng1.choice([m for m in msgs if copies[m.cid] and m.date.year == 2016])
            txt = render(m, rng1, "inbox")
            cut = txt[: len(txt) // 3]
            nm = f"{int(m.date.timestamp()) + 3600 * 24 * 200}.M{rng1.randint(100000, 999999)}P{rng1.randint(1000, 9999)}.mail.onderdak"
            p = os.path.join(root, "usb_oude_server", "Maildir", fol, "tmp", nm) if fol else os.path.join(root, "usb_oude_server", "Maildir", "tmp", nm)
            with open(p, "wb") as fh:
                fh.write(cut.encode("latin-1", "replace"))
            tmp_files.append(os.path.relpath(p, root).replace(os.sep, "/"))
    def year_set(lo, hi):
        return sorted((r["source"], r["src"], r["cid"]) for r in copy_rows if r["source"] in s1_sources and lo <= r["date_header_utc"] <= hi)
    y_utc = year_set("2015-01-01T00:00:00Z", "2015-12-31T23:59:59Z")
    # Europe/Amsterdam calendar year 2015 = [2014-12-31T23:00Z, 2015-12-31T23:00Z)  (CET, no DST at either end)
    y_ams = year_set("2014-12-31T23:00:00Z", "2015-12-31T22:59:59Z")
    _write_csv(os.path.join(truth_dir, "s1_list_2015.csv"),
               [{"zone": "UTC", "source": s, "src": c, "cid": i} for s, c, i in y_utc] + [{"zone": "Europe/Amsterdam", "source": s, "src": c, "cid": i} for s, c, i in y_ams],
               ["zone", "source", "src", "cid"])
    inbox_rel = "thunderbird_oude_pc/Mail/Local Folders/Inbox"
    trap_lines = fbytes(inbox_rel).count(b"\nFrom the minutes")
    s1 = {"per_source": {s: per_src[s] for s in s1_sources}, "total_messages": sum(per_src[s]["messages"] for s in s1_sources),
          "maildir_flags": flags, "maildir_flags_note": "flags from the ':2,' info of cur/ names; new/ files have no info and count as unread; "
                                                         "no mail carries T (trashed) - T count 0 is the truth",
          "maildir_tmp_files_not_listed": tmp_files,
          "inbox_unquoted_from_lines": trap_lines,
          "list_since_2015_until_2015": {"UTC": len(y_utc), "Europe/Amsterdam": len(y_ams), "csv": "s1_list_2015.csv",
                                         "rule": "header Date as UTC instant; both ends inclusive (whole day of --until)"},
          "dates_note": "date_header_utc in copies.csv is what the header says (minute-only headers have :00 seconds); messages.csv "
                        "date_utc is the model time"}
    # dialects (as written; content evidence counted)
    dial = {}
    for rel, (parts, crlf, rd) in mbox_rec.items():
        fb = fbytes(rel)
        dial[rel] = {"dialect": "mboxrd" if rd else "mboxo", "line_ending": "CRLF" if crlf else "LF",
                     "lines_^>From": len(re.findall(rb"(?m)^>From ", fb)), "lines_^>>From": len(re.findall(rb"(?m)^>>+From ", fb)),
                     "has_content_length": int(b"\nContent-Length:" in fb)}
    # stretch: mboxcl2 copy of Sent (Content-Length, 2 off by a few bytes) + a small mboxrd quoting sample
    os.makedirs(os.path.join(ex_root, "s1_stretch"), exist_ok=True)
    sent_rel = "thunderbird_oude_pc/Mail/Local Folders/Sent"
    sparts, _, _ = mbox_rec[sent_rel]
    n_sent = len(sparts)
    bad = {137: +6, 702: -4}
    out, cl_off = [], []
    for i in range(n_sent):
        src = f"{sent_rel}#{i + 1}"
        rb, enc = raw[src]
        hb, sep, bb = rb.partition(b"\n\n")
        n = len(bb) + bad.get(i, 0)
        fl = from_line(by_cid[copy_meta[src]["cid"]]).encode()
        out.append(fl + b"\n" + hb + b"\nContent-Length: " + str(n).encode() + b"\n\n" + bb + b"\n")
        if i in bad:
            cl_off.append({"index": i + 1, "cid": copy_meta[src]["cid"], "content_length_header": n, "actual_body_bytes": len(bb)})
    with open(os.path.join(ex_root, "s1_stretch", "sent_cl2.mbox"), "wb") as fh:
        fh.write(b"".join(out))
    dial["../extra/s1_stretch/sent_cl2.mbox"] = {"dialect": "mboxcl2", "line_ending": "LF", "messages": n_sent,
                                                 "content_length_wrong": cl_off, "note": "bodies unquoted (cl2); same raw messages and body shas as Sent"}
    rq = []
    rq_truth = []
    for k, (subj, body) in enumerate([
            ("Notulen voorjaarsvergadering", "Hierbij de notulen.\n\nFrom the minutes: the office moves in May.\n>From an older mail, quoted once.\n>>From a mail quoted twice.\nGroet,\nThomas\n"),
            ("Doorgestuurd overleg", "Zie onder.\n>>>From three levels deep.\nFrom here on we use the new form.\n"),
            ("Geen bijzonderheden", "Alleen tekst, geen From-regels.\n")]):
        d = dt.datetime(2019, 5, 6 + k, 9, 15, tzinfo=dt.timezone.utc)
        hdr = (f"Date: {fmt_date(d, rng1)}\nFrom: Thomas Bakker <thomas.bakker@{ORG}>\nTo: info@{ORG}\nSubject: {subj}\n"
               f"Message-ID: <rdq{k}.{rng1.getrandbits(32):08x}@mail.{ORG}>\nMIME-Version: 1.0\nContent-Type: text/plain; charset=us-ascii\n"
               f"Content-Transfer-Encoding: 7bit\n\n")
        msg = hdr + body
        rq.append(f"From thomas.bakker@{ORG} {DOWS[d.weekday()]} {MONS[d.month - 1]} {d.day:2d} {d:%H:%M:%S} {d.year}\n" + mbox_escape(msg, True).rstrip("\n") + "\n\n")
        rq_truth.append({"subject": subj, "raw_sha256": _sha(msg.encode()), "body_sha256": _sha(body.encode()),
                         "body_lines_starting_From_or_quoted": [ln for ln in body.split("\n") if re.match(r"^>*From ", ln)]})
    with open(os.path.join(ex_root, "s1_stretch", "rd_quoting.mbox"), "wb") as fh:
        fh.write("".join(rq).encode("ascii"))
    dial["../extra/s1_stretch/rd_quoting.mbox"] = {"dialect": "mboxrd", "line_ending": "LF", "messages": 3, "truth": rq_truth}
    s1["dialects"] = dial
    s1["message_id_column"] = "copies.csv message_id_written (blank where the copy has no Message-ID header: Outlook only)"
    E["s1"] = s1

    # ================================================================== S2
    order = []  # import order: run1 = s1 sources, run2 = apple, run3/4 = losse twice
    runs = [("s1 sources (thunderbird_oude_pc + usb_oude_server)", lambda s: s.startswith(("thunderbird", "usb"))),
            ("apple_mail_bestuur", lambda s: s.startswith("apple")), ("losse_bestanden", lambda s: s.startswith("losse")),
            ("losse_bestanden (again)", lambda s: s.startswith("losse"))]
    copy_order = [r for r in copy_rows if r["kind"] != "eml"]
    seen, hist = set(), []
    for name, f in runs:
        h = {"run": name, "copies_read": 0, "new": 0, "already_there": 0, "broken": 0, "broken_cids": []}
        for r in copy_order:
            if not f(r["src"]):
                continue
            h["copies_read"] += 1
            if r["truncated"]:
                h["broken"] += 1
                h["broken_cids"].append(r["cid"])
            if r["cid"] in seen:
                h["already_there"] += 1
            else:
                h["new"] += 1
                seen.add(r["cid"])
        hist.append(h)
    groups = {}
    for r in copy_order:
        groups.setdefault(r["cid"], []).append(r)
    dup_rows = []
    for cid, rs in groups.items():
        if len(rs) >= 2:
            for r in rs:
                dup_rows.append({"cid": cid, "message_id": by_cid[cid].mid.lower(), "n_copies": len(rs), "src": r["src"], "label": r["label"]})
    _write_csv(os.path.join(truth_dir, "s2_duplicate_groups.csv"), dup_rows, ["cid", "message_id", "n_copies", "src", "label"])
    ngroups = len({r["cid"] for r in dup_rows})
    tr_seen_before = trunc_last in {r["cid"] for r in copy_order if not r["src"].startswith("losse")}
    E["s2"] = {"import_history": hist, "new_total": sum(h["new"] for h in hist),
               "history_rule": "new = first copy of a message (truth cid); already_there = any later copy (also within the same run); the "
                               "truncated copy is read in runs 3 and 4 and counted broken each time it is met; it is imported (marked) in "
                               "the run where its message is new",
               "truncated_message_also_complete_elsewhere": tr_seen_before,
               "duplicate_groups": ngroups, "sum_copies_minus_one": sum(len(rs) - 1 for rs in groups.values()),
               "copies": len(copy_order), "messages": len(groups), "duplicate_groups_csv": "s2_duplicate_groups.csv",
               "per_source_table": {s: per_src[s] for s in all_sources},
               "show_raw": "copies.csv raw_sha256 per source copy"}

    # ================================================================== S3 extra fixture: MIME traps + forwards
    rng3 = random.Random(ENRICH_SEED + 3)
    xmsgs, xtruth = [], []
    fleur, thomas = staff[2], staff[0]

    def xhdr(k, d, frm, subj, extra=""):
        return (f"Date: {fmt_date(d, rng3)}\nFrom: {frm}\nTo: info@{ORG}\nSubject: {subj}\n"
                f"Message-ID: <x{k:02d}.{rng3.getrandbits(40):010x}@receptie.{ORG}>\nMIME-Version: 1.0\n" + extra)

    def add_x(k, d, subj, from_addr, hdrs_body, parts, missing_final=False, inner=None):
        mid = re.search(r"Message-ID: (\S+)", hdrs_body).group(1)
        xmsgs.append((d, from_addr, hdrs_body))
        xleaf_bytes[f"X{k:02d}"] = list(_cur)
        _cur.clear()
        t = {"xid": f"X{k:02d}", "message_id": mid, "date_utc": _iso(d), "from": from_addr, "subject": subj, "parts": parts,
             "missing_final_boundary": missing_final}
        if inner:
            t["forwarded"] = inner
        xtruth.append(t)

    xleaf_bytes, _cur = {}, []

    def leaf(path, ctype, data, charset="", cte="", filename="", cid="", disp=""):
        if ctype != "message/rfc822":
            _cur.append(data)
        return {"path": path, "content_type": ctype, "charset": charset, "transfer_encoding": cte, "filename": filename,
                "content_id": cid, "disposition": disp, "decoded_size": len(data), "decoded_sha256": _sha(data)}

    base = dt.datetime(2019, 3, 4, 8, 0, tzinfo=dt.timezone.utc)
    k = 0
    # X01 boundary string inside a text line (not at line start) -> not a boundary
    k += 1; d = base + dt.timedelta(days=37 * k); bnd = "----=_Part_trap01"
    t1 = f"In het logbestand staat de scheiding {bnd} midden in een regel; dat is geen grens.\nAlleen een regel die met --{bnd} begint telt.\n"
    t1 = t1.replace(f"met --{bnd} begint", "met twee streepjes plus de grens begint")
    pdf1 = tiny_pdf("logbestand receptie")
    h = xhdr(k, d, f"Fleur Visser <{fleur.addrs[0]}>", "Logbestand printer receptie", f'Content-Type: multipart/mixed; boundary="{bnd}"\n')
    h += f"\n--{bnd}\nContent-Type: text/plain; charset=utf-8\nContent-Transfer-Encoding: 7bit\n\n{t1}--{bnd}\nContent-Type: application/pdf; name=\"log.pdf\"\nContent-Disposition: attachment; filename=\"log.pdf\"\nContent-Transfer-Encoding: base64\n\n{b64lines(pdf1)}\n--{bnd}--\n"
    add_x(k, d, "Logbestand printer receptie", fleur.addrs[0], h,
          [{"path": "", "content_type": "multipart/mixed"}, leaf("1", "text/plain", t1.encode(), "utf-8", "7bit"),
           leaf("2", "application/pdf", pdf1, "", "base64", "log.pdf", "", "attachment")])
    # X02 quoted-printable: =3D and a soft break '=' at the end of the last line
    k += 1; d = base + dt.timedelta(days=37 * k); bnd = "----=_Part_trap02"
    qp = "Prijs =3D 5 euro per maand, zie de bijlage voor het hele overzicht van de kosten en de afspraken met de verhuurde=\nr. Groet, Fleur="
    qp_dec = b"Prijs = 5 euro per maand, zie de bijlage voor het hele overzicht van de kosten en de afspraken met de verhuurder. Groet, Fleur"
    txt2 = b"Kosten: 5 euro\n"
    h = xhdr(k, d, f"Fleur Visser <{fleur.addrs[0]}>", "Kosten kamer receptie", f'Content-Type: multipart/mixed; boundary="{bnd}"\n')
    h += f"\n--{bnd}\nContent-Type: text/plain; charset=utf-8\nContent-Transfer-Encoding: quoted-printable\n\n{qp}\n--{bnd}\nContent-Type: text/plain; charset=us-ascii; name=\"kosten.txt\"\nContent-Disposition: attachment; filename=\"kosten.txt\"\nContent-Transfer-Encoding: 7bit\n\n{txt2.decode()}--{bnd}--\n"
    add_x(k, d, "Kosten kamer receptie", fleur.addrs[0], h,
          [{"path": "", "content_type": "multipart/mixed"}, leaf("1", "text/plain", qp_dec, "utf-8", "quoted-printable"),
           leaf("2", "text/plain", txt2, "us-ascii", "7bit", "kosten.txt", "", "attachment")])
    # X03 missing final boundary: body and attachment are kept
    k += 1; d = base + dt.timedelta(days=37 * k); bnd = "----=_Part_trap03"
    t3 = "Het formulier zit erbij.\n"
    form = tiny_pdf("Stichting Onderdak - " + STANDARD_FORMS[0][:-4])
    h = xhdr(k, d, f"Thomas Bakker <{thomas.addrs[0]}>", "Formulier receptie", f'Content-Type: multipart/mixed; boundary="{bnd}"\n')
    h += f"\n--{bnd}\nContent-Type: text/plain; charset=utf-8\nContent-Transfer-Encoding: 7bit\n\n{t3}--{bnd}\nContent-Type: application/pdf; name=\"{STANDARD_FORMS[0]}\"\nContent-Disposition: attachment; filename=\"{STANDARD_FORMS[0]}\"\nContent-Transfer-Encoding: base64\n\n{b64lines(form)}\n"
    add_x(k, d, "Formulier receptie", thomas.addrs[0], h,
          [{"path": "", "content_type": "multipart/mixed", "missing_final_boundary": True}, leaf("1", "text/plain", t3.encode(), "utf-8", "7bit"),
           leaf("2", "application/pdf", form, "", "base64", STANDARD_FORMS[0], "", "attachment")], missing_final=True)
    # X04 nested mixed > alternative (text + related(html + cid image)) + attachment
    k += 1; d = base + dt.timedelta(days=37 * k)
    t4 = "Welkom bij de receptie. Zie het logo.\n"
    h4 = '<p>Welkom bij de receptie.</p><img src="cid:logo-rec">'
    png4 = tiny_png(rng3, 16, 16)
    ics4 = f"BEGIN:VCALENDAR\r\nVERSION:2.0\r\nBEGIN:VEVENT\r\nDTSTART:{d:%Y%m%dT%H%M%SZ}\r\nSUMMARY:Open dag\r\nEND:VEVENT\r\nEND:VCALENDAR\r\n".encode()
    h = xhdr(k, d, f"Fleur Visser <{fleur.addrs[0]}>", "Open dag receptie", 'Content-Type: multipart/mixed; boundary="mx04"\n')
    h += ("\n--mx04\nContent-Type: multipart/alternative; boundary=\"alt04\"\n\n--alt04\nContent-Type: text/plain; charset=utf-8\nContent-Transfer-Encoding: 7bit\n\n"
          f"{t4}--alt04\nContent-Type: multipart/related; boundary=\"rel04\"\n\n--rel04\nContent-Type: text/html; charset=utf-8\nContent-Transfer-Encoding: base64\n\n{b64lines(h4.encode())}\n"
          f"--rel04\nContent-Type: image/png\nContent-ID: <logo-rec>\nContent-Disposition: inline\nContent-Transfer-Encoding: base64\n\n{b64lines(png4)}\n--rel04--\n--alt04--\n"
          f"--mx04\nContent-Type: text/calendar; charset=utf-8; name=\"open_dag.ics\"\nContent-Disposition: attachment; filename=\"open_dag.ics\"\nContent-Transfer-Encoding: base64\n\n{b64lines(ics4)}\n--mx04--\n")
    add_x(k, d, "Open dag receptie", fleur.addrs[0], h,
          [{"path": "", "content_type": "multipart/mixed"}, {"path": "1", "content_type": "multipart/alternative"},
           leaf("1.1", "text/plain", t4.encode(), "utf-8", "7bit"), {"path": "1.2", "content_type": "multipart/related"},
           leaf("1.2.1", "text/html", h4.encode(), "utf-8", "base64"), leaf("1.2.2", "image/png", png4, "", "base64", "", "<logo-rec>", "inline"),
           leaf("2", "text/calendar", ics4, "utf-8", "base64", "open_dag.ics", "", "attachment")])
    # X05 RFC 2231 continuations, percent-encoded UTF-8 split mid-character, '/' and ':' in the name
    k += 1; d = base + dt.timedelta(days=37 * k)
    fn5 = "Huurcontract 12:30 / kamer 3 – définitief.pdf"
    q5 = "".join(c if (c.isalnum() and ord(c) < 128) or c in ".-_" else "".join("%%%02X" % b for b in c.encode()) for c in fn5)
    # cut only between whole %XX escapes, but inside the UTF-8 sequences of the en dash and the e-acute
    cuts = [0, 20, q5.index("%E2%80%93") + 3, q5.index("%C3%A9") + 3, len(q5)]
    chunks = [q5[cuts[i]:cuts[i + 1]] for i in range(len(cuts) - 1)]
    cont = ";\n".join(f" filename*{i}*={'UTF-8' + chr(39) * 2 if i == 0 else ''}{c}" for i, c in enumerate(chunks))
    pdf5 = tiny_pdf("huurcontract kamer 3")
    t5 = "Het contract, getekend.\n"
    h = xhdr(k, d, f"Thomas Bakker <{thomas.addrs[0]}>", "Contract kamer 3", 'Content-Type: multipart/mixed; boundary="mx05"\n')
    h += f"\n--mx05\nContent-Type: text/plain; charset=utf-8\nContent-Transfer-Encoding: 7bit\n\n{t5}--mx05\nContent-Type: application/pdf\nContent-Disposition: attachment;\n{cont}\nContent-Transfer-Encoding: base64\n\n{b64lines(pdf5)}\n--mx05--\n"
    add_x(k, d, "Contract kamer 3", thomas.addrs[0], h,
          [{"path": "", "content_type": "multipart/mixed"}, leaf("1", "text/plain", t5.encode(), "utf-8", "7bit"),
           leaf("2", "application/pdf", pdf5, "", "base64", fn5, "", "attachment")])
    # X06 text/plain without charset parameter (ASCII)
    k += 1; d = base + dt.timedelta(days=37 * k)
    t6 = "Sleutel ligt bij de buren. Groet, Thomas\n"
    h = xhdr(k, d, f"Thomas Bakker <{thomas.addrs[0]}>", "Sleutel", "Content-Type: text/plain\nContent-Transfer-Encoding: 7bit\n") + "\n" + t6
    add_x(k, d, "Sleutel", thomas.addrs[0], h, [leaf("1", "text/plain", t6.encode(), "", "7bit")])
    # X07 no Content-Type header at all (RFC 2045 default text/plain; charset=us-ascii)
    k += 1; d = base + dt.timedelta(days=37 * k)
    t7 = "Printer doet het weer.\n"
    h = xhdr(k, d, f"Fleur Visser <{fleur.addrs[0]}>", "Printer") + "\n" + t7
    add_x(k, d, "Printer", fleur.addrs[0], h, [leaf("1", "text/plain", t7.encode(), "", "")])
    # X08 text/plain, no charset, 8-bit windows-1252 bytes (e-acute, euro) -> 'no label' row, stated default
    k += 1; d = base + dt.timedelta(days=37 * k)
    t8 = "Café-avond: bijdrage €3 per persoon.\n".encode("cp1252")
    h8 = xhdr(k, d, f"Fleur Visser <{fleur.addrs[0]}>", "Bijdrage avond", "Content-Type: text/plain\nContent-Transfer-Encoding: 8bit\n") + "\n"
    add_x(k, d, "Bijdrage avond", fleur.addrs[0], h8 + t8.decode("latin-1"), [leaf("1", "text/plain", t8, "", "8bit")])
    xtruth[-1]["text_if_windows_1252"] = t8.decode("cp1252")
    # X09 correctly labelled windows-1252
    k += 1; d = base + dt.timedelta(days=37 * k)
    t9 = "Kerstborrel: “gezellig” – €2,50.\n".encode("cp1252")
    h9 = xhdr(k, d, f"Thomas Bakker <{thomas.addrs[0]}>", "Kerstborrel receptie", "Content-Type: text/plain; charset=windows-1252\nContent-Transfer-Encoding: quoted-printable\n") + "\n"
    add_x(k, d, "Kerstborrel receptie", thomas.addrs[0], h9 + quopri.encodestring(t9).decode("ascii"), [leaf("1", "text/plain", t9, "windows-1252", "quoted-printable")])
    # X10 inline image with Content-ID and a filename, inside multipart/related only (not an attachment)
    k += 1; d = base + dt.timedelta(days=37 * k)
    h10 = '<p>Nieuwe plattegrond:</p><img src="cid:plattegrond@receptie">'
    png10 = tiny_png(rng3, 24, 16)
    h = xhdr(k, d, f"Fleur Visser <{fleur.addrs[0]}>", "Plattegrond", 'Content-Type: multipart/related; boundary="rel10"\n')
    h += (f"\n--rel10\nContent-Type: text/html; charset=utf-8\nContent-Transfer-Encoding: base64\n\n{b64lines(h10.encode())}\n--rel10\n"
          f"Content-Type: image/png; name=\"plattegrond.png\"\nContent-ID: <plattegrond@receptie>\nContent-Disposition: inline; filename=\"plattegrond.png\"\nContent-Transfer-Encoding: base64\n\n{b64lines(png10)}\n--rel10--\n")
    add_x(k, d, "Plattegrond", fleur.addrs[0], h,
          [{"path": "", "content_type": "multipart/related"}, leaf("1", "text/html", h10.encode(), "utf-8", "base64"),
           leaf("2", "image/png", png10, "", "base64", "plattegrond.png", "<plattegrond@receptie>", "inline")])
    # X11-X30 forwarded mails (message/rfc822), inner = model mails from the older sources; some with RFC 2047 subjects
    cands = [m for m in msgs if m.cid in set(cids_older) and not m.atts and m.mime is None and not involves(m, target)
             and not any(involves(m, p) for p in holds)]
    na = [m for m in cands if any(ord(c) > 127 for c in m.subject)]
    asc = [m for m in cands if all(ord(c) < 128 for c in m.subject)]
    inner = rng3.sample(na, 6) + rng3.sample(asc, 14)
    rng3.shuffle(inner)
    for im in inner:
        k += 1
        d = im.date + dt.timedelta(days=rng3.randint(1, 30), minutes=rng3.randint(0, 600))
        inner_txt = render(im, rng3, "inbox")
        inner_raw = inner_txt.encode("latin-1")
        isub = rfc2047("Fwd: " + im.subject, rng3) if any(ord(c) > 127 for c in im.subject) else "Fwd: " + im.subject
        intro = "Ter info, zie het doorgestuurde bericht hieronder.\n"
        bnd = f"fwd{k:02d}"
        h = xhdr(k, d, f"Fleur Visser <{fleur.addrs[0]}>", isub, f'Content-Type: multipart/mixed; boundary="{bnd}"\n')
        h += f"\n--{bnd}\nContent-Type: text/plain; charset=utf-8\nContent-Transfer-Encoding: 7bit\n\n{intro}--{bnd}\nContent-Type: message/rfc822\nContent-Disposition: inline\n\n{inner_txt.rstrip(chr(10))}\n--{bnd}--\n"
        ip = [dict(p) for p in _LAST["parts"]]
        ileaves = [{"path": "2." + (p["path"] or ""), "content_type": p["ctype"], "charset": p.get("charset", ""),
                    "decoded_sha256": _sha(p["dec"] if "dec" in p else p["dec8"].encode("latin-1"))} for p in ip if p["leaf"]]
        add_x(k, d, "Fwd: " + im.subject, fleur.addrs[0], h,
              [{"path": "", "content_type": "multipart/mixed"}, leaf("1", "text/plain", intro.encode(), "utf-8", "7bit"),
               leaf("2", "message/rfc822", inner_txt.rstrip("\n").encode("latin-1") + b"\n", "", "", "", "", "inline")],
              inner={"cid": im.cid, "subject": im.subject, "from": im.sfrom, "from_name": im.sender.name, "date_utc": _iso(_hdr_utc(im, "inbox")),
                     "message_id": _LAST["mid"], "subject_rfc2047_in_inner_header": any(ord(c) > 127 for c in im.subject),
                     "body_sha256": hashlib.sha256(im.body.encode()).hexdigest(), "inner_leaves": ileaves})
    xb = []
    for d, frm, hb in xmsgs:
        xb.append((f"From {frm} {DOWS[d.weekday()]} {MONS[d.month - 1]} {d.day:2d} {d:%H:%M:%S} {d.year}\n" + mbox_escape(hb, False).rstrip("\n") + "\n\n").encode("latin-1"))
        assert not re.search(r"(?m)^>From ", hb)
    os.makedirs(os.path.join(ex_root, "receptie_laptop"), exist_ok=True)
    with open(os.path.join(ex_root, "receptie_laptop", "Doorgestuurd.mbox"), "wb") as fh:
        fh.write(b"".join(xb))
    for t, (d, frm, hb) in zip(xtruth, xmsgs):
        rb = hb.rstrip("\n").encode("latin-1") + b"\n"
        t["raw_sha256"] = _sha(rb)
        pm = email.message_from_bytes(rb, policy=email.policy.compat32)

        def _leaves(p):
            if p.get_content_type() == "message/rfc822":
                yield p.get_payload(0).as_bytes(), "message/rfc822"
            elif p.is_multipart():
                for c in p.get_payload():
                    yield from _leaves(c)
            else:
                yield p.get_payload(decode=True) or b"", p.get_content_type()
        nz = lambda b, ct: b.replace(b"\r\n", b"\n").rstrip(b"\n") if ct.startswith("text/") else b
        got = [_sha(nz(b, ct)) for b, ct in _leaves(pm) if ct != "message/rfc822"]
        want = [p for p in t["parts"] if "decoded_sha256" in p and p["content_type"] != "message/rfc822"]
        t["stdlib_crosscheck_leaf_shas_match"] = got == [_sha(nz(x, p["content_type"])) for p, x in zip(want, xleaf_bytes[t["xid"]])]

    # ------------------------------------------------------------------ S3 truth
    def declared(m):
        return {"cp1252_as_latin1": "iso-8859-1", "iso2022jp": "iso-2022-jp", "koi8r": "koi8-r", "utf7": "utf-7"}.get(m.mime, "utf-8")
    used = {"iso-8859-1": "windows-1252", "iso-2022-jp": "iso-2022-jp", "koi8-r": "koi8-r", "utf-7": "utf-7", "utf-8": "utf-8"}

    def cs_report(cids, extra=False):
        c = collections.Counter(declared(by_cid[x]) for x in cids)
        rep = {f"{k} -> {used[k]}": v for k, v in sorted(c.items())}
        if extra:
            for t in xtruth:
                p = next(p for p in t["parts"] if "decoded_sha256" in p)
                lab = p["charset"].lower() or "(none)"
                key = f"{lab} -> {'us-ascii (RFC 2045 default; windows-1252 if 8-bit bytes)' if lab == '(none)' else lab}"
                rep[key] = rep.get(key, 0) + 1
        return rep
    c1 = sum(1 for x in cids_all if by_cid[x].mime == "cp1252_as_latin1" and re.search(rb"[\x80-\x9f]", by_cid[x].body.encode("cp1252", "replace")))
    c1_old = sum(1 for x in cids_older if by_cid[x].mime == "cp1252_as_latin1" and re.search(rb"[\x80-\x9f]", by_cid[x].body.encode("cp1252", "replace")))

    def att_rows(cids):
        rows = []
        for x in cids:
            for nm, data, ctype in by_cid[x].atts:
                rows.append({"cid": x, "filename": nm, "size": len(data), "sha256": _sha(data), "content_type": ctype})
        return rows
    att_all, att_old = att_rows(cids_all), att_rows(cids_older)
    _write_csv(os.path.join(truth_dir, "s3_attachments.csv"), [dict(r, scope="older+outlook") for r in att_all], ["scope", "cid", "filename", "size", "sha256", "content_type"])

    def top5(rows):
        c = collections.Counter(r["sha256"] for r in rows)
        names = {}
        for r in rows:
            names.setdefault(r["sha256"], set()).add(r["filename"])
        lst = sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))
        cut = lst[4][1]
        return {"top5": [{"sha256": s, "names": sorted(names[s]), "sent": n} for s, n in lst[:5]],
                "tie_at_5th_place": [s for s, n in lst[5:] if n == cut]}
    trap_copies = sorted({r["src"] for r in part_rows if r["cid"] in set(cids_older) and by_cid[r["cid"]].mime in ("nested", "missing_final_boundary") and older(r["src"])})
    E["s3"] = {"charset_report_older_sources": cs_report(cids_older), "charset_report_all_sources": cs_report(cids_all),
               "charset_report_older_plus_receptie_extra": cs_report(cids_older, extra=True),
               "charset_note": "per canonical message, the declared charset of its text body part; the stated policy decodes every "
                               "iso-8859-1 label as windows-1252 (WHATWG). Messages whose cp1252 payload really contains 0x80-0x9F "
                               f"bytes: {c1} of all, {c1_old} in the older sources (the others decode identically either way). "
                               "No message in the original sources lacks a charset label: the '(none)' row comes only from "
                               "extra/receptie_laptop (X06-X08).",
               "attachments_all_sources": {"rows": len(att_all), "distinct_sha256": len({r['sha256'] for r in att_all}), **top5(att_all)},
               "attachments_older_sources": {"rows": len(att_old), "distinct_sha256": len({r['sha256'] for r in att_old}), **top5(att_old)},
               "attachments_receptie_extra": [{"xid": t["xid"], "filename": p["filename"], "size": p["decoded_size"], "sha256": p["decoded_sha256"]}
                                              for t in xtruth for p in t["parts"] if p.get("disposition") == "attachment"],
               "attachment_rule": "attachments = parts with Content-Disposition: attachment; inline cid images and message/rfc822 parts are "
                                  "not attachments; per canonical message (not per copy)",
               "attachments_csv": "s3_attachments.csv (older+outlook scope; filter by cid on cids with an older copy for the s3 scope)",
               "mime_outline_trap_copies_older_sources": {"nested": sum(1 for s in trap_copies if by_cid[copy_meta[s]["cid"]].mime == "nested"),
                                                          "missing_final_boundary": sum(1 for s in trap_copies if by_cid[copy_meta[s]["cid"]].mime == "missing_final_boundary"),
                                                          "where": "parts.csv rows for these copies (cid mime_quirk in messages.csv)"},
               "receptie_extra": {"file": "samples/extra/receptie_laptop/Doorgestuurd.mbox", "messages": xtruth,
                                  "forwards": sum(1 for t in xtruth if "forwarded" in t),
                                  "note": "kept OUT of mail_archive/: import it only into the s3 scratch archive; adding it to the s5+ archive would add "
                                          f"{len(xtruth)} messages / {len(xtruth)} conversations to every whole-archive count"}}

    # ================================================================== S4
    rng4 = random.Random(ENRICH_SEED + 4)
    eml = os.path.join(root, "outlook_export_anneke")
    junk = [("Postvak IN/(geen onderwerp) (1201).eml", b"", "zero-byte .eml"), ("Verzonden items/Concept (1202).eml", b"", "zero-byte .eml"),
            ("Casework/Huisvesting/Onbekend (1203).eml", b"", "zero-byte .eml"),
            ("Postvak IN/Thumbs.db", _ole_blob(rng4, 3000), "Windows thumbnail cache (not mail)"),
            ("Postvak IN/Bericht van Wijkteam.msg", _ole_blob(rng4, 2200), "Outlook .msg (OLE compound file), not RFC 822"),
            ("Casework/Inburgering/Afspraak IND.msg", _ole_blob(rng4, 1700), "Outlook .msg (OLE compound file), not RFC 822")]
    for rel, data, why in junk:
        with open(os.path.join(eml, *rel.split("/")), "wb") as fh:
            fh.write(data)
    eml_copy_rows = [r for r in copy_rows if r["kind"] == "eml"]
    lab_msgs = {}
    for r in copy_rows:
        lab_msgs.setdefault(r["label"], set()).add(r["cid"])
    # identity groups after s4 (truth cid = identity); join rule per copy
    hdr_by_cid = {}
    for r in copy_rows:
        hdr_by_cid.setdefault(r["cid"], []).append(r)
    id_rows, rule_counts = [], collections.Counter()
    content_fail = []
    for m in msgs:
        rs = hdr_by_cid.get(m.cid, [])
        if not rs:
            continue
        rules = []
        for j, r in enumerate(rs):
            if j == 0:
                rules.append("first")
            elif r["message_id_written"]:
                rules.append("message_id")
            else:
                rules.append("content")
        rule_counts.update(rules)
        feas = ""
        if "content" in rules:
            e = next(r for r in rs if r["kind"] == "eml" and not r["message_id_written"])
            others = [r for r in rs if r is not e]
            date_ok = any(abs((dt.datetime.fromisoformat(e["date_header_utc"][:-1]) - dt.datetime.fromisoformat(o["date_header_utc"][:-1])).total_seconds()) <= 2 for o in others)
            body_ok = not int(e["eml_8bit_double_encoded"])
            feas = "ok" if date_ok and body_ok else ("date>2s(minute-only header in older copy)" if not date_ok else "") + (";" if not date_ok and not body_ok else "") + ("" if body_ok else "eml 8bit body double-encoded")
            if feas != "ok":
                content_fail.append(m.cid)
        grp_rule = "single" if len(rs) == 1 else ("content" if "content" in rules else "message_id")
        id_rows.append({"cid": m.cid, "message_id": (m.mid or "").lower(), "n_copies": len(rs), "group_rule": grp_rule,
                        "copy_rules": "|".join(rules), "content_rule_check": feas,
                        "kept_apart_reason": "same Message-ID <1@localhost> as 5 other copier scans; different date/subject/body" if m.mid == "<1@localhost>" else ""})
    for k2 in range(400):
        id_rows.append({"cid": f"NEWS{k2:03d}", "message_id": "<nieuwsbrief-2023-12@onderdak.example.org>", "n_copies": 1, "group_rule": "single",
                        "copy_rules": "first", "content_rule_check": "",
                        "kept_apart_reason": "mail-merge: 400 copies share one Message-ID, different To and unsubscribe link (400 messages; or 1 message with 400 recipients if stated)"})
    rule_counts["first"] += 400
    _write_csv(os.path.join(truth_dir, "s4_identity_groups.csv"), id_rows, list(id_rows[0]))
    nomid = [r for r in id_rows if "content" in r["copy_rules"]]
    E["s4"] = {"skipped_files": [{"path": "outlook_export_anneke/" + rel, "size": len(data), "reason": why} for rel, data, why in junk],
               "eml_files_total": len(eml_copy_rows), "eml_raw_copies_added": len(eml_copy_rows),
               "label_counts_after_s4": {k3: len(v) for k3, v in sorted(lab_msgs.items())},
               "label_counts_note": "distinct messages carrying the label (a message with copies in several folders counts under each); the "
                                    "400 newsletter copies counted as 400 messages under Sent/Nieuwsbrief december 2023",
               "outlook_project_subfolders": sorted({r["label"] for r in eml_copy_rows if r["label"].startswith("Casework")}),
               "identity_rule_copy_counts": dict(rule_counts), "identity_rule_copy_total": sum(rule_counts.values()),
               "no_id_eml_matching_older": len(nomid),
               "no_id_eml_joinable_by_stated_content_rule": len(nomid) - len(content_fail),
               "no_id_content_rule_failures": {"count": len(content_fail), "cids": content_fail,
                                               "why": "the content rule (from + date +-2 s + subject + body-text hash) cannot see these as the same: "
                                                      "the older copy's Date header has no seconds, and/or the Outlook copy's 8-bit body is "
                                                      "double-UTF-8-encoded in the .eml (generator quirk kept: earlier files are frozen)"},
               "identity_groups_csv": "s4_identity_groups.csv"}

    # ================================================================== S5
    taddr = set(target.addrs)
    tname = {"ayse", "yilmaz"}

    def name_in(s):  # 'ayse' is hers alone; 'yilmaz' alone also hits other (invented) Yılmaz clients, so only the full name counts
        f = _fold(s)
        return "ayse" in set(re.findall(r"\w+", f)) or "ayse yilmaz" in f

    def places(m):
        pl = set()
        if m.sfrom in taddr or (m.sender is target):
            pl.add("from")
        for fld in ("to", "cc", "bcc"):
            if any(set(p.addrs) & taddr for p in getattr(m, fld)):
                pl.add(fld)
        if name_in(m.subject):
            pl.add("subject")
        for ln in m.body.split("\n"):
            if name_in(ln) or any(x in ln for x in taddr):
                pl.add("quoted_reply" if ln.startswith(">") or re.match(r"^Op \d\d-\d\d-\d{4} schreef ", ln) else "body")
        if any(name_in(n) for n, _, _ in m.atts):
            pl.add("attachment_name")
        return pl
    ay_rows = []
    for x in cids_all:
        pl = places(by_cid[x])
        if pl:
            ay_rows.append({"cid": x, "places": ";".join(sorted(pl)), "bcc_visible_only_in": "sent copies" if pl == {"bcc"} else ""})
    _write_csv(os.path.join(truth_dir, "s5_ayse_matched_in.csv"), ay_rows, ["cid", "places", "bcc_visible_only_in"])
    lab_of = {x: {r["label"] for r in hdr_by_cid[x]} for x in cids_all}

    def sw(m):
        return set(re.findall(r"\w+", _fold(m.subject)))
    xq = [("subject:huurtoeslag", lambda m: "huurtoeslag" in sw(m)),
          ('subject:"vraag over"', lambda m: "vraag over" in _fold(m.subject)),
          ("subject:scan", lambda m: "scan" in sw(m)),
          ("label:Casework", lambda m: "Casework" in lab_of[m.cid]),
          ('label:"Fondsen 2019"', lambda m: "Fondsen 2019" in lab_of[m.cid]),
          ("label:Inbox after:2025-01-01", lambda m: "Inbox" in lab_of[m.cid] and m.date >= dt.datetime(2025, 1, 1, tzinfo=dt.timezone.utc))]
    extra_q = [{"query": q, "hits": sorted(x for x in cids_all if f(by_cid[x]))} for q, f in xq]
    extra_q[3]["hits_if_sublabels_included"] = sorted(x for x in cids_all if any(l == "Casework" or l.startswith("Casework/") for l in lab_of[x]))
    sizes = {x: [r["raw_size"] for r in hdr_by_cid[x]] for x in cids_all}
    best = None
    for kb in range(4, 64):
        B = kb * 1024
        straddle = [x for x in cids_all if min(sizes[x]) <= B < max(sizes[x])]
        hits = [x for x in cids_all if min(sizes[x]) > B]
        if len(hits) >= 20 and (best is None or len(straddle) < len(best[2])):
            best = (kb, hits, straddle)
    kb, hits, straddle = best
    larger = {"query": f"larger:{kb}K", "bytes": kb * 1024, "hits": sorted(hits), "either": sorted(straddle),
              "rule": "raw message size > K*1024 bytes. Copies of one message differ in size (Received, list footer, CRLF); "
                      "'hits' are > bound in every copy, 'either' straddle it (accept them in or out, per the stored copy)"}
    E["s5"] = {"ayse_matched_in_csv": "s5_ayse_matched_in.csv", "ayse_messages_with_a_place": len(ay_rows),
               "matched_in_rule": "her name (folded words 'ayse'/'yilmaz') or either address; places: from, to, cc, bcc (only visible on Sent copies), "
                                  "subject, body, quoted_reply (lines starting '>' and the 'Op dd-mm-jjjj schreef …:' line), attachment_name",
               "field_queries": extra_q, "field_query_semantics": "subject: = folded words/phrase of the decoded subject (incl. Re:/AW: prefixes); "
                                                                  "label: = exact folder label per label_mapping (hits_if_sublabels_included for the hierarchical reading); "
                                                                  "after: inclusive UTC model date; newsletter copies match none of these",
               "larger": larger, "query_counts": {q["query"]: len(q["hits"]) for q in json.load(open(os.path.join(truth_dir, "truth.json"), encoding="utf-8"))["searches"]}}

    # ================================================================== S6
    ORG_SUFFIX = "@" + ORG
    pref = re.compile(r"^(?:(?:re|aw|antw|fwd|fw)\s*:\s*)+", re.I)
    threads = {}
    for x in cids_all:
        threads.setdefault(by_cid[x].thread, []).append(by_cid[x])
    conv_rows = []
    for t, ms in sorted(threads.items()):
        ms.sort(key=lambda m: m.date)
        conv_rows.append({"thread": t, "messages": len(ms), "first_utc": _iso(ms[0].date), "last_utc": _iso(ms[-1].date),
                          "senders": ";".join(sorted({m.sfrom for m in ms})), "base_subject": pref.sub("", ms[0].subject),
                          "last_from": ms[-1].sfrom, "root_cid": ms[0].cid,
                          "minute_only_date_in_thread": int(any(m.weird_date == "noseconds" for m in ms))})
    _write_csv(os.path.join(truth_dir, "s6_conversations.csv"), conv_rows, list(conv_rows[0]))
    depth_rows = []
    for t, ms in sorted(threads.items()):
        idx = {m.mid: i for i, m in enumerate(ms)}
        for i, m in enumerate(ms):
            broken = i > 0 and not m.refs
            depth_rows.append({"cid": m.cid, "thread": t, "depth": i, "references_cut": int(broken), "in_reply_to_cut": int(broken and m.in_reply_to is None)})
    _write_csv(os.path.join(truth_dir, "s6_depths.csv"), depth_rows, list(depth_rows[0]))

    def person_threads(addr, bcc=False):
        return sorted({m.thread for ms in threads.values() for m in ms
                       if m.sfrom == addr or any(addr in p.addrs[:1] for p in m.to + m.cc + (m.bcc if bcc else []))})
    pf = {}
    for addr in target.addrs + [staff[0].addrs[0], staff[1].addrs[0], staff[2].addrs[0]]:
        pf[addr] = {"threads": person_threads(addr), "threads_incl_bcc": person_threads(addr, True)}
    pf["ayse (both addresses)"] = {"threads": sorted(set(pf[target.addrs[0]]["threads"]) | set(pf[target.addrs[-1]]["threads"])),
                                   "threads_incl_bcc": sorted(set(pf[target.addrs[0]]["threads_incl_bcc"]) | set(pf[target.addrs[-1]]["threads_incl_bcc"]))}
    ref = dt.datetime(2026, 12, 7, tzinfo=dt.timezone.utc)
    waiting = sorted(r["thread"] for r in conv_rows if not r["last_from"].endswith(ORG_SUFFIX) and dt.datetime.fromisoformat(r["last_utc"][:-1]).replace(tzinfo=dt.timezone.utc) < ref - dt.timedelta(days=14))
    E["s6"] = {"conversations": len(conv_rows), "conversations_csv": "s6_conversations.csv", "depths_csv": "s6_depths.csv",
               "note": "truth tree = model thread (newsletter copies excluded: 400 more single-mail conversations if kept as 400 messages); "
                       "senders = From addresses; dates are model UTC (minute_only_date_in_thread: allow <60 s); depth = position in the "
                       "reply chain; references_cut rows rejoin only via the subject fallback, so their depth is builder-defined",
               "person_filter": pf, "person_filter_rule": "thread has a message from the address or with it in To/Cc (threads_incl_bcc adds Bcc)",
               "waiting_for_reply": {"reference_date": "2026-12-07T00:00:00Z", "older_than_days": 14, "own_domain": ORG, "threads": waiting, "count": len(waiting)}}

    # ================================================================== S7
    def role(m):
        if m.sfrom in taddr:
            return "sender"
        for fld in ("to", "cc"):
            if any(set(p.addrs) & taddr for p in getattr(m, fld)):
                return fld
        if any(set(p.addrs) & taddr for p in m.bcc):
            return "bcc-only"
        return "mentioned-only (name in subject/body)"
    yr = {}
    for x in sar:
        m = by_cid[x]
        yr.setdefault(str(m.date.year), collections.Counter())[role(m)] += 1
    sar_att = [(nm, data) for x in sar for nm, data, _ in by_cid[x].atts]
    E["s7"] = {"sar_messages": len(sar), "attachment_parts": len(sar_att), "attachment_files_distinct": len({_sha(d) for _, d in sar_att}),
               "attachments": sorted({(nm, _sha(d)) for nm, d in sar_att}),
               "year_role_table": {y: dict(c) for y, c in sorted(yr.items())},
               "role_totals": dict(collections.Counter(role(by_cid[x]) for x in sar)),
               "role_precedence": "sender > to > cc > bcc-only > mentioned-only",
               "roles_per_message": {x: role(by_cid[x]) for x in sar}}

    # ================================================================== S8
    st = sorted((x for x in cids_all if "stichting" in words(by_cid[x])), key=lambda x: (by_cid[x].date, x))
    pre = sorted(x for x in cids_all if any(w.startswith("huurtoe") for w in words(by_cid[x])))
    E["s8"] = {"stichting": {"count": len(st), "date_order_cids": st, "rows_101_150": st[100:150],
                             "note": "s5 subset; order = model UTC date then cid (builder's stable tie-break may differ only on equal dates)"},
               "prefix_huurtoe*": {"count": len(pre), "hits": pre},
               "bulk_commands": {"75k": "python3 -I gen/mailgen.py --bulk OUT --messages 75000",
                                 "1000_new": "python3 -I gen/mailgen.py --bulk OUT --bulk-tag nieuw --messages 1000"}}

    # ================================================================== S9
    ret = set(retention_delete)
    first_label = {x: hdr_by_cid[x][0]["label"] for x in cids_all}
    by_year, by_label_primary, by_label_any = collections.Counter(), collections.Counter(), collections.Counter()
    for x in ret:
        by_year[str(by_cid[x].date.year)] += 1
        by_label_primary[first_label[x]] += 1
        for l in lab_of[x]:
            by_label_any[l] += 1
    cutoff28 = dt.datetime(2021, 2, 1, tzinfo=dt.timezone.utc)
    ret28 = sorted(x for x in cids_all if by_cid[x].casework and last_in_thread[by_cid[x].thread] < cutoff28 and x not in held)
    blocked = [x for x in sar if x in held]
    erase = [x for x in sar if x not in held]
    other_sha = {_sha(d) for x in cids_all if x not in set(erase) for _, d, _ in by_cid[x].atts}
    er_files = sorted({(nm, _sha(d)) for x in erase for nm, d, _ in by_cid[x].atts if _sha(d) not in other_sha})
    kept_shared = sorted({(nm, _sha(d)) for x in erase for nm, d, _ in by_cid[x].atts if _sha(d) in other_sha})
    hold_lines = {p.name: i + 2 for i, p in enumerate(holds)}
    hold_rep = {}
    for p in holds:
        prot = sorted(x for x in cids_all if involves(by_cid[x], p))
        hold_rep[p.name] = {"hold_list_line": hold_lines[p.name], "line_text": f"{p.name} <{p.addrs[0]}>", "messages": prot, "count": len(prot),
                            "of_which_retention_candidates": sorted(x for x in prot if by_cid[x].casework and last_in_thread[by_cid[x].thread] < dt.datetime(2020, 2, 1, tzinfo=dt.timezone.utc)),
                            "of_which_in_ayse_erasure_set": sorted(x for x in prot if x in set(sar))}
    E["s9"] = {"retention_total": len(ret), "retention_by_year": dict(sorted(by_year.items())),
               "retention_by_primary_label": dict(sorted(by_label_primary.items())),
               "retention_by_any_label": dict(sorted(by_label_any.items())),
               "label_note": "primary label = label of the message's first copy in import order (thunderbird, Maildir, Apple, losse, Outlook): "
                             "sums to the total; by_any_label counts a message under every label it has (does not sum)",
               "erase_preview": {"erase": erase, "erase_count": len(erase), "kept_for_hold": [{"cid": x, "hold": [p.name for p in holds if involves(by_cid[x], p)]} for x in blocked],
                                 "attachment_files_removed": er_files, "attachment_files_kept_shared": kept_shared,
                                 "note": "attachment files by sha256; inline cid logo images are regenerated per copy and not attachments"},
               "hold_report": hold_rep, "retention_as_of_2028-02-01": {"cutoff": "2021-02-01", "count": len(ret28), "messages": ret28}}

    # ================================================================== S10
    def tok_ayse(m):
        return ("ayse" in words(m)) or any(p is target for p in [m.sender] + m.to + m.cc + m.bcc)
    for nm_, f in (("person:ayse (name token or address in from/to/cc/bcc/subject/body)", tok_ayse), ("full name or address (= SAR rule)", lambda m: involves(m, target))):
        pass
    def summ(cids):
        ms = [by_cid[x] for x in cids]
        return {"mails": len(ms), "conversations": len({m.thread for m in ms}), "first_utc": _iso(min(m.date for m in ms)),
                "last_utc": _iso(max(m.date for m in ms)), "addresses": target.addrs, "cids": sorted(cids)}
    E["s10"] = {"person_ayse_token_rule": summ([x for x in cids_all if tok_ayse(by_cid[x])]),
                "person_ayse_full_name_rule": summ(list(sar)),
                "note": "two readings of person:ayse; whichever the build states, the page summary must equal its own CLI rows"}

    with open(os.path.join(truth_dir, "enrich.json"), "w", encoding="utf-8") as fh:
        json.dump(E, fh, indent=1, ensure_ascii=False, default=list)
        fh.write("\n")
    print("enrich: copies", len(copy_rows), "parts", len(part_rows), "parse-mismatch", len(parse_mismatch), "x-msgs", len(xtruth))


if __name__ == "__main__":
    main()
