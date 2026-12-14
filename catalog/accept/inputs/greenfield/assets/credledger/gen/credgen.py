"""Generate credledger samples/, check_inputs/ and truth/ (run from the assets folder: python3 -I gen/credgen.py).
`--big DIR` writes the s8 legacy monorepo mirror instead (about 2 minutes, ~0.9 GB)."""
import io, json, lzma, os, random, shutil, sys, tarfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__))))
import credgit as G           # noqa: E402
import credmodel as M         # noqa: E402
from credworld import RB, Secrets, People, ts, prose, code, envfile  # noqa: E402

S, CI, T = "samples", "check_inputs", "truth"
REG = {}                       # relative mirror path -> M.Repo
ORG = {}                       # relative mirror path -> org
INDEX = {}


def w(path, data):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "wb") as f:
        f.write(data if isinstance(data, bytes) else data.encode())


def tw(name, data):
    w(os.path.join(T, name), data)


def put(rel, rb, org="tor", head="refs/heads/main", objs=None, packed=False):
    refs = rb.refs() if isinstance(rb, RB) else rb[1]
    store = rb.s if isinstance(rb, RB) else rb[0]
    oids = rb.objects() if (isinstance(rb, RB) and objs is None) else objs
    shutil.rmtree(rel, ignore_errors=True)
    G.write_repo(rel, store, refs, head=head, oids=oids)
    name = os.path.basename(rel)[:-4]
    if org == "mtl":
        name = "mtl/" + name
    REG[rel] = M.Repo(name, store, refs, head=head, objs=oids)
    ORG[rel] = org
    return REG[rel]


# ====================================================================== the twelve sample mirrors
CODEOWNERS_PAY = """# payments-api owners (platform keeps the defaults)
*                         @quillfern/payments-core
/config/                  @quillfern/platform @quillfern/payments-core
*.env                     @quillfern/platform
/src/webhooks/            @quillfern/payments-core tomasz.novak@quillfern.example
docs/*                    @quillfern/tech-writing
**/fixtures               @quillfern/qa
/deploy/                  @quillfern/sre
"""


def template_history(rb, sec, r, start):
    """svc-template: the service template every new service is forked from (14 commits)."""
    t = start
    files = {
        ".github/CODEOWNERS": "*  @quillfern/platform\n/deploy/  @quillfern/sre\n",
        "README.md": "# Service template\n\n" + prose(r, 6),
        "src/app/main.py": code(r, 18),
        "src/app/health.py": code(r, 8),
        "config/dev.env": envfile(r),
        "deploy/values.yaml": "replicas: 2\nimage: svc\nregion: ca-central\n",
        "tests/test_health.py": code(r, 10),
    }
    rb.commit("main", files, 0, t, "Service template")
    tok = sec.svc()
    INDEX["template_svc_token"] = M.cred_id(tok)
    t += 86400 * 3
    rb.commit("main", {"config/dev.env": envfile(r, [(2, f"SVC_TOKEN={tok}")])}, 1, t, "Wire the service token for local dev")
    for i in range(5):
        t += 86400 * r.randint(2, 9)
        p = r.choice(["src/app/main.py", "src/app/health.py", "README.md", "tests/test_health.py"])
        rb.commit("main", {p: code(r, 14 + i)}, r.randint(0, 5), t, f"Template: {r.choice(['tidy', 'logging', 'retries', 'docs'])}")
    t += 86400 * 4
    rb.commit("main", {"config/dev.env": envfile(r)}, 2, t, "Remove the token from dev.env (use the vault agent)")
    for i in range(5):
        t += 86400 * r.randint(3, 12)
        p = r.choice(["src/app/main.py", "deploy/values.yaml", "README.md"])
        rb.commit("main", {p: code(r, 12 + i) if p.endswith(".py") else prose(r, 3)}, r.randint(0, 5), t, "Template update")
    rb.tag("template-v1", 0, t + 3600)
    return t


