"""Minimal git object store and pack writer (stdlib only). Writes bare repositories that `git cat-file --batch` reads:
HEAD, config, loose refs under refs/, one pack (+ .idx v2) per repository. Byte-for-byte deterministic for a given
Python zlib (level 6). Tree entries can carry any name bytes (the hostile corpus needs `..`, `.git`, newlines)."""
import hashlib, os, struct, zlib

TYPES = {"commit": 1, "tree": 2, "blob": 3, "tag": 4}


def oid_of(kind, data):
    return hashlib.sha1(b"%s %d\0" % (kind.encode(), len(data)) + data).hexdigest()


class Store:
    """oid -> (kind, data) in insertion order (pack order)."""

    def __init__(self):
        self.objs = {}

    def put(self, kind, data):
        o = oid_of(kind, data)
        if o not in self.objs:
            self.objs[o] = (kind, data)
        return o

    def blob(self, data):
        return self.put("blob", data if isinstance(data, bytes) else data.encode())

    def tree(self, entries):
        """entries: list of (mode str, name bytes|str, oid hex). Sorted the way git sorts (dirs as name + '/')."""
        es = [(m, n.encode() if isinstance(n, str) else n, o) for m, n, o in entries]
        es.sort(key=lambda e: e[1] + (b"/" if e[0] == "40000" else b""))
        body = b"".join(m.encode() + b" " + n + b"\0" + bytes.fromhex(o) for m, n, o in es)
        return self.put("tree", body)

    def commit(self, tree, parents, author, committer, when, cwhen, tz, msg):
        lines = [f"tree {tree}"] + [f"parent {p}" for p in parents]
        lines += [f"author {author} {when} {tz}", f"committer {committer} {cwhen} {tz}", "", msg]
        return self.put("commit", ("\n".join(lines) + "\n").encode())

    def tag(self, target, name, tagger, when, tz, msg):
        body = f"object {target}\ntype commit\ntag {name}\ntagger {tagger} {when} {tz}\n\n{msg}\n"
        return self.put("tag", body.encode())

    def tree_from_files(self, files):
        """files: {path str: (mode, bytes)} -> root tree oid (nested trees built from '/' paths)."""
        root = {}
        for p, (mode, data) in files.items():
            parts = p.split("/")
            d = root
            for seg in parts[:-1]:
                d = d.setdefault(seg, {})
            d[parts[-1]] = (mode, data)

        def build(d):
            es = []
            for name, v in d.items():
                if isinstance(v, dict):
                    es.append(("40000", name, build(v)))
                else:
                    mode, data = v
                    if mode == "160000":
                        es.append((mode, name, data))  # gitlink: data is the commit oid
                    else:
                        es.append((mode, name, self.blob(data)))
            return self.tree(es)
        return build(root)


def _hdr(t, size):
    b = (t << 4) | (size & 15)
    size >>= 4
    out = bytearray()
    while size:
        out.append(b | 0x80)
        b = size & 0x7F
        size >>= 7
    out.append(b)
    return bytes(out)


def write_pack(path_dir, oids, store):
    """Write pack + idx for the given oids (order kept). Returns the pack name hex."""
    os.makedirs(path_dir, exist_ok=True)
    tmp = os.path.join(path_dir, "tmp.pack")
    h = hashlib.sha1()
    ents = []
    off = 0
    with open(tmp, "wb") as f:
        head = b"PACK" + struct.pack(">II", 2, len(oids))
        f.write(head); h.update(head); off = len(head)
        for o in oids:
            kind, data = store.objs[o]
            rec = _hdr(TYPES[kind], len(data)) + zlib.compress(data, 6)
            f.write(rec); h.update(rec)
            ents.append((bytes.fromhex(o), zlib.crc32(rec) & 0xFFFFFFFF, off))
            off += len(rec)
        trailer = h.digest()
        f.write(trailer)
    assert off < 2 ** 31
    name = trailer.hex()
    os.replace(tmp, os.path.join(path_dir, f"pack-{name}.pack"))
    ents.sort()
    ih = hashlib.sha1()
    fan = [0] * 256
    for s, _c, _o in ents:
        fan[s[0]] += 1
    acc, fanout = 0, []
    for c in fan:
        acc += c
        fanout.append(acc)
    with open(os.path.join(path_dir, f"pack-{name}.idx"), "wb") as f:
        def w(b):
            f.write(b); ih.update(b)
        w(b"\377tOc" + struct.pack(">I", 2))
        w(struct.pack(">256I", *fanout))
        for s, _c, _o in ents:
            w(s)
        w(b"".join(struct.pack(">I", c) for _s, c, _o in ents))
        w(b"".join(struct.pack(">I", o) for _s, _c, o in ents))
        w(trailer)
        f.write(ih.digest())
    return name


def write_repo(root, store, refs, head="refs/heads/main", oids=None, packed=False):
    """A bare repository at root: HEAD, config, loose refs (or packed-refs), one pack holding `oids` (default: every
    object)."""
    os.makedirs(root, exist_ok=True)
    if packed:
        os.makedirs(os.path.join(root, "refs", "heads"), exist_ok=True)
        os.makedirs(os.path.join(root, "refs", "tags"), exist_ok=True)
        with open(os.path.join(root, "packed-refs"), "w") as f:
            f.write("# pack-refs with: peeled fully-peeled sorted \n")
            for ref, o in sorted(refs.items()):
                f.write(f"{o} {ref}\n")
        refs = {}
    with open(os.path.join(root, "HEAD"), "w") as f:
        f.write(f"ref: {head}\n")
    with open(os.path.join(root, "config"), "w") as f:
        f.write("[core]\n\trepositoryformatversion = 0\n\tfilemode = true\n\tbare = true\n")
    for ref, o in sorted(refs.items()):
        p = os.path.join(root, *ref.split("/"))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w") as f:
            f.write(o + "\n")
    write_pack(os.path.join(root, "objects", "pack"), list(store.objs) if oids is None else oids, store)


def reachable(store, tips):
    """Every oid reachable from tips (commits/tags), in a deterministic order: commits, then their trees and blobs."""
    seen, order, stack = set(), [], list(reversed(tips))
    while stack:
        o = stack.pop()
        if o in seen or o not in store.objs:
            continue
        seen.add(o)
        order.append(o)
        kind, data = store.objs[o]
        if kind == "tag":
            stack.append(data.split(b"\n", 1)[0].split()[1].decode())
        elif kind == "commit":
            ls = data.split(b"\n\n", 1)[0].split(b"\n")
            for ln in reversed(ls):
                k, v = ln.split(b" ", 1)
                if k in (b"tree", b"parent"):
                    stack.append(v.decode())
        elif kind == "tree":
            for mode, _name, eo in parse_tree(data):
                if mode != b"160000":
                    stack.append(eo)
    return order


def parse_tree(data):
    i, out = 0, []
    while i < len(data):
        sp = data.index(b" ", i)
        nul = data.index(b"\0", sp)
        out.append((data[i:sp], data[sp + 1:nul], data[nul + 1:nul + 21].hex()))
        i = nul + 21
    return out
