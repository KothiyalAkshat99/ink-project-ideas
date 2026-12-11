#!/usr/bin/env python3
"""s10 fixture for mboxer (green-field fork, 2026-12-11): three new mails from the reception laptop whose subjects carry
terminal control characters and markup, for the terminal person viewer's escaping checks.

    python3 -I gen/make_s10_extra.py --out samples/extra/s10

Writes receptie_nieuw.mbox (mboxo, LF). Deterministic: no clock, no randomness. Synthetic people on example.org/.com.
Truth (truth/s10_extra.json) lists the three Message-IDs, the raw control bytes planted and the decoded subjects.
"""
import argparse, json, os

MAILS = [
    ("<rn01.7f3a@receptie.onderdak.example.org>", "Mon, 30 Nov 2026 09:12:00 +0100",
     "Receptie <receptie@onderdak.example.org>", "Fleur Visser <fleur.visser@onderdak.example.org>",
     "Terugbelverzoek Ayşe Yılmaz \x1b[31mDRINGEND\x1b[0m",
     "Mevrouw Ayşe Yılmaz (ayse.yilmaz@mail.example.com) belde over haar dossier.\nGraag terugbellen.\n"),
    ("<rn02.7f3b@receptie.onderdak.example.org>", "Tue, 01 Dec 2026 14:40:00 +0100",
     "Receptie <receptie@onderdak.example.org>", "Fleur Visser <fleur.visser@onderdak.example.org>",
     "Post voor Bilal\x08\x08\x08\x08\x08Thomas\rverkeerd adres",
     "Er lag post voor Bilal bij de receptie.\n"),
    ("<rn03.7f3c@receptie.onderdak.example.org>", "Wed, 02 Dec 2026 08:05:00 +0100",
     "Receptie <receptie@onderdak.example.org>", "Fleur Visser <fleur.visser@onderdak.example.org>",
     "<b>dringend</b> sleutel huisvesting",
     "De sleutel van de huisvesting ligt bij de receptie.\n"),
]


def q_encode(text):
    out = []
    for b in text.encode("utf-8"):
        ch = chr(b)
        if ch.isalnum() and b < 128:
            out.append(ch)
        elif ch == " ":
            out.append("_")
        else:
            out.append("=%02X" % b)
    return "=?utf-8?q?" + "".join(out) + "?="


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--truth", default=None)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    buf = []
    truth = []
    for mid, date, frm, to, subj, body in MAILS:
        buf.append("From receptie@onderdak.example.org %s\n" % {
            "<rn01": "Mon Nov 30 08:12:00 2026", "<rn02": "Tue Dec  1 13:40:00 2026",
            "<rn03": "Wed Dec  2 07:05:00 2026"}[mid[:5]])
        buf.append("Message-ID: %s\nDate: %s\nFrom: %s\nTo: %s\nSubject: %s\nMIME-Version: 1.0\n"
                   "Content-Type: text/plain; charset=utf-8\nContent-Transfer-Encoding: 8bit\n\n%s\n"
                   % (mid, date, frm, to, q_encode(subj), body))
        truth.append({"message_id": mid, "subject_decoded": subj,
                      "control_bytes": sorted({"%02x" % ord(c) for c in subj if ord(c) < 32})})
    with open(os.path.join(a.out, "receptie_nieuw.mbox"), "wb") as fh:
        fh.write("".join(buf).encode("utf-8"))
    if a.truth:
        os.makedirs(a.truth, exist_ok=True)
        with open(os.path.join(a.truth, "s10_extra.json"), "w") as fh:
            json.dump({"file": "samples/extra/s10/receptie_nieuw.mbox", "messages": truth,
                       "rule": "no byte < 0x20 except LF (and TAB) may reach the terminal from a subject; '<b>' is text",
                       "ayse_in_extra": 1}, fh, indent=1, ensure_ascii=False)
            fh.write("\n")


if __name__ == "__main__":
    main()