def build_samples(people):
    sec = Secrets(5001)
    r = random.Random(5002)
    store = G.Store()
    out = {}
    plant = {}

    # svc-template + two forks
    tpl = RB(store, "svc-template", people)
    t0 = template_history(tpl, sec, r, M_ts(2024, 2, 5))
    out["svc-template"] = tpl

    # payments-api
    rb = RB(store, "payments-api", people)
    t = M_ts(2024, 3, 4, 9, 30)
    rb.commit("main", {".github/CODEOWNERS": CODEOWNERS_PAY, "README.md": "# payments-api\n\n" + prose(r, 8),
                       "src/api/routes.py": code(r, 30), "src/api/models.py": code(r, 20),
                       "config/staging.env": envfile(r), "docs/runbook.md": prose(r, 10),
                       "tests/fixtures/cards.json": '{"cards": []}\n', "deploy/values-prod.yaml": "replicas: 6\n"},
              3, t, "payments-api: first import")
    live = sec.pgw_live()
    plant["pay_live"] = live
    t += 86400 * 6
    rb.commit("main", {"config/prod.env": envfile(r, [(3, f"PGW_API_KEY={live}")])}, 4, t, "Prod config for the gateway")
    for i in range(4):
        t += 86400 * r.randint(2, 6)
        rb.commit("main", {"src/api/routes.py": code(r, 30 + i)}, r.randint(0, 9), t, "routes: " + r.choice(["refunds", "payouts", "retry", "idempotency"]))
    rb.branch("webhooks")
    hook = sec.hook()
    plant["pay_hook"] = hook
    tb = t + 3600 * 5
    rb.commit("webhooks", {"src/webhooks/verify.py": code(r, 12) + f'SIGNING_SECRET = "{hook}"\n'}, 5, tb, "Verify gateway webhooks")
    tb += 86400
    rb.commit("webhooks", {"src/webhooks/handler.py": code(r, 16)}, 5, tb, "Webhook handler")
    t += 86400 * 2
    rb.commit("main", {"docs/runbook.md": prose(r, 12)}, 6, t, "Runbook: on-call")
    t += 86400 * 2
    rb.merge("main", "webhooks", 4, t)
    test_key = sec.pgw_test()
    plant["pay_test"] = test_key
    t += 86400 * 3
    rb.commit("main", {"tests/fixtures/gateway.py": f'TEST_KEY = "{test_key}"  # credl:allow sandbox key for tests\n' + code(r, 6)},
              7, t, "Gateway sandbox fixture")
    t += 86400 * 9
    rb.commit("main", {"config/prod.env": envfile(r, [(1, "PGW_API_KEY=${vault:payments/pgw}")])}, 3, t,
              "Move the gateway key to the vault")
    rb.tag("v1.4.0", 3, t + 600)
    t += 86400 * 5
    rb.commit("main", {"src/api/models.py": code(r, 24)}, 8, t, "models: currency")
    out["payments-api"] = rb

    # ledger-sync: password added, removed, reverted (re-added), then moved config/ -> deploy/
    rb = RB(store, "ledger-sync", people)
    t = M_ts(2024, 4, 15, 14)
    rb.commit("main", {"CODEOWNERS": "*  @quillfern/ledger\n/deploy/ @quillfern/sre\n", "README.md": prose(r, 5),
                       "src/sync/job.py": code(r, 25)}, 9, t, "ledger-sync")
    pw = sec.dbpw()
    plant["ledger_pw"] = pw
    t += 86400 * 2
    rb.commit("main", {"config/compose.yml": f"services:\n  sync:\n    environment:\n      LEDGERDB_PASSWORD: \"{pw}\"\n      LEDGERDB_HOST: ledgerdb\n"},
              10, t, "Compose for local runs")
    t += 86400 * 4
    rb.commit("main", {"config/compose.yml": "services:\n  sync:\n    environment:\n      LEDGERDB_HOST: ledgerdb\n"}, 11, t, "Drop the password")
    t += 86400 * 1
    rb.commit("main", {"config/compose.yml": f"services:\n  sync:\n    environment:\n      LEDGERDB_PASSWORD: \"{pw}\"\n      LEDGERDB_HOST: ledgerdb\n"},
              10, t, "Revert \"Drop the password\"")
    t += 86400 * 6
    rb.commit("main", {"config/compose.yml": None,
                       "deploy/compose.yml": f"services:\n  sync:\n    environment:\n      LEDGERDB_PASSWORD: \"{pw}\"\n      LEDGERDB_HOST: ledgerdb\n"},
              12, t, "Move compose under deploy/")
    for i in range(3):
        t += 86400 * r.randint(3, 8)
        rb.commit("main", {"src/sync/job.py": code(r, 25 + i)}, r.randint(9, 14), t, "job: batching")
    out["ledger-sync"] = rb

    # card-vault-proxy: svc token in a script; a force-pushed branch left a live key in the pack only
    rb = RB(store, "card-vault-proxy", people)
    t = M_ts(2024, 5, 6, 11)
    rb.commit("main", {".github/CODEOWNERS": "* @quillfern/identity\n/scripts/ @quillfern/sre\n",
                       "src/proxy.ts": code(r, 30, "ts"), "README.md": prose(r, 4)}, 13, t, "card-vault-proxy")
    tok = sec.svc()
    plant["proxy_svc"] = tok
    t += 86400 * 3
    rb.commit("main", {"scripts/smoke.sh": f"#!/bin/sh\nexport SVC_TOKEN={tok}\ncurl_not_used=1\n"}, 13, t, "Smoke script")
    rb.branch("hotfix")
    ghost = sec.pgw_live()
    plant["proxy_ghost"] = ghost
    rb.commit("hotfix", {"src/keys.ts": f"export const KEY = '{ghost}';\n"}, 14, t + 7200, "hotfix (wrong key, force-pushed away)")
    rb.drop_branch("hotfix")
    for i in range(3):
        t += 86400 * r.randint(2, 7)
        rb.commit("main", {"src/proxy.ts": code(r, 30 + i, "ts")}, 13, t, "proxy: tokenisation")
    out["card-vault-proxy"] = rb

    # settlement-batch: the same live gateway key as payments-api
    rb = RB(store, "settlement-batch", people)
    t = M_ts(2024, 6, 3, 8)
    rb.commit("main", {".github/CODEOWNERS": "* @quillfern/ledger\njobs/ @quillfern/payments-core\n",
                       "jobs/settle.py": code(r, 22), "README.md": prose(r, 4)}, 9, t, "settlement-batch")
    t += 86400 * 2
    rb.commit("main", {"jobs/settle.env": envfile(r, [(0, f"PGW_API_KEY={live}")])}, 15, t, "Nightly settle job env")
    for i in range(3):
        t += 86400 * r.randint(3, 9)
        rb.commit("main", {"jobs/settle.py": code(r, 22 + i)}, 15, t, "settle: cut-off")
    out["settlement-batch"] = rb

    # fraud-rules: only an allowed sandbox key
    rb = RB(store, "fraud-rules", people)
    t = M_ts(2024, 7, 8, 13)
    rb.commit("main", {"CODEOWNERS": "* @quillfern/risk\n", "rules/velocity.yaml": "max_per_hour: 30\n",
                       "tests/sandbox.py": f'KEY = "{sec.pgw_test()}"  # credl:allow sandbox\n'}, 16, t, "fraud-rules")
    out["fraud-rules"] = rb

    # forks of the template
    for name, who in (("kyc-intake", 17), ("notifications", 18)):
        rb = RB(store, name, people, base=tpl)
        t = t0 + 86400 * (20 if name == "kyc-intake" else 35)
        rb.commit("main", {"README.md": f"# {name}\n\n" + prose(r, 5), ".github/CODEOWNERS":
                           f"*  @quillfern/{'identity' if name == 'kyc-intake' else 'platform'}\n/deploy/  @quillfern/sre\n"},
                  who, t, f"{name} from the template")
        if name == "notifications":
            nh = sec.hook()
            plant["notif_hook"] = nh
            t += 86400 * 2
            rb.commit("main", {"src/app/hooks.py": code(r, 6) + f'HOOK_SECRET = "{nh}"\n'}, who, t, "Outgoing hooks")
        for i in range(3):
            t += 86400 * r.randint(2, 6)
            rb.commit("main", {"src/app/main.py": code(r, 20 + i)}, who, t, f"{name}: feature")
        out[name] = rb

    # infra-terraform: password in tfvars, annotated tags
    rb = RB(store, "infra-terraform", people)
    t = M_ts(2024, 8, 12, 10)
    rb.commit("main", {"CODEOWNERS": "*  @quillfern/sre\n*.tfvars  @quillfern/sre @quillfern/ledger\n",
                       "main.tf": code(r, 20, "tf")}, 19, t, "infra")
    pw2 = sec.dbpw()
    plant["infra_pw"] = pw2
    t += 86400 * 5
    rb.commit("main", {"envs/prod.tfvars": f'region = "ca-central-1"\nLEDGERDB_PASSWORD = "{pw2}"\n'}, 19, t, "prod vars")
    rb.tag("infra-2024.08", 19, t + 60)
    t += 86400 * 10
    rb.commit("main", {"envs/prod.tfvars": 'region = "ca-central-1"\n'}, 20, t, "Password from the secret store")
    rb.tag("infra-2024.09", 19, t + 60)
    out["infra-terraform"] = rb

    # helm-charts: a branch that was never merged still holds a secret
    rb = RB(store, "helm-charts", people)
    t = M_ts(2024, 9, 2, 15)
    rb.commit("main", {".github/CODEOWNERS": "* @quillfern/sre\n", "charts/api/values.yaml": "replicas: 3\n"}, 21, t, "charts")
    rb.branch("try-prod-values")
    hk = sec.hook()
    plant["helm_hook"] = hk
    rb.commit("try-prod-values", {"charts/api/values-prod.yaml": f"webhook:\n  secret: {hk}\n"}, 22, t + 86400, "prod values (WIP)")
    t += 86400 * 4
    rb.commit("main", {"charts/api/values.yaml": "replicas: 4\n"}, 21, t, "more replicas")
    out["helm-charts"] = rb

    # data-pipelines: a binary file holding a token, a 2.3 MB export
    rb = RB(store, "data-pipelines", people)
    t = M_ts(2024, 10, 7, 9)
    big = ("merchant_id,amount,currency\n" + "".join(f"M{i % 997:05d},{(i * 37) % 10000}.{i % 100:02d},CAD\n" for i in range(130000))).encode()
    assert len(big) > M.MAX_BLOB
    rb.commit("main", {"CODEOWNERS": "* @quillfern/data-eng\n", "dags/settle.py": code(r, 18),
                       "exports/settlements-2024-09.csv": big,
                       "models/scorer.bin": b"\x00\x01QFM1" + f"pgw_live_{sec.body(28)}".encode() + bytes(range(256))},
              23, t, "pipelines")
    out["data-pipelines"] = rb

    # mobile-config: CRLF file with a token
    rb = RB(store, "mobile-config", people)
    t = M_ts(2024, 11, 4, 16)
    mt = sec.svc()
    plant["mobile_svc"] = mt
    rb.commit("main", {".github/CODEOWNERS": "* @quillfern/mobile\n",
                       "android/app.properties": f"api.base=quillfern\r\nsvc.token={mt}\r\nretry=3\r\n".encode()},
              24, t, "mobile config")
    out["mobile-config"] = rb
    return store, out, plant


def M_ts(*a):
    return ts(*a)


