"""ADR model, Markdown rendering (Nygard and MADR) and a git fast-import writer. Imported by build_all.py.

An ADR is a dict: num, fmt ('nygard'|'madr'), slug, title, date (ISO), status ('proposed'|'accepted'|'deprecated'|
'superseded'), superseded_by (num), supersedes (num), depends (nums), context, options (madr), chosen, decision,
consequences (list), assumptions (list of dicts aid, text, needs (list of aids), link (path or None)), verify (list of
dicts vid, text, link, done), fence (bool: a fenced Markdown example containing '## Assumptions'), crlf (bool),
deciders (list).
Assumption ids are written 'A-<n>', ADR ids 'ADR-<4 digits>', to-verify ids 'V-<n>'.
"""
import datetime
import os

TZ = "+0100"


def fname(a):
    return "docs/adr/%04d-%s.md" % (a["num"], a["slug"])


def rel(path):
    """Link from docs/adr/ to a repo path."""
    return "../../" + path


def _link(text, path, style="rel"):
    if path is None:
        return ""
    if style == "abs":
        return "[%s](/%s)" % (text, path)
    return "[%s](%s)" % (text, rel(path))


def render(a, adrs):
    def adr_link(n):
        b = adrs[n]
        return "[ADR-%04d](%04d-%s.md)" % (n, n, b["slug"])
    if a["fmt"] == "nygard":
        out = ["# %d. %s" % (a["num"], a["title"]), "", "Date: %s" % a["date"], ""]
        if a.get("depends"):
            out += ["Depends on: " + ", ".join("ADR-%04d" % n for n in a["depends"]), ""]
        out += ["## Status", ""]
        st = a["status"]
        if st == "superseded":
            out.append("Superseded by " + adr_link(a["superseded_by"]))
        else:
            out.append(st.capitalize())
        if a.get("supersedes"):
            out += ["", "Supersedes " + adr_link(a["supersedes"])]
        out += ["", "## Context", "", a["context"], "", "## Decision", "", a["decision"], "", "## Consequences", ""]
        out += ["- " + c for c in a["consequences"]]
        if a.get("fence"):
            out += ["", "Release-note template for ledger schema changes:", "", "```markdown", "## Assumptions", "",
                    "- **A-99** <what this change relies on>", "```"]
        if a["assumptions"]:
            out += ["", "## Assumptions", ""]
            for s in a["assumptions"]:
                line = s.get("raw") or ("- **A-%d** %s" % (s["aid"], s["text"]))
                if not s.get("raw"):
                    if s["needs"]:
                        line += " (needs %s)" % ", ".join("A-%d" % x for x in s["needs"])
                    if s["link"]:
                        line += " (%s)" % _link(s.get("ltext", "evidence"), s["link"], s.get("lstyle", "rel"))
                out.append(line)
        if a.get("verify"):
            out += ["", "## To verify", ""]
            for v in a["verify"]:
                out.append("- [%s] V-%d: %s%s" % ("x" if v["done"] else " ", v["vid"], v["text"],
                                                   (" (" + _link("data", v["link"]) + ")") if v["link"] else ""))
        text = "\n".join(out) + "\n"
    else:
        st = a["status"]
        if st == "superseded":
            st = "superseded by ADR-%04d" % a["superseded_by"]
        fm = ["---", "status: " + st, "date: " + a["date"], "deciders: [%s]" % ", ".join(a["deciders"])]
        if a.get("depends"):
            fm.append("depends-on: [%s]" % ", ".join("ADR-%04d" % n for n in a["depends"]))
        fm.append("---")
        out = fm + ["", "# " + a["title"], "", "## Context and Problem Statement", "", a["context"]]
        if a.get("supersedes"):
            out += ["", "This replaces " + adr_link(a["supersedes"]) + "."]
        out += ["", "## Considered Options", ""] + ["* " + o for o in a["options"]]
        out += ["", "## Decision Outcome", "", 'Chosen option: "%s", because %s' % (a["chosen"], a["decision"]) if a["chosen"]
                else "Not decided yet: " + a["decision"]]
        out += ["", "### Consequences", ""] + ["* " + c for c in a["consequences"]]
        if a["assumptions"]:
            out += ["", "## Assumptions", ""]
            for s in a["assumptions"]:
                line = "* A-%d: %s" % (s["aid"], s["text"])
                if s["needs"]:
                    line += " — needs %s" % ", ".join("A-%d" % x for x in s["needs"])
                if s["link"]:
                    line += "; evidence: " + _link(s.get("ltext", "evidence"), s["link"], s.get("lstyle", "rel"))
                out.append(line)
        if a.get("verify"):
            out += ["", "## To verify", ""]
            for v in a["verify"]:
                out.append("- [%s] V-%d: %s%s" % ("x" if v["done"] else " ", v["vid"], v["text"],
                                                   ("; " + _link("data", v["link"])) if v["link"] else ""))
        text = "\n".join(out) + "\n"
    if a.get("crlf"):
        text = text.replace("\n", "\r\n")
    return text


def epoch(day, hour=10, minute=0):
    d = datetime.datetime.strptime(day, "%Y-%m-%d").replace(hour=hour, minute=minute,
                                                              tzinfo=datetime.timezone(datetime.timedelta(hours=1)))
    return int(d.timestamp())


class Stream:
    """Writes a git fast-import stream. Commits are (ref, who, when, msg, ops); ops ('M', path, bytes) | ('D', path) |
    ('R', old, new). The first commit of a ref names its parent with from_mark."""

    def __init__(self, path):
        self.f = open(path, "wb")
        self.f.write(b"feature done\n")
        self.mark = 0
        self.log = []      # (mark, ref, epoch, msg, ops)

    def commit(self, ref, who, when, msg, ops, from_mark=None):
        self.mark += 1
        name, email = who
        w = self.f.write
        w(b"commit %s\nmark :%d\n" % (ref.encode(), self.mark))
        sig = ("%s <%s> %d %s\n" % (name, email, when, TZ)).encode()
        w(b"author " + sig + b"committer " + sig)
        m = msg.encode()
        w(b"data %d\n%s\n" % (len(m), m))
        if from_mark:
            w(b"from :%d\n" % from_mark)
        for op in ops:
            if op[0] == "M":
                data = op[2] if isinstance(op[2], bytes) else op[2].encode()
                w(b"M 100644 inline %s\ndata %d\n%s\n" % (op[1].encode(), len(data), data))
            elif op[0] == "D":
                w(b"D %s\n" % op[1].encode())
            else:
                w(b"R %s %s\n" % (op[1].encode(), op[2].encode()))
        w(b"\n")
        self.log.append((self.mark, ref, when, msg, ops))
        return self.mark

    def close(self):
        self.f.write(b"done\n")
        self.f.close()