def gitleaks_report(repo, allow_ok=True):
    """What the CI's gitleaks (same rules, `credl:allow` unknown to it) reports: every added occurrence, merges skipped."""
    h = M.History([repo], allow=False)
    out = []
    for (rn, c, ct, email, path, line, ev, cid) in sorted(h.events, key=lambda e: (e[2], e[1], e[4])):
        if ev != "added":
            continue
        info = repo.commit_info(c)
        if len(info["parents"]) > 1:
            continue
        secret = h.secrets[cid]
        rule = next(rl for (ln, rl, s) in M.scan_blob(blob_at(repo, info["tree"], path), allow=False)[0] if s == secret)
        out.append({"Description": rule.replace("-", " "), "StartLine": line, "EndLine": line, "StartColumn": 1,
                    "EndColumn": 1 + len(secret), "Match": secret, "Secret": secret, "File": path, "SymlinkFile": "",
                    "Commit": c, "Entropy": 4.5, "Author": info["author"][0], "Email": info["author"][1],
                    "Date": M.dt.datetime.fromtimestamp(info["author"][2], M.dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "Message": "", "Tags": [], "RuleID": rule, "Fingerprint": f"{c}:{path}:{rule}:{line}"})
    return out


def blob_at(repo, tree, path):
    return repo.get(M.lookup(repo, tree, path))[1]


def dump_report(fs, crlf=False, bom=False):
    s = json.dumps(fs, indent=1) + "\n"
    if crlf:
        s = s.replace("\n", "\r\n")
    return ("﻿" if bom else "") + s


# ====================================================================== scenarios (model side)
class Scenario:
    """Runs a steps file the way the adapter does and gives every `show`."""

    def __init__(self, steps_text, allow=True):
        self.inv = M.Inventory(allow)
        self.allow = allow
        self.lines, self.last_scan_skips, self.hist, self.stats = [], [], None, {}
        self.scan_findings = set()
        for raw in steps_text.splitlines():
            if raw.strip() and not raw.startswith("#"):
                self.step(raw.split())

    def path(self, tok):
        return tok.replace("@s/", S + "/").replace("@ci/", CI + "/")

    def repos_in(self, d):
        d = self.path(d)
        if d in TARS:
            return TARS[d]
        return [REG[os.path.join(d, n)] for n in sorted(os.listdir(d)) if n.endswith(".git") and os.path.join(d, n) in REG]

    def step(self, a):
        v = a[0]
        inv = self.inv
        if v == "ingest":
            rel = self.path(a[2])
            text = open(self.path(a[1]), "rb").read().decode("utf-8", "replace")
            org = a[3] if len(a) > 3 else "tor"
            repo = REG[rel]
            inv.org_of[repo.name] = org
            line, _rc = inv.ingest(repo, text, org)
            self.lines.append(line)
        elif v == "consumers":
            rows = [x.split(",") for x in open(self.path(a[1])).read().splitlines()[1:] if x]
            self.lines.append(inv.set_consumers([(c, s, int(t)) for c, s, t in rows]))
        elif v == "order":
            rows = [tuple(x.split(",")) for x in open(self.path(a[1])).read().splitlines()[1:] if x]
            self.lines.append(inv.set_order(rows))
        elif v in ("scan", "scan-dir"):
            repos = [REG[self.path(a[1])]] if v == "scan" else self.repos_in(a[1])
            allf, alls = set(), []
            for repo in repos:
                f, sk = M.head_scan(repo, self.allow)
                secrets = {}
                if repo.refs.get(repo.head) in repo.objs:
                    files = []
                    c, _ = repo.peel(repo.refs[repo.head])
                    info = repo.commit_info(c)
                    repo.walk_tree(info["tree"], files, [])
                    secrets = M.secrets_in(repo, files, self.allow)
                    times = {cid: info["committer"][2] for cid in secrets}
                    inv.org_of[repo.name] = ORG.get(self.reg_key(repo), "tor")
                    inv.add_scan(repo, f, secrets, times, inv.org_of[repo.name])
                allf |= f
                alls += sk
            self.last_scan_skips = sorted(alls, key=lambda x: (x[0], x[1], x[2]))
            self.lines.append(f"scanned {len(repos)} repositories: {len(allf)} findings, {len(alls)} skipped")
        elif v == "history":
            repos = self.repos_in(a[1])
            h = M.History(repos, self.allow)
            self.hist = h
            for repo in repos:
                inv.org_of[repo.name] = ORG.get(self.reg_key(repo), "tor")
                inv.add_scan(repo, h.findings, h.secrets, h.first, inv.org_of[repo.name])
            self.stats = {"commits": h.commit_count, "trees": len(h.trees), "blobs": len(h.read)}
            self.lines.append(f"scanned {len(repos)} repositories, {h.commit_count} commits: {len(h.findings)} findings")
        elif v == "rotated":
            if a[1] not in inv.creds:
                self.lines.append(f"refused: unknown credential {a[1]}")
            else:
                inv.rotated[a[1]] = a[2]
                self.lines.append(f"rotated {a[1]} on {a[2]}")
        elif v == "breach":
            self.lines.append(inv.breach(a[1], a[2], a[3])[0])
        elif v == "report":
            self.lines.append(inv.report(a[1], a[2])[0])
        elif v == "purge":
            self.lines.append(inv.purge(a[1]))
        else:
            raise ValueError(a)

    def reg_key(self, repo):
        for k, v in REG.items():
            if v is repo:
                return k
        for k, lst in TARS.items():
            if repo in lst:
                return k
        return ""

    def show(self, what):
        k, _, arg = what.partition(":")
        if k == "lines":
            return "\n".join(self.lines) + "\n"
        if k == "list":
            return self.inv.list_csv()
        if k == "findings":
            return self.inv.findings_csv()
        if k == "plan":
            text, err = self.inv.plan()
            return text if text else err + "\n"
        if k == "status":
            return self.inv.status_csv()
        if k == "breaches":
            return self.inv.breach_csv(arg)
        if k == "trace":
            return M.trace_csv(self.hist.trace(arg))
        if k == "skips":
            return M.csv_text(["repo", "path", "reason"], [list(x) for x in self.last_scan_skips])
        if k == "stats":
            return str(self.stats[arg])
        raise ValueError(what)


TARS = {}


def scenario(name, steps, shows, allow_variants=False):
    """Write check_inputs/scen/NAME.txt and truth/NAME_<show>.{csv,txt}; with allow_variants also *_after_s7."""
    w(os.path.join(CI, "scen", name + ".txt"), steps)
    res = {}
    for allow, suf in ((True, ""), (False, "_after_s7")) if allow_variants else ((True, ""),):
        sc = Scenario(steps, allow)
        for sh in shows:
            out = sc.show(sh)
            fn = f"{name}_{sh.replace(':', '_')}{suf}" + (".txt" if sh.split(':')[0] in ("lines", "stats") else ".csv")
            if sh.split(":")[0] == "plan" and out.startswith("refused"):
                fn = fn[:-4] + ".txt"
            tw(fn, out)
            res[(sh, suf)] = out
        res["_sc" + suf] = sc
    return res


# ====================================================================== owners check repos
GH_PATTERNS = """# default\r
*                       @quillfern/platform\r
*.js                    @quillfern/web-tools\r
/build/logs/            @quillfern/sre\r
docs/*                  @quillfern/tech-writing\r
apps/                   @quillfern/apps\r
/apps/github\r
**/logs                 @quillfern/observability\r
/scripts/**/deploy.sh   @quillfern/sre alex.chen@quillfern.example\r
\\#notes.txt             @quillfern/odd\r
!keep.txt               @quillfern/never\r
[ab].txt                @quillfern/never\r
/config/                @quillfern/platform owner!\r
src/payments/           @quillfern/payments-core   # inline comment\r
/src/payments/legacy.py\r
LICENSE                 @Quillfern/Legal-Team\r
"""
GH_PATHS = ["README.md", "app.js", "src/ui/app.js", "build/logs/x.log", "docs/a.md", "docs/deep/b.md", "apps/x.py",
            "src/apps/y.py", "apps/github/z.py", "scripts/a/b/deploy.sh", "scripts/deploy.sh", "#notes.txt",
            "keep.txt", "a.txt", "config/x.env", "src/payments/api.py", "src/payments/legacy.py", "LICENSE", "logs",
            "src/logs/app/trace.txt", "docs"]
GL_OWNERS = """# Propriétaires — équipe de Montréal
* @bassin/plateforme

[Documentation] @bassin/redaction
docs/
*.md

^[Sécurité][2] @bassin/securite
config/
/secrets/ @bassin/securite @bassin/sre

[Facturation]
/src/billing/ @bassin/facturation/backend
/src/billing/legacy/

[documentation]
README.md @bassin/produit
"""
GL_PATHS = ["README.md", "docs/guide.md", "config/app.yml", "secrets/k.env", "src/billing/a.py",
            "src/billing/legacy/old.py", "src/billing/legacy/notes.md", "src/api/x.py", "docs/fr/guide.md"]


def build_owner_repos(people):
    store = G.Store()
    r = random.Random(77)
    specs = {
        "gh-precedence": {".github/CODEOWNERS": "* @quillfern/identity\n", "CODEOWNERS": "* @quillfern/platform\n",
                          "docs/CODEOWNERS": "* @quillfern/tech-writing\n"},
        "gh-patterns": {"CODEOWNERS": GH_PATTERNS},
        "gh-docs": {"docs/CODEOWNERS": "*.py @quillfern/payments-core\n/README.md @quillfern/tech-writing\n"},
        "gh-none": {"README.md": "no owners here\n"},
    }
    out = {}
    for name, files in specs.items():
        rb = RB(store, name, people)
        fs = {"src/main.py": code(r, 5)}
        fs.update(files)
        rb.commit("main", fs, 2, ts(2025, 1, 10), "owners")
        rel = os.path.join(CI, "owners", name + ".git")
        put(rel, rb)
        paths = GH_PATHS if name != "gh-precedence" else ["README.md", "src/main.py", "docs/x.md"]
        if name == "gh-docs":
            paths = ["README.md", "src/main.py", "lib/x.py", "docs/README.md"]
        if name == "gh-none":
            paths = ["README.md", "src/main.py"]
        w(os.path.join(CI, "owners", name + ".paths"), "\n".join(paths) + "\n")
        co = M.codeowners_of(REG[rel])
        tw(f"s1_owners_{name}.csv", M.csv_text(["path", "owners"], [[p, M.owner_str(co.owners(p))] for p in paths]))
        out[name] = rb
    return out


# ====================================================================== hostile corpus
def hostile(people, folder, seed, persona=False):
    sec = Secrets(seed)
    r = random.Random(seed)
    store = G.Store()
    made = {}

    def repo(name, tree, extra_objs=(), refs=None, head_missing=False):
        a = people[3]
        c = store.commit(tree, [], a, a, ts(2025, 3, 3) + len(made) * 3600, ts(2025, 3, 3) + len(made) * 3600,
                         "-0500", f"{name}: imported from the forensics share")
        rfs = refs or {"refs/heads/main": c}
        objs = G.reachable(store, list(rfs.values())) + list(extra_objs)
        objs = [o for o in dict.fromkeys(objs) if o in store.objs]
        if head_missing:
            objs = [o for o in objs if o != c]
        rel = os.path.join(folder, name + ".git")
        put(rel, (store, rfs), objs=objs)
        made[name] = rel

    def ok_file():
        return ("100644", "ok.env", store.blob(f"SVC_TOKEN={sec.svc()}\n"))

    def tree(entries):
        return store.tree(entries)

    if folder.endswith("names") or persona:
        repo("dotdot", tree([("40000", "..", tree([("100644", "prod.env", store.blob(f"PGW_API_KEY={sec.pgw_live()}\n"))])), ok_file()]))
        repo("dotgit", tree([("40000", ".GIT", tree([("100644", "config", store.blob(f"key={sec.pgw_live()}\n"))])),
                             ("100644", ".git", store.blob(f"{sec.hook()}\n")), ok_file()]))
        if not persona:
            repo("backslash", tree([("100644", b"..\\..\\etc\\passwd", store.blob(f"{sec.hook()}\n")), ok_file()]))
            repo("newline-name", tree([("100644", b"prod\n.env", store.blob(f"x=1\nPGW_API_KEY={sec.pgw_live()}\n")), ok_file()]))
            inner = tree([("100644", "hooks.py", store.blob(f"S = '{sec.hook()}'\n"))])
            repo("latin1-name", tree([("40000", b"caf\xe9", inner),
                                      ("40000", "données", tree([("100644", "clé.env", store.blob(f"LEDGERDB_PASSWORD={sec.dbpw()}\n"))]))]))
            deep = store.tree([("100644", "key.env", store.blob(f"PGW_API_KEY={sec.pgw_live()}\n"))])
            for i in range(30, 0, -1):
                deep = store.tree([("40000", f"d{i:02d}", deep)])
            ok = store.tree([("100644", "ok.env", store.blob(f"PGW_API_KEY={sec.pgw_live()}\n"))])
            for i in range(19, 0, -1):
                ok = store.tree([("40000", f"e{i:02d}", ok)])
            repo("deep", store.tree([("40000", "d", deep), ("40000", "e", ok)]))
            filler = store.blob("placeholder\n")
            ents = [("100644", f"f{i:05d}.txt", filler) for i in range(20000)]
            ents.append(("100644", "f12345.env", store.blob(f"HOOK={sec.hook()}\n")))
            ents = [e for e in ents if e[1] != "f12345.txt"]
            repo("wide", tree([("40000", "gen", tree(ents))]))
    if folder.endswith("objects") or persona:
        hb = ("PGW_API_KEY=" + sec.pgw_live() + "\n" + "x" * 99 + "\n") * 1
        huge = (hb + ("row,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0\n" * 50000)).encode()
        assert len(huge) > M.MAX_BLOB
        repo("huge-blob", tree([("100644", "dump.sql", store.blob(huge)), ok_file()]))
        repo("binary", tree([("100644", "keystore.p12", store.blob(b"\x30\x82\x00\x00" + f"{sec.pgw_live()}".encode() + b"\x00" * 64)), ok_file()]))
        if not persona:
            repo("symlink", tree([("120000", "prod.env", store.blob("/etc/passwd")),
                                  ("120000", "key", store.blob(f"/vault/{sec.pgw_live()}")), ok_file()]))
            repo("submodule", tree([("160000", "vendor/lib", "ab" * 20), ok_file()]))
            missing_blob = G.oid_of("blob", b"never stored\n")
            repo("missing-blob", tree([("100644", "gone.env", missing_blob), ok_file()]))
            mt = store.tree([("100644", "a.env", store.blob(f"PGW_API_KEY={sec.pgw_live()}\n"))])
            t = tree([("40000", "lost", mt), ok_file()])
            a = people[3]
            c = store.commit(t, [], a, a, ts(2025, 3, 4), ts(2025, 3, 4), "-0500", "missing tree")
            objs = [o for o in G.reachable(store, [c]) if o != mt and o not in {x for x in G.reachable(store, [mt])}]
            rel = os.path.join(folder, "missing-tree.git")
            put(rel, (store, {"refs/heads/main": c}), objs=objs + [store.blob(f"SVC_TOKEN={sec.svc()}\n")][:0])
            made["missing-tree"] = rel
            repo("bad-head", tree([ok_file()]), head_missing=True)
    if folder.endswith("content") or persona:
        lk = sec.pgw_live()
        ok2 = sec.pgw_live()
        repo("long-line", tree([("100644", "bundle.min.js", store.blob("var a=1;" + "x" * 50000 + f"k='{lk}';\nconst b='{ok2}';\n"))]))
        if not persona:
            repo("crlf", tree([("100644", "win.env", store.blob(f"A=1\r\nPGW_API_KEY={sec.pgw_live()}\r\nB=2\r\nqhs={sec.hook()}\r\n".encode()))]))
            ak = sec.pgw_live()
            repo("allow", tree([("100644", "tests.py", store.blob(f'K = "{ak}"  # credl:allow fixture\nT = "{sec.pgw_test()}"  # credl:allow\n')),
                                ("100644", "prod.env", store.blob(f"PGW_API_KEY={ak}\n"))]))
            k1, k2 = sec.pgw_live(), sec.hook()
            repo("multi", tree([("100644", "mix.txt", store.blob(
                f"both {k1} and {k2}\nglued x{sec.pgw_live()}\n({sec.pgw_live()})\nLEDGERDB_PASSWORD=\"{sec.dbpw()}\"\n"
                f"LEDGERDB_PASSWORD=short-11chr\nLEDGERDB_PASSWORD : {sec.dbpw()}\n"))]))
            repo("bom", tree([("100644", "app.env", store.blob(b"\xef\xbb\xbfLEDGERDB_PASSWORD=" + sec.dbpw().encode() + b"\n"))]))
            repo("bad-utf8", tree([("100644", "blob.txt", store.blob(b"\xff\xfe junk " + sec.hook().encode() + b" \xc3\x28 tail\n"))]))
    return made


def hostile_reports():
    d = os.path.join(CI, "hostile-reports")
    sec = Secrets(9100)
    good = lambda k, f="config/a.env": {"RuleID": "pgw-live-key", "File": f, "StartLine": 3, "Commit": "", "Secret": k,  # noqa: E731
                                        "Date": "2025-03-01T12:00:00Z", "Email": "x@quillfern.example"}
    files = {
        "01-empty.json": "",
        "02-not-json.json": "<<gitleaks crashed>>\n",
        "03-object.json": json.dumps({"findings": []}),
        "04-deep.json": "[" * 100000 + "]" * 100000,
        "05-no-secret.json": json.dumps([good(sec.pgw_live()), {k: v for k, v in good("x").items() if k != "Secret"}]),
        "06-line-zero.json": json.dumps([dict(good(sec.pgw_live()), StartLine=0)]),
        "07-line-string.json": json.dumps([dict(good(sec.pgw_live()), StartLine="3")]),
        "08-secret-number.json": json.dumps([dict(good(sec.pgw_live()), Secret=12345)]),
        "09-no-date.json": json.dumps([dict(good(sec.pgw_live()), Date="yesterday")]),
        "10-traversal-path.json": json.dumps([good(sec.pgw_live(), "../../../../etc/passwd")]),
        "11-empty-array.json": "[]",
        "12-nul-bytes.json": "[\0\0\0]",
        "13-ok.json": json.dumps([good(sec.pgw_live(), "deploy/prod.env"), good(sec.pgw_live(), "deploy/prod.env")]),
    }
    steps = []
    for n, txt in files.items():
        w(os.path.join(d, n), txt)
        steps.append(f"ingest @ci/hostile-reports/{n} @s/mirrors/payments-api.git")
    return "\n".join(steps) + "\n"


# ====================================================================== fleet
def build_fleet(people, samples_store, samples):
    """300 mirrors: the 12 samples + 230 forks of svc-template + 58 standalone services."""
    r = random.Random(4242)
    sec = Secrets(4243)
    store = samples_store
    repos = dict(samples)
    names = set(repos)
    words = ["pay", "card", "ledger", "risk", "kyc", "auth", "rate", "fx", "loyalty", "dispute", "refund", "report",
             "merchant", "device", "notify", "audit", "limits", "terminal", "statement", "tax", "invoice", "bank"]
    suffix = ["api", "worker", "svc", "batch", "sync", "gateway", "jobs", "adapter", "cli", "proxy"]
    tpl = samples["svc-template"]
    while len(names) < 300:
        nm = f"{r.choice(words)}-{r.choice(words)}-{r.choice(suffix)}"
        if nm in names:
            continue
        names.add(nm)
        fork = len(names) <= 242
        rb = RB(store, nm, people, base=tpl if fork else None)
        t = ts(2024, 3, 1) + r.randint(0, 600) * 86400
        team = r.choice(["payments-core", "ledger", "identity", "platform", "risk", "data-eng", "mobile"])
        base_files = {".github/CODEOWNERS": f"*  @quillfern/{team}\n/deploy/  @quillfern/sre\n", "README.md": f"# {nm}\n"}
        if not fork:
            base_files.update({"src/index.ts": code(r, 12, "ts"), "package.json": '{"name": "%s"}\n' % nm})
        rb.commit("main", base_files, r.randint(0, 29), t, f"{nm}: start")
        planted = None
        n = r.randint(2, 7)
        for i in range(n):
            t += 86400 * r.randint(1, 20)
            ch = {}
            if planted is None and r.random() < 0.3:
                kind = r.choice(["pgw_live", "hook", "svc", "dbpw", "pgw_test"])
                s = getattr(sec, kind)()
                path = r.choice(["config/prod.env", "deploy/values-prod.yaml", "scripts/run.sh", "tests/fixture.py"])
                line = {"pgw_live": f"PGW_API_KEY={s}", "hook": f"HOOK_SECRET={s}", "svc": f"SVC_TOKEN={s}",
                        "dbpw": f"LEDGERDB_PASSWORD={s}", "pgw_test": f'KEY = "{s}"  # credl:allow sandbox'}[kind]
                ch[path] = envfile(r, [(r.randint(0, 3), line)])
                planted = (path, i)
            elif planted is not None and planted[1] < i and r.random() < 0.3:
                ch[planted[0]] = envfile(r)
                planted = (planted[0], 99)
            else:
                p = r.choice(["src/app/main.py", "README.md", "src/app/extra.py"] if fork else ["src/index.ts", "README.md"])
                ch[p] = code(r, r.randint(6, 20), "py" if p.endswith(".py") else "ts") if not p.endswith(".md") else prose(r, 3)
            rb.commit("main", ch, r.randint(0, 29), t, r.choice(["feature", "fix", "deps", "config", "docs"]))
        if r.random() < 0.2:
            rb.tag("v1.0.0", r.randint(0, 29), t + 60)
        repos[nm] = rb
    return repos


def det_tar_xz(path, root_dir, arc_root):
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w", format=tarfile.USTAR_FORMAT) as tf:
        def add(p, arc):
            ti = tf.gettarinfo(p, arc)
            ti.mtime = 1746316800
            ti.uid = ti.gid = 0
            ti.uname = ti.gname = ""
            ti.mode = 0o755 if ti.isdir() else 0o644
            if ti.isdir():
                tf.addfile(ti)
            else:
                with open(p, "rb") as f:
                    tf.addfile(ti, f)
        add(root_dir, arc_root)
        for d, dirs, fs in os.walk(root_dir):
            dirs.sort()
            for x in sorted(dirs):
                add(os.path.join(d, x), os.path.join(arc_root, os.path.relpath(os.path.join(d, x), root_dir)))
            for x in sorted(fs):
                add(os.path.join(d, x), os.path.join(arc_root, os.path.relpath(os.path.join(d, x), root_dir)))
    w(path, lzma.compress(buf.getvalue(), preset=9 | lzma.PRESET_EXTREME))


# ====================================================================== the s8 monorepo (streamed)
class BigPack:
    def __init__(self, root):
        self.root = root
        os.makedirs(os.path.join(root, "objects", "pack"), exist_ok=True)
        self.tmp = os.path.join(root, "objects", "pack", "tmp.pack")
        self.f = open(self.tmp, "wb")
        self.f.write(b"PACK" + G.struct.pack(">II", 2, 0))
        self.off = 12
        self.ents = []
        self.seen = set()

    def put(self, kind, data):
        o = G.oid_of(kind, data)
        if o in self.seen:
            return o
        self.seen.add(o)
        rec = G._hdr(G.TYPES[kind], len(data)) + G.zlib.compress(data, 6)
        self.f.write(rec)
        self.ents.append((bytes.fromhex(o), G.zlib.crc32(rec) & 0xFFFFFFFF, self.off))
        self.off += len(rec)
        return o

    def tree(self, entries):
        es = sorted(((m, n.encode(), o) for m, n, o in entries), key=lambda e: e[1] + (b"/" if e[0] == "40000" else b""))
        return self.put("tree", b"".join(m.encode() + b" " + n + b"\0" + bytes.fromhex(o) for m, n, o in es))

    def close(self, refs):
        self.f.close()
        with open(self.tmp, "r+b") as f:
            f.seek(8)
            f.write(G.struct.pack(">I", len(self.ents)))
        h = G.hashlib.sha1()
        with open(self.tmp, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 22), b""):
                h.update(chunk)
        trailer = h.digest()
        with open(self.tmp, "ab") as f:
            f.write(trailer)
        name = trailer.hex()
        pdir = os.path.join(self.root, "objects", "pack")
        for x in os.listdir(pdir):
            if x.startswith("pack-"):
                os.remove(os.path.join(pdir, x))
        os.replace(self.tmp, os.path.join(pdir, f"pack-{name}.pack"))
        self.ents.sort()
        fan = [0] * 256
        for s, _c, _o in self.ents:
            fan[s[0]] += 1
        acc, fanout = 0, []
        for c in fan:
            acc += c
            fanout.append(acc)
        ih = G.hashlib.sha1()
        with open(os.path.join(pdir, f"pack-{name}.idx"), "wb") as f:
            def wr(b):
                f.write(b); ih.update(b)
            wr(b"\377tOc" + G.struct.pack(">I", 2))
            wr(G.struct.pack(">256I", *fanout))
            for s, _c, _o in self.ents:
                wr(s)
            wr(b"".join(G.struct.pack(">I", c) for _s, c, _o in self.ents))
            wr(b"".join(G.struct.pack(">I", o) for _s, _c, o in self.ents))
            wr(trailer)
            f.write(ih.digest())
        with open(os.path.join(self.root, "HEAD"), "w") as f:
            f.write("ref: refs/heads/main\n")
        with open(os.path.join(self.root, "config"), "w") as f:
            f.write("[core]\n\trepositoryformatversion = 0\n\tfilemode = true\n\tbare = true\n")
        for ref, o in refs.items():
            p = os.path.join(self.root, *ref.split("/"))
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w") as f:
                f.write(o + "\n")


class MemPack:
    """Same interface as BigPack over a credgit.Store (for the committed small sample)."""

    def __init__(self):
        self.s = G.Store()

    def put(self, kind, data):
        return self.s.put(kind, data)

    def tree(self, entries):
        return self.s.tree(entries)


def monorepo(pk, groups, mods, subs, files, commits, seed):
    """ledger-core: groups x mods modules, each subs x files files; every commit rewrites one module.
    Returns (main tip, tag, findings set {(path, line, rule, cred)})."""
    r = random.Random(seed)
    sec = Secrets(seed + 1)
    people = People(seed + 2)
    alnum = "abcdefghijklmnopqrstuvwxyz0123456789 "
    found = set()
    state = {}       # (g, m, s) -> list of (oid, secret_info or None)
    sub_tree = {}
    mod_tree = {}
    grp_tree = {}
    plant_at = set(r.sample(range(commits), min(commits, 12)))

    table = bytes((alnum.encode() * 8)[:256])

    def content(path):
        n = r.randint(6, 10)
        raw = r.randbytes(n * 31).translate(table)
        return "".join(raw[i * 31:i * 31 + 30].decode() + "\n" for i in range(n))

    def build_sub(g, m, s, plant=None):
        ents, info = [], []
        for i in range(files):
            path = f"g{g:02d}/m{m:03d}/s{s}/f{i:03d}.cfg"
            txt = content(path)
            si = None
            if plant is not None and plant[0] == i:
                kind = plant[1]
                sv = getattr(sec, kind)()
                line = {"pgw_live": f"PGW_API_KEY={sv}", "hook": f"HOOK={sv}", "svc": f"TOKEN={sv}",
                        "dbpw": f"LEDGERDB_PASSWORD={sv}"}[kind]
                lines = txt.splitlines()
                at = r.randint(0, len(lines))
                lines.insert(at, line)
                txt = "\n".join(lines) + "\n"
                rule = {"pgw_live": "pgw-live-key", "hook": "hook-signing-secret", "svc": "svc-token",
                        "dbpw": "ledgerdb-password"}[kind]
                si = (at + 1, rule, M.cred_id(sv))
            o = pk.put("blob", txt.encode())
            ents.append(("100644", f"f{i:03d}.cfg", o))
            info.append((o, si))
        state[(g, m, s)] = info
        sub_tree[(g, m, s)] = pk.tree(ents)

    def record(g, m, s):
        for i, (o, si) in enumerate(state[(g, m, s)]):
            if si:
                found.add((f"g{g:02d}/m{m:03d}/s{s}/f{i:03d}.cfg",) + si)

    def rebuild_up(g, m):
        mod_tree[(g, m)] = pk.tree([("40000", f"s{s}", sub_tree[(g, m, s)]) for s in range(subs)])
        grp_tree[g] = pk.tree([("40000", f"m{mm:03d}", mod_tree[(g, mm)]) for mm in range(mods) if (g, mm) in mod_tree])

    def root():
        return pk.tree([("40000", f"g{g:02d}", grp_tree[g]) for g in range(groups)] +
                       [("100644", "README.md", pk.put("blob", b"# ledger-core (legacy monorepo)\n"))])

    for g in range(groups):
        for m in range(mods):
            for s in range(subs):
                build_sub(g, m, s)
            mod_tree[(g, m)] = pk.tree([("40000", f"s{s}", sub_tree[(g, m, s)]) for s in range(subs)])
        grp_tree[g] = pk.tree([("40000", f"m{mm:03d}", mod_tree[(g, mm)]) for mm in range(mods)])
    t = ts(2014, 6, 2, 9)
    a = people[0]
    tip = pk.put("commit", f"tree {root()}\nauthor {a} {t} {M_tzs(t)}\ncommitter {a} {t} {M_tzs(t)}\n\nImport ledger-core\n".encode())
    copied = False
    for k in range(commits):
        g, m = r.randrange(groups), r.randrange(mods)
        t += 3600 * r.randint(3, 60)
        plant = None
        if k in plant_at:
            plant = (r.randrange(files), r.choice(["pgw_live", "hook", "svc", "dbpw"]))
        ps = r.randrange(subs)
        for s in range(subs):
            build_sub(g, m, s, plant if s == ps else None)
            record(g, m, s)
        msg = f"m{m:03d}: rewrite"
        if plant and not copied:
            # copy the planted sub-directory into a sibling module: same tree at two paths
            g2, m2 = g, (m + 1) % mods
            sub_tree[(g2, m2, ps)] = sub_tree[(g, m, ps)]
            state[(g2, m2, ps)] = state[(g, m, ps)]
            for i, (o, si) in enumerate(state[(g, m, ps)]):
                if si:
                    found.add((f"g{g2:02d}/m{m2:03d}/s{ps}/f{i:03d}.cfg",) + si)
            rebuild_up(g2, m2)
            copied = True
            msg += f" (copy s{ps} into m{m2:03d})"
        rebuild_up(g, m)
        a = people[r.randrange(30)]
        tip = pk.put("commit", f"tree {root()}\nparent {tip}\nauthor {a} {t} {M_tzs(t)}\ncommitter {a} {t} {M_tzs(t)}\n\n{msg}\n".encode())
    tag = pk.put("tag", f"object {tip}\ntype commit\ntag frozen-2019\ntagger {people[0]} {t + 60} {M_tzs(t)}\n\nfrozen\n".encode())
    return tip, tag, found


def M_tzs(t):
    from credworld import tzs
    return tzs(t)


BIG = dict(groups=20, mods=25, subs=10, files=50, commits=4000, seed=880)
SMALL = dict(groups=2, mods=3, subs=2, files=6, commits=40, seed=881)


def write_big(d):
    pk = BigPack(os.path.join(d, "ledger-core.git"))
    tip, tag, found = monorepo(pk, **BIG)
    pk.close({"refs/heads/main": tip, "refs/tags/frozen-2019": tag})
    print("big:", len(pk.ents), "objects,", pk.off >> 20, "MiB")


def big_truth():
    """findings of the big repo, known from the generator (validated on SMALL against the model)."""
    class Null:
        def __init__(self):
            self.n = 0

        def put(self, kind, data):
            return G.oid_of(kind, data)

        def tree(self, entries):
            es = sorted(((m, n.encode(), o) for m, n, o in entries), key=lambda e: e[1] + (b"/" if e[0] == "40000" else b""))
            return G.oid_of("tree", b"".join(m.encode() + b" " + n + b"\0" + bytes.fromhex(o) for m, n, o in es))
    tip, tag, found = monorepo(Null(), **BIG)
    return tip, found


def findings_rows(repo_name, found):
    return M.csv_text(["repo", "path", "line", "rule", "cred"],
                      [[repo_name] + list(x) for x in sorted(found, key=lambda f: (f[0], f[1], f[2], f[3]))])


# ====================================================================== main
def secrets_file(path, secrets):
    w(path, "\n".join(sorted(secrets)) + "\n")


def main():
    for d in (CI, T, os.path.join(S, "mirrors"), os.path.join(S, "reports"), os.path.join(S, "quarantine"),
              os.path.join(S, "exports"), os.path.join(S, "reports-windows"), os.path.join(S, "mirrors-mtl"),
              os.path.join(S, "reports-mtl"), os.path.join(S, "ledger-core-sample")):
        shutil.rmtree(d, ignore_errors=True)
    for f in os.listdir(S) if os.path.isdir(S) else []:
        if f.startswith("fleet-"):
            os.remove(os.path.join(S, f))
    people = People(31)
    store, samples, plant = build_samples(people)
    for name, rb in sorted(samples.items()):
        put(os.path.join(S, "mirrors", name + ".git"), rb)
    reported = ["payments-api", "ledger-sync", "card-vault-proxy", "settlement-batch", "fraud-rules", "kyc-intake",
                "notifications", "infra-terraform", "helm-charts"]
    steps_ingest = ""
    reports = {}
    for name in reported:
        fs = gitleaks_report(REG[os.path.join(S, "mirrors", name + ".git")])
        reports[name] = fs
        w(os.path.join(S, "reports", f"{name}.json"), dump_report(fs))
        steps_ingest += f"ingest @s/reports/{name}.json @s/mirrors/{name}.git\n"
    ids = {k: M.cred_id(v) for k, v in plant.items()}
    ids["template_svc_token"] = INDEX["template_svc_token"]
    INDEX.update(ids)
    all_secrets = set(plant.values())

    # ---------------------------------------------------------------- s1
    build_owner_repos(people)
    scenario("s1_ingest", steps_ingest, ["lines", "list", "findings"])
    scenario("s1_twice", steps_ingest + steps_ingest, ["lines", "list"])
    bad = [g for g in reports["ledger-sync"]][:1] + [{"RuleID": "pgw-live-key", "File": "x.env", "StartLine": 2,
                                                       "Date": "2025-02-01T10:00:00Z"}]
    w(os.path.join(CI, "s1", "ledger-sync-truncated.json"), dump_report(bad))
    w(os.path.join(CI, "s1", "payments-api-cut.json"), dump_report(reports["payments-api"])[:-40])
    scenario("s1_bad", "ingest @ci/s1/ledger-sync-truncated.json @s/mirrors/ledger-sync.git\n"
                       "ingest @ci/s1/payments-api-cut.json @s/mirrors/payments-api.git\n"
                       "ingest @s/reports/fraud-rules.json @s/mirrors/fraud-rules.git\n", ["lines", "list"])
    secrets_file(os.path.join(CI, "s1", "secrets.txt"), all_secrets)

    # ---------------------------------------------------------------- s2
    sv = lambda c, s, t: f"{c},{s},{t}"  # noqa: E731
    i = ids
    cons = ["cred,service,tier",
            sv(i["pay_live"], "payments-api", 1), sv(i["pay_live"], "settlement-batch", 1), sv(i["pay_live"], "refunds-worker", 2),
            sv(i["pay_hook"], "gateway-webhooks", 1), sv(i["ledger_pw"], "ledger-sync", 1), sv(i["ledger_pw"], "recon-reports", 3),
            sv(i["infra_pw"], "ledger-sync", 1), sv(i["infra_pw"], "ledger-sync", 2), sv(i["proxy_svc"], "card-vault-proxy", 1),
            sv(i["proxy_svc"], "payments-api", 2), sv(i["template_svc_token"], "kyc-intake", 2),
            sv(i["template_svc_token"], "notifications", 3), sv(i["notif_hook"], "notifications", 2),
            sv(i["helm_hook"], "helm-release", 3), sv("0" * 16, "old-batch", 1)]
    order = ["first,then", f"{i['proxy_svc']},{i['pay_live']}", f"{i['proxy_svc']},{i['pay_hook']}",
             f"{i['ledger_pw']},{i['infra_pw']}", f"{i['pay_live']},{i['notif_hook']}", f"{'f' * 16},{i['pay_live']}"]
    w(os.path.join(S, "exports", "consumers-2026-04.csv"), "\n".join(cons) + "\n")
    w(os.path.join(S, "exports", "rotation-order.csv"), "\n".join(order) + "\n")
    ties = ["cred,service,tier", sv(i["pay_hook"], "gateway-webhooks", 2), sv(i["notif_hook"], "notifications", 2),
            sv(i["helm_hook"], "helm-release", 2), sv(i["ledger_pw"], "ledger-sync", 3), sv(i["ledger_pw"], "recon", 3),
            sv(i["infra_pw"], "ledger-sync", 2)]
    w(os.path.join(CI, "s2", "consumers-ties.csv"), "\n".join(ties) + "\n")
    w(os.path.join(CI, "s2", "order-none.csv"), "first,then\n")
    cyc = order + [f"{i['notif_hook']},{i['proxy_svc']}"]
    w(os.path.join(CI, "s2", "order-cycle.csv"), "\n".join(cyc) + "\n")
    may = ["cred,service,tier", sv(i["ledger_pw"], "ledger-sync", 1), sv(i["ledger_pw"], "recon-reports", 1),
           sv(i["ledger_pw"], "statements", 1), sv(i["pay_live"], "payments-api", 2)]
    w(os.path.join(CI, "s2", "consumers-2026-05.csv"), "\n".join(may) + "\n")
    base2 = steps_ingest + "consumers @s/exports/consumers-2026-04.csv\norder @s/exports/rotation-order.csv\n"
    scenario("s2_plan", base2, ["lines", "plan"])
    scenario("s2_ties", steps_ingest + "consumers @ci/s2/consumers-ties.csv\norder @ci/s2/order-none.csv\n", ["plan"])
    scenario("s2_cycle", steps_ingest + "consumers @s/exports/consumers-2026-04.csv\norder @ci/s2/order-cycle.csv\n",
             ["lines", "plan"])
    scenario("s2_latest", base2 + "consumers @ci/s2/consumers-2026-05.csv\n", ["lines", "plan"])

    # ---------------------------------------------------------------- s3
    for sub, seed in (("names", 3101), ("objects", 3102), ("content", 3103)):
        hostile(people, os.path.join(CI, "hostile", sub), seed)
        scenario(f"s3_{sub}", f"scan-dir @ci/hostile/{sub}\n", ["lines", "findings", "skips"], allow_variants=True)
    hostile(people, os.path.join(S, "quarantine"), 3199, persona=True)
    scenario("s3_head", "scan-dir @s/mirrors\n", ["lines", "findings", "skips"], allow_variants=True)
    scenario("s3_reports", hostile_reports(), ["lines", "list"])

    # ---------------------------------------------------------------- s4 (fleet)
    fleet = build_fleet(people, store, samples)
    tmp = os.path.join(CI, "_fleet_tmp")
    shutil.rmtree(tmp, ignore_errors=True)
    lst = []
    for k, (name, rb) in enumerate(sorted(fleet.items())):
        rel = os.path.join(tmp, name + ".git")
        G.write_repo(rel, rb.s, rb.refs(), oids=rb.objects(), packed=(k % 2 == 1))
        lst.append(M.Repo(name, rb.s, rb.refs(), objs=rb.objects()))
    fpath = os.path.join(S, "fleet-2026-05-04.tar.xz")
    det_tar_xz(fpath, tmp, "fleet-2026-05-04")
    shutil.rmtree(tmp)
    TARS[fpath] = lst
    f4 = scenario("s4_fleet", "history @s/fleet-2026-05-04.tar.xz\n",
                  ["lines", "stats:blobs", "stats:trees", "findings", "list"], allow_variants=True)
    sc4 = f4["_sc"]
    naive = sum(len(M.History([rp], True).read) for rp in lst)
    INDEX["s4_unique_blobs"] = sc4.stats["blobs"]
    INDEX["s4_unique_trees"] = sc4.stats["trees"]
    INDEX["s4_per_repo_blob_reads"] = naive
    scenario("s4_samples", "history @s/mirrors\n", ["lines", "findings", "list"], allow_variants=True)

    # ---------------------------------------------------------------- s5
    tok = i["template_svc_token"]
    s5 = steps_ingest + "consumers @s/exports/consumers-2026-04.csv\norder @s/exports/rotation-order.csv\n" + "\n".join([
        f"breach {i['pay_live']} 2024-03-20 yes",
        f"breach {tok} 2024-02-29 no",
        "report B-2024-0001 2024-03-22",
        f"breach {i['proxy_svc']} 2025-11-03 yes",
        f"breach {'0' * 16} 2026-01-01 no",
        "report B-2025-0001 2025-10-01",
        f"breach {i['mobile_svc'] if i['mobile_svc'] in sc_creds(steps_ingest) else i['helm_hook']} 2026-01-15 no",
        f"rotated {i['pay_live']} 2026-04-20",
        f"rotated {i['proxy_svc']} 2026-04-22",
    ]) + "\n"
    scenario("s5_breach", s5, ["lines", "breaches:2026-02-27", "breaches:2026-02-28", "breaches:2026-03-01",
                               "breaches:2026-03-21", "status", "plan"])
    scenario("s5_purge", s5 + "purge 2026-03-21\n", ["lines", "breaches:2026-03-21"])

    # ---------------------------------------------------------------- s6
    f6 = scenario("s6_trace", "history @s/mirrors\n",
                  [f"trace:{i[k]}" for k in ("ledger_pw", "pay_hook", "template_svc_token", "helm_hook", "pay_live")],
                  allow_variants=True)
    assert i["proxy_ghost"] not in f6["_sc"].inv.creds
    scenario("s6_fleet_trace", "history @s/fleet-2026-05-04.tar.xz\n", [f"trace:{tok}"], allow_variants=True)
    scenario("s6_list", "history @s/mirrors\n" + steps_ingest, ["list"], allow_variants=True)

    # ---------------------------------------------------------------- s8
    small = MemPack()
    tip, tag, found = monorepo(small, **SMALL)
    rel = os.path.join(S, "ledger-core-sample", "ledger-core.git")
    put(rel, (small.s, {"refs/heads/main": tip, "refs/tags/frozen-2019": tag}))
    sc = scenario("s8_sample", "history @s/ledger-core-sample\n", ["lines", "findings"])
    model = {f[1:] for f in sc["_sc"].hist.findings}
    assert model == found, (len(model), len(found))
    btip, bfound = big_truth()
    tw("s8_big_findings.csv", findings_rows("ledger-core", bfound))
    INDEX["s8_big_tip"] = btip
    INDEX["s8_big_findings"] = len(bfound)
    w(os.path.join(CI, "big", "README.txt"), BIG_README)
    w(os.path.join(CI, "scen", "s8_big.txt"), "history @ci/big\n")

    # ---------------------------------------------------------------- s9 (Windows agents)
    build_windows(reports, ids)

    # ---------------------------------------------------------------- s10 (Montreal)
    build_mtl(people, store, steps_ingest, ids, plant["notif_hook"])

    tw("INDEX.json", json.dumps(INDEX, indent=1, sort_keys=True) + "\n")
    for k in ("s3_names", "s3_objects", "s3_content", "s3_head", "s4_fleet"):
        pass
    print("ok", len(REG), "mirrors")


def sc_creds(steps):
    return Scenario(steps).inv.creds


BIG_README = """The s8 legacy monorepo mirror lives here at check time and is NOT committed (MANIFEST.json lists its files with
sha256 and the command; .gitignore keeps them out of git):

  ledger-core.git/   bare mirror, one pack: 4,001 commits, about 2.3 million objects, about 0.9 GB

Make it from the assets folder (about 2-4 minutes, 1 GB of disk, about 1.5 GB of RAM; check `df -h` first):

  python3 -I gen/credgen.py --big check_inputs/big
"""


def build_windows(reports, ids):
    """s9: the Windows build agents: SARIF for three repos, JSON with BOM/CRLF/backslashes/trailing CR for two."""
    d = os.path.join(S, "reports-windows")
    steps = ""
    for name in ("payments-api", "ledger-sync", "kyc-intake"):
        res = []
        for f in reports[name]:
            off = "-04:00" if 4 <= int(f["Date"][5:7]) <= 10 else "-05:00"
            utc = M.dt.datetime.strptime(f["Date"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=M.dt.timezone.utc)
            loc = utc.astimezone(M.TORONTO)
            sec = f["Secret"] + ("\r" if f["RuleID"] == "ledgerdb-password" else "")
            res.append({"ruleId": f["RuleID"], "message": {"text": f"{f['RuleID']} has detected secret for file {f['File']}."},
                        "locations": [{"physicalLocation": {"artifactLocation": {"uri": f["File"].replace("/", "\\")},
                                                            "region": {"startLine": f["StartLine"], "startColumn": 1,
                                                                       "endLine": f["StartLine"], "endColumn": 1 + len(f["Secret"]),
                                                                       "snippet": {"text": sec}}}}],
                        "partialFingerprints": {"commitSha": f["Commit"], "email": f["Email"], "author": f["Author"],
                                                "date": loc.isoformat(), "commitMessage": ""}})
            del off
        doc = {"version": "2.1.0",
               "runs": [{"tool": {"driver": {"name": "gitleaks", "semanticVersion": "v8.21.2", "rules": []}}, "results": res}]}
        w(os.path.join(d, f"{name}.sarif"), json.dumps(doc, indent=2).replace("\n", "\r\n") + "\r\n")
        steps += f"ingest @s/reports-windows/{name}.sarif @s/mirrors/{name}.git\n"
    for name in ("infra-terraform", "settlement-batch"):
        fs = []
        for f in reports[name]:
            g = dict(f)
            g["File"] = g["File"].replace("/", "\\")
            if g["RuleID"] == "ledgerdb-password":
                g["Secret"] += "\r"
            fs.append(g)
        w(os.path.join(d, f"{name}.json"), dump_report(fs, crlf=True, bom=True))
        steps += f"ingest @s/reports-windows/{name}.json @s/mirrors/{name}.git\n"
    base = "".join(l + "\n" for l in open(os.path.join(CI, "scen", "s1_ingest.txt")).read().splitlines())
    scenario("s9_windows_after_linux", base + steps, ["lines", "list"])
    scenario("s9_windows_only", steps, ["lines", "list"])
    # a Windows-only repo (mobile-config) with a SARIF whose dates carry offsets around midnight
    mc = REG[os.path.join(S, "mirrors", "mobile-config.git")]
    fs = gitleaks_report(mc)
    res = []
    for f in fs:
        utc = M.dt.datetime.strptime(f["Date"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=M.dt.timezone.utc)
        late = (utc + M.dt.timedelta(hours=8)).astimezone(M.dt.timezone(M.dt.timedelta(hours=-8)))
        res.append({"ruleId": f["RuleID"], "message": {"text": "secret"},
                    "locations": [{"physicalLocation": {"artifactLocation": {"uri": f["File"].replace("/", "\\")},
                                                        "region": {"startLine": f["StartLine"], "snippet": {"text": f["Secret"]}}}}],
                    "partialFingerprints": {"commitSha": f["Commit"], "email": f["Email"], "author": f["Author"],
                                            "date": late.isoformat(), "commitMessage": ""}})
    doc = {"version": "2.1.0", "runs": [{"tool": {"driver": {"name": "gitleaks"}}, "results": res}]}
    w(os.path.join(CI, "s9", "mobile-config.sarif"), "﻿" + json.dumps(doc, indent=1))
    scenario("s9_offsets", "ingest @ci/s9/mobile-config.sarif @s/mirrors/mobile-config.git\n", ["lines", "list"])


def build_mtl(people, store, steps_ingest, ids, notif_secret):
    """s10: Bassin Labs (Montreal) joins: GitLab CODEOWNERS with sections, repo names that collide."""
    r = random.Random(1010)
    sec = Secrets(1011)
    names = ["billing", "notifications", "onboarding", "docs-site"]
    steps = ""
    for k, name in enumerate(names):
        rb = RB(store, "mtl-" + name, people)
        t = ts(2025, 6, 2, 10) + k * 86400 * 9
        co = GL_OWNERS if k != 3 else "[Documentation] @bassin/redaction\n*.md\n"
        loc = ["CODEOWNERS", "docs/CODEOWNERS", ".gitlab/CODEOWNERS", "CODEOWNERS"][k]
        rb.commit("main", {loc: co, "README.md": f"# {name}\n\n" + prose(r, 4), "src/billing/a.py": code(r, 8),
                           "docs/guide.md": prose(r, 6)}, 25 + k % 4, t, f"{name}: import from GitLab")
        s = sec.pgw_live() if k % 2 == 0 else sec.dbpw()
        t += 86400 * 3
        path = ["config/app.yml", "secrets/k.env", "src/billing/legacy/old.py", "docs/fr/guide.md"][k]
        line = f"PGW_API_KEY={s}" if k % 2 == 0 else f"LEDGERDB_PASSWORD={s}"
        rb.commit("main", {path: envfile(r, [(1, line)])}, 25 + k % 4, t, "config")
        INDEX[f"mtl_{name}"] = M.cred_id(s)
        if name == "notifications":
            t += 86400
            nh = notif_secret
            rb.commit("main", {"src/hooks.py": f'HOOK_SECRET = "{nh}"\n'}, 26, t, "same hook secret as Toronto's notifications")
            INDEX["mtl_shared"] = M.cred_id(nh)
        rel = os.path.join(S, "mirrors-mtl", name + ".git")
        put(rel, rb, org="mtl")
        fs = gitleaks_report(REG[rel])
        w(os.path.join(S, "reports-mtl", f"{name}.json"), dump_report(fs))
        steps += f"ingest @s/reports-mtl/{name}.json @s/mirrors-mtl/{name}.git mtl\n"
    rel = os.path.join(S, "mirrors-mtl", "billing.git")
    co = M.codeowners_of(REG[rel], gitlab=True)
    w(os.path.join(CI, "s10", "billing.paths"), "\n".join(GL_PATHS) + "\n")
    tw("s10_owners_billing.csv", M.csv_text(["path", "owners"], [[p, M.owner_str(co.owners(p))] for p in GL_PATHS]))
    rel = os.path.join(S, "mirrors-mtl", "docs-site.git")
    co = M.codeowners_of(REG[rel], gitlab=True)
    p2 = ["README.md", "guide/intro.md", "src/x.py"]
    w(os.path.join(CI, "s10", "docs-site.paths"), "\n".join(p2) + "\n")
    tw("s10_owners_docs-site.csv", M.csv_text(["path", "owners"], [[p, M.owner_str(co.owners(p))] for p in p2]))
    scenario("s10_two_orgs", steps_ingest + steps, ["lines", "list"])
    mb = INDEX["mtl_billing"]
    shared = INDEX["mtl_shared"]
    scenario("s10_breach", steps_ingest + steps + "\n".join([
        f"breach {mb} 2025-07-01 yes", f"breach {ids['pay_live']} 2025-07-01 yes", f"breach {shared} 2025-07-02 no",
        "report B-2025-0001 2025-07-03"]) + "\n", ["lines", "breaches:2027-07-02", "breaches:2030-07-02"])


if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    if len(sys.argv) > 2 and sys.argv[1] == "--big":
        write_big(sys.argv[2])
    else:
        main()
