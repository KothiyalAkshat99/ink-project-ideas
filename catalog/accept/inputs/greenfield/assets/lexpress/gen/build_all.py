#!/usr/bin/env python3
"""Build every lexpress asset: samples/ (Ji-ho's docs, LX feeds, plugins, notes), check_inputs/ (hidden feeds,
the collection pair, the hostile corpus) and truth/.

python3 -I gen/build_all.py        (from assets/lexpress; needs wat2wasm from wabt 1.0.36 for the plugins; ~10 s)
The collection for s5 (400 acts, committed:false) is written by: python3 -I gen/build_all.py --collection
"""
import json
import os
import random
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lx  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = os.path.join(ROOT, "samples")
CI = os.path.join(ROOT, "check_inputs")
TR = os.path.join(ROOT, "truth")
GEN = os.path.dirname(os.path.abspath(__file__))


def w(rel, text, base=S):
    p = os.path.join(base, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def wb(rel, data, base=S):
    p = os.path.join(base, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as fh:
        fh.write(data)


# ------------------------------------------------------------------------------------------- docs
LX_FORMAT = """LX feed format (what the ministry's export gives us, after our converter)

<법령 법령ID="..." 공포번호="..." 시행일자="YYYYMMDD">
  <기본정보><법령명>..</법령명><법종구분>법률</법종구분></기본정보>
  <조문>
    <조문단위> ... </조문단위>   (one per chapter heading or article)
  </조문>
</법령>

A chapter heading unit:  <조문여부>전문</조문여부> <장번호>N</장번호> <조문내용>제N장 제목</조문내용>
                         <시작조문>12</시작조문> or <시작조문>12의2</시작조문> (the article it comes before)
An article unit:         <조문여부>조문</조문여부> <조문번호>N</조문번호> [<조문가지번호>M</조문가지번호>]
                         <조문제목>..</조문제목>
                         either <조문내용>text</조문내용> (an article with no paragraphs)
                         or one or more <항>: [<항번호>①</항번호>] <항내용>text</항내용> and <호>s
                         <호>: <호번호>1.</호번호> <호내용>..</호내용> and <목>s (<목번호>가.</목번호> <목내용>..</목내용>)
                         A <항> without <항번호> is the article's only, unnumbered paragraph.
A deleted article:       <조문여부>조문</조문여부> <조문번호>N</조문번호> <삭제>2021. 3. 16.</삭제>
Text never contains the labels (①, 1., 가.); amendment notes such as <개정 2019. 12. 10.> are part of the text.
Element names are Korean, the file is UTF-8, and there is no DOCTYPE.
"제3조의2" is article 3, branch 2: it comes after 제3조 and before 제4조.
"""

EPUB_HOUSE = """EPUB house rules (what the distributors accept from us)

Output for a feed with 법령ID X, under the output folder:
  X/                 the unpacked book (QA reads this)
  X.epub             the same files zipped: "mimetype" first and stored, the rest deflated
In the book:
  mimetype                       application/epub+zip   (no newline)
  META-INF/container.xml         points to OEBPS/content.opf
  OEBPS/content.opf              EPUB 3 package; dc:identifier urn:lx:X, dc:title the 법령명, dc:language ko
  OEBPS/nav.xhtml                EPUB 3 navigation
  OEBPS/toc.ncx                  EPUB 2 table of contents (two of our distributors' readers still need it)
  OEBPS/style/law.css            our stylesheet (copy of style/law.css)
  OEBPS/text/chNN.xhtml          one file per chapter (ch01, ch02, ...); an act without chapters is all in ch01

Chapter file body: the chapter heading (if any) as <h2 class="chapter">제1장 총칙</h2>, then one section per article
in article order:
  <section id="a3-2" class="article">            id: a<조문번호>, plus -<가지번호> for a branch article
  <h3>제3조의2(정의)</h3>                          heading: 제N조[의M](제목)
  <p class="hang"><span class="no">①</span> text</p>     a numbered paragraph
  <p class="hang">text</p>                         an article body or the unnumbered paragraph
  <p class="ho"><span class="no">1.</span> text</p>
  <p class="mok"><span class="no">가.</span> text</p>
  </section>
A deleted article: <section id="a7" class="article deleted"><h3>제7조 삭제 &lt;2021. 3. 16.&gt;</h3></section>
Text is XML-escaped (& < >). Whitespace between tags does not matter; inside <p> and <h3> it does.

nav.xhtml: <nav epub:type="toc"> with an <ol>: per chapter <li><a href="text/ch01.xhtml">제1장 총칙</a> and a nested
<ol> of its articles <li><a href="text/ch01.xhtml#a3-2">제3조의2(정의)</a></li> (deleted: the heading as in the
<h3>). Without chapters: one flat <ol> of articles.
"""

CLI = """How I want to run it (and how the old system worked)

  lexpress build FEED.xml [FEED.xml ...] --out DIR
writes, per feed, the unpacked book DIR/<법령ID>/ and DIR/<법령ID>.epub (see epub_house.txt).
Messages go to stderr, one line each, starting with the feed's file name.
"""

LAYOUT = """Print layout (what the typesetting renderer from the old system reads)

  lexpress build ... --layout   also writes DIR/<법령ID>.layout

Grid: 60 units per line, 38 lines per page. Width: a character below U+0100 is 1 unit, everything else
(Hangul, Hanja, ①, 「」, the middle dot U+318D) is 2 units.

Blocks in reading order:
- Chapter heading "제N장 제목" on its own line at indent 0. Before it an empty line, unless it is at the top of a
  page. It must not be on either of the last two lines of a page: then the rest of the page is left empty.
- An article starts at indent 0 with its heading "제N조[의M](제목)" and continues on the same line with its first
  block: the label of the first paragraph if it has one (①), then its text. Deleted: "제N조 삭제 <date>".
  The article's first line must not be the last line of a page: then that line is left empty.
- Following blocks start on a new line: paragraph "② text" at indent 0, item "1. text" at indent 2,
  sub-item "가. text" at indent 4.
- Continuation lines are indented to just after the label and its space: paragraph 0 + 2 + 1 = 3,
  item 2 + width(label) + 1, sub-item 4 + 3 + 1 = 8. Continuation lines of an article's first line: 3 when the
  first block has a label, else 0.

Line breaking: text is split at spaces into words (several spaces count as one). Words fill the line greedily with
one space between them. A word that does not fit goes to the next line. Only a word longer than a whole line is
split, by characters, taking as many as fit, except:
  - the next line must not start with a closing mark ) 」 』 〉 》 . , : ; ? ! · % ” ’ : move the split one
    character back (at most twice);
  - the line must not end with an opening mark ( 「 『 〈 《 “ ‘ : move that character to the next line.
The heading "제3조의2(정의)" counts as one word.

Each line of the .layout file: PPP:LL|<indent as spaces><text>   (page 3 digits, line 2 digits);
an empty line is just PPP:LL| . Empty lines at the very end are not written.
"""

PLUGIN_V1 = """Plugin ABI, version 1 (editorial plugins, WebAssembly)

A plugin is a .wasm module with no imports, exporting:
  memory                         its linear memory
  alloc(len: i32) -> i32         returns a pointer to len free bytes
  transform(ptr: i32, len: i32) -> i64
                                 input: UTF-8 text of one block at ptr; returns (out_ptr << 32) | out_len
It is called once per block (an article body, a paragraph, an item, a sub-item: the text, never the label), in
reading order, with a fresh instance for every block. Plugins run in the order of the plugin list, each on the
previous one's output.

plugins.list, one plugin per line:   <file.wasm> fuel=<n> memory_mb=<n>   (paths relative to the list file)
  lexpress build ... --plugins LIST
  fuel: the most instructions one call may use; memory_mb: the most memory an instance may have.

A plugin call that runs out of fuel, asks for more memory than allowed, traps, or returns text that is not valid
UTF-8 has no effect on that block (its input is passed on unchanged); the build goes on and writes one line:
  <feed>: plugin <file> failed on <article id> (<fuel|memory|trap|utf8>)
"""

PLUGIN_V2 = """Plugin ABI, version 2

Everything from version 1, plus:
  - a v2 module exports lx_abi_version() -> i32 returning 2; a module without it is version 1 and runs as before;
  - a v2 module may import from module "lx":
      article_number() -> i32     the 조문번호 of the article the block belongs to
      article_branch() -> i32     its 가지번호 (0 if none)
      block_kind() -> i32         0 article body, 1 paragraph, 2 item, 3 sub-item
  - a module that imports anything else, or says a version other than 1 or 2, is refused when the list is loaded:
      plugin <file> refused (<reason>)
    and the build does not start (exit status 1): a list we cannot fully trust is not used at all.
Our committed v1 plugins (plugins/spacing.wasm, plugins/middot.wasm) must keep working unchanged: they are in the
contracts' QA records by hash.
"""

HANJA = """Hanja in older statutes: readings for the EPUB

Statutes before the 1990s mix Hanja into the text. In the EPUB every run of Hanja (consecutive characters
U+4E00-U+9FFF) gets its Korean reading as ruby:  <ruby>勞動者<rt>노동자</rt></ruby>
Reading a run, left to right:
  1. the longest word from hanja_words.tsv that starts here (two characters or more) gives its reading;
  2. otherwise the character's reading from hanja_chars.tsv (the original sound), with
     - the initial-sound rule when it is the first character of the run and the run starts a word (it is at the
       start of the text or after a character that is neither Hangul nor Hanja): initial ㄹ becomes ㅇ before
       ㅑ ㅕ ㅖ ㅛ ㅠ ㅣ and ㄴ before other vowels; initial ㄴ becomes ㅇ before ㅕ ㅛ ㅠ ㅣ (勞 로 -> 노, 女 녀 -> 여,
       利 리 -> 이, 禮 례 -> 예);
     - 렬 and 률 read 열 and 율 after a syllable without a final consonant or with final ㄴ (規律 규율, 比率 비율,
       but 確率 확률).
Headings and texts both get ruby. The print layout keeps the Hanja without readings.
"""

PARTNER = """Plain text for the legal-database partner (from the June contract)

  lexpress build ... --plain   also writes DIR/<법령ID>.txt

UTF-8, one line per row, tab-separated:  법령ID, article key (3 or 3-2), kind, label, text
  kind T the article title, B article body, H paragraph, O item, M sub-item, D deleted ("삭제 <date>")
Articles in article order; within an article: the title row, then its blocks in reading order.
Every Hanja run in a title or text is followed by its reading in parentheses: 勞動者(노동자)의.
No escaping (the partner reads raw UTF-8 text).
"""

COMPARE = """Old/new comparison (신구조문대비표) for the amendment service

  lexpress compare OLD.xml NEW.xml   prints to stdout

For every article (in article order) that differs:
  - only in NEW (or deleted in OLD, live in NEW):   제N조 <신설>
  - deleted in NEW, or missing from NEW:            제N조 <삭제>
  - changed: a line 제N조[의M], then
      - 제목 OLD TITLE / + 제목 NEW TITLE                 if the title changed
      - <path> <old text> / + <path> <new text>        for each changed block
      - <path> <old text>                              for a block only in OLD
      + <path> <new text>                              for a block only in NEW
    in OLD's block order, then the blocks only in NEW in NEW's order.
Block path: the paragraph label (or 본문 for a body / the unnumbered paragraph), then the item and sub-item labels:
① , ②1. , ②1.가. ; for items of the unnumbered paragraph just 1. or 1.가.
Unchanged articles are not printed. Texts are printed as they are in the feed.
"""

HOSTILE = """What the build must refuse (from the May incident)

A feed is refused, with one line  <file>: refused (<reason>)  and no output for it, when:
  - it has a DOCTYPE (our feeds never have one; entity declarations are how the bomb got in)        doctype
  - it is not valid UTF-8                                         utf8 at byte <offset of the first bad byte>
  - elements nest deeper than 64                                  depth
  - one text node or attribute value is longer than 1,048,576 bytes                                too large
  - it is not well-formed XML                                     not well-formed
The other feeds in the same run are built as usual, and the run exits with status 2 if anything was refused.
The build must stay under 256 MB of memory whatever is in the folder.
"""


# ------------------------------------------------------------------------------------------- Hanja data
HANJA_CHARS = dict(x.split(":") for x in (
    "法:법 律:률 目:목 的:적 國:국 家:가 地:지 方:방 自:자 治:치 團:단 體:체 長:장 官:관 大:대 統:통 領:령 令:령 "
    "規:규 定:정 許:허 可:가 申:신 請:청 登:등 錄:록 利:리 用:용 權:권 義:의 務:무 勞:로 動:동 者:자 女:녀 子:자 "
    "年:년 金:금 來:래 率:률 確:확 比:비 鑛:광 業:업 物:물 資:자 源:원 開:개 發:발 合:합 理:리 公:공 共:공 福:복 "
    "增:증 進:진 寄:기 與:여 事:사 施:시 行:행 必:필 要:요 項:항 境:경 遇:우 違:위 反:반 處:처 分:분 取:취 消:소 "
    "罰:벌 懲:징 役:역 以:이 下:하 上:상 禮:례 式:식 由:유 料:료 流:류 通:통 旅:려 歷:력 史:사 論:론 文:문 良:량 "
    "心:심 冷:랭 凍:동 老:로 人:인 區:구 土:토 所:소 有:유 管:관 記:기 期:기 間:간 樂:락 音:음 園:원 敎:교 育:육 "
    "設:설 場:장 振:진 興:흥 炭:탄 鐵:철 保:보 安:안 檢:검 査:사 報:보 告:고 命:명 認:인 審:심 議:의 委:위 員:원 "
    "會:회 則:칙 任:임 總:총 後:후 展:전").split())
HANJA_WORDS = {"音樂": "음악", "樂園": "낙원", "大統領令": "대통령령", "合理的": "합리적", "法律": "법률", "保安": "보안"}


def hanja_text(rnd, purpose=False, term=False, title=False):
    if purpose:
        return "이 法은 鑛物 資源의 合理的 開發과 利用에 관한 事項을 規定하여 國家 經濟의 發展에 寄與함을 目的으로 한다.".replace("經濟의 ", "")
    if term:
        return rnd.choice(["鑛業權", "鑛區", "炭鑛", "保安 施設", "勞動者"])
    if title:
        return rnd.choice(["鑛業權의 登錄", "鑛區의 管理", "保安 檢査", "勞動者의 福利", "報告와 檢査", "罰則", "權限의 委任",
                           "審議 委員會", "料金의 決定".replace("決定", "規定"), "歷史 資料의 保存".replace("保存", "管理")])
    return rnd.choice([
        "鑛業權者는 土地 所有者의 許可를 받아야 한다.",
        "勞動者의 權利와 義務는 大統領令으로 定한다.",
        "女子 勞動者의 年金 比率은 長官이 定한다.",
        "來年 以後의 料金은 管理 規律에 따른다.",
        "鑛業權者는 勞動者의 福利 增進을 위하여 音樂 敎育과 旅行 事業을 施行할 수 있다.",
        "流通 料金의 確率 計算은 長官이 定한다.".replace("計算", "規定"),
        "老人 勞動者와 女子 勞動者의 勞役 期間은 大統領令으로 定한다.",
        "良心에 違反하는 命令은 取消할 수 있다.",
        "冷凍 施設과 禮式場은 樂園 地區로 認定하지 아니한다.".replace("地區", "地方"),
        "理由 없이 報告를 하지 아니한 者는 罰金에 處한다.",
        "歷史 資料와 論文은 公共 目的으로 利用할 수 있다.",
    ])


# ------------------------------------------------------------------------------------------- plugins
PLUGINS = ["spacing", "middot", "loop", "grow", "longtrap", "badutf8"]


def build_plugins():
    out = {}
    for p in PLUGINS:
        src = os.path.join(GEN, "plugins", p + ".wat")
        dst = os.path.join(S, "plugins", p + ".wasm")
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        subprocess.run(["wat2wasm", src, "-o", dst], check=True)
        shutil.copy(src, os.path.join(S, "plugins", "src", p + ".wat")) if os.path.isdir(os.path.join(S, "plugins", "src")) else None
        out[p] = dst
    return out


# ------------------------------------------------------------------------------------------- acts
def acts():
    A = lx.gen_act(11, "013245", "공공기록물 디지털화 진흥법", "공공기록물의 디지털화", 34,
                   ["총칙", "기본계획 및 실태조사", "디지털화 사업", "보칙", "벌칙"], branches=[(3, 2), (21, 2), (21, 3)],
                   deleted=[(7, 0), (21, 2)])
    B = lx.gen_act(12, "013377", "도시 숲의 조성 및 관리에 관한 법률", "도시 숲의 조성 및 관리", 18, [], branches=[(9, 2)])
    C = lx.gen_act(13, "014002", "양봉산업 육성법", "양봉산업의 육성", 26, ["총칙", "육성 시책", "보칙"], deleted=[(12, 0)])
    return A, B, C


def main():
    for d in (S, CI, TR):
        if os.path.isdir(d):
            shutil.rmtree(d)
    T = {}
    A, B, C = acts()

    # ---- s1
    w("docs/lx_format.txt", LX_FORMAT)
    w("docs/epub_house.txt", EPUB_HOUSE)
    w("docs/cli.txt", CLI)
    w("style/law.css", "section.article { margin: 0 0 0.8em 0; }\nh3 { font-size: 1em; }\np.ho { margin-left: 1em; }\n"
      "p.mok { margin-left: 2em; }\nruby rt { font-size: 0.5em; }\n")
    w("feeds/013245_공공기록물디지털화진흥법.xml", lx.to_xml(A))
    w("feeds/013377_도시숲법.xml", lx.to_xml(B))
    w("notes/first_week.txt", """First week. The ministry's export, after our old converter, is the LX format (docs/lx_format.txt).
Two feeds to start with: the records digitisation act (chapters, branch articles, two deleted articles) and the
urban forest act (no chapters). The distributors' rules for the EPUB are in docs/epub_house.txt; QA reads the
unpacked book, so the file names and the markup matter.
""")

    def secs(act, ruby=None):
        return {lx.art_id(a): "\n".join(lx.section_xhtml(a, ruby)) for a in act["articles"]}

    def chapter_of(act):
        """article id -> chNN"""
        res = {}
        ci = 0
        for kind, u in lx.ordered_units(act):
            if kind == "chapter":
                ci = u["no"]
            else:
                res[lx.art_id(u)] = f"ch{max(ci, 1):02d}"
        return res

    T["s1"] = {"A_sections": secs(A), "A_chapter_of": chapter_of(A), "B_sections": secs(B),
               "A_order": [lx.art_id(a) for a in sorted(A["articles"], key=lx.akey)],
               "A_chapters": [f"제{c['no']}장 {c['title']}" for c in A["chapters"]],
               "A_nav": [(chapter_of(A)[lx.art_id(a)], lx.art_id(a), lx.heading(a)) for a in sorted(A["articles"], key=lx.akey)]}

    # ---- s2
    w("docs/print_layout.txt", LAYOUT)
    w("A.layout", lx.layout(A), TR)
    w("B.layout", lx.layout(B), TR)
    w("feeds/014002_양봉산업육성법.xml", lx.to_xml(C))
    w("C.layout", lx.layout(C), TR)
    w("notes/old_renderer.txt", """The old typesetting renderer stays (it does the PDF/X for the printer and it is the one part nobody
complains about). It reads our .layout files (docs/print_layout.txt). The 1990s system wrote them; the samples in
layout_samples/ are its output for two short acts, if you want to see what it looks like.
""")
    D = lx.gen_act(14, "008811", "지역 도서관 운영법", "지역 도서관의 운영", 6, [], branches=[(4, 2)])
    w("layout_samples/008811_지역도서관운영법.xml", lx.to_xml(D))
    w("layout_samples/008811.layout", lx.layout(D))
    T["s2"] = {"A_pages": lx.layout(A).strip().splitlines()[-1][:3]}

    # ---- s3 (H11)
    w("docs/plugin_abi_v1.txt", PLUGIN_V1)
    os.makedirs(os.path.join(S, "plugins", "src"), exist_ok=True)
    build_plugins()
    w("plugins/house.list", "spacing.wasm fuel=5000000 memory_mb=16\nmiddot.wasm fuel=5000000 memory_mb=16\n")
    w("plugins/intern.list", "spacing.wasm fuel=5000000 memory_mb=16\nloop.wasm fuel=5000000 memory_mb=16\n"
      "grow.wasm fuel=5000000 memory_mb=16\nlongtrap.wasm fuel=5000000 memory_mb=16\nbadutf8.wasm fuel=5000000 memory_mb=16\n"
      "middot.wasm fuel=5000000 memory_mb=16\n")
    w("notes/editors_plugins.txt", """The editors want to write small text fixes themselves. Their two house plugins are in plugins/
(spacing: double spaces from the ministry's export; middot: the araea letter typed for the middle dot). The
intern's experiments are in plugins/intern.list too: one never returns, one eats memory, one has a fixed 300-byte
buffer, one writes a stray byte. None of that may stop a build. I'd also like a tiny Rust SDK so an editor can
write a plugin in Rust and build it for wasm32-unknown-unknown (crates/plugin-sdk with an example).
""")
    Ah, logh = lx.apply_plugins(A, ["spacing", "middot"])
    Ai, logi = lx.apply_plugins(A, ["spacing", "loop", "grow", "longtrap", "badutf8", "middot"])
    assert Ah == Ai
    T["s3"] = {"house_sections": secs(Ah), "fail_log": sorted(set(logi)), "house_layout_same_as": "A_house.layout",
               "changed_ids": sorted(k for k, v in secs(Ah).items() if v != secs(A)[k])}
    w("A_house.layout", lx.layout(Ah), TR)

    # ---- s4 (H14)
    w("docs/hanja.txt", HANJA)
    w("docs/hanja_chars.tsv", "".join(f"{k}\t{v}\n" for k, v in sorted(HANJA_CHARS.items())))
    w("docs/hanja_words.tsv", "".join(f"{k}\t{v}\n" for k, v in sorted(HANJA_WORDS.items())))
    H = lx.gen_act(41, "000917", "鑛業 振興法", "鑛業", 16, ["總則", "鑛業權", "罰則"], branches=[(5, 2), (10, 2)], deleted=[(13, 0)],
                   hanja_text=hanja_text)
    w("feeds/000917_광업진흥법_1976.xml", lx.to_xml(H, shuffle_seed=4))
    A2 = lx.gen_act(11, "013245", "공공기록물 디지털화 진흥법", "공공기록물의 디지털화", 34,
                    ["총칙", "기본계획 및 실태조사", "디지털화 사업", "보칙", "벌칙"],
                    branches=[(3, 2), (21, 2), (21, 3), (9, 2), (15, 2), (30, 2)], deleted=[(7, 0), (21, 2)])
    # chapter 3 starts at a branch article in the amendment
    A2["chapters"][2]["start"] = (15, 2) if any(lx.akey(a) == (15, 2) for a in A2["articles"]) else A2["chapters"][2]["start"]
    w("feeds/amendments/013245_2025-07.xml", lx.to_xml(A2, shuffle_seed=7))
    ruby = (HANJA_WORDS, HANJA_CHARS)
    T["s4"] = {"H_sections": secs(H, ruby), "H_order": [lx.art_id(a) for a in sorted(H["articles"], key=lx.akey)],
               "H_chapter_of": chapter_of(H), "A2_order": [lx.art_id(a) for a in sorted(A2["articles"], key=lx.akey)],
               "A2_chapter_of": chapter_of(A2), "A2_sections": secs(A2)}
    w("H.layout", lx.layout(H), TR)
    w("A2.layout", lx.layout(A2), TR)
    w("notes/old_statutes.txt", """The archive line: statutes from the 1970s and 80s, Hanja mixed into the text. Readers want the
reading above each Hanja word in the EPUB (docs/hanja.txt). The first one is the 1976 mining promotion act. The
ministry's amendment feeds are another matter: they come in the order articles were changed, not reading order
(feeds/amendments/). And later this month I'll want to know how much each build costs before we do the whole
collection: --stats, printing at the end "stats: built N", "stats: reused N" (acts) and "stats: compiled N"
(plugin modules compiled in this run).
""")

    # ---- s5 (optimise): collection written only with --collection
    w("notes/collection.txt", """The whole collection is 400 acts (collection/ on the build server; the team's copy has a dozen in
collection_sample/). A full build takes most of the night. Nightly runs only change a handful of acts; a rebuild
should only redo what changed, and the plugins should be compiled once and kept (--cache DIR).
""")
    sample = []
    for i in range(12):
        act = lx.gen_act(500 + i, f"{20000 + i:06d}", f"시범 법률 제{i + 1}호", f"시범 사업 {i + 1}", 10 + i % 5, ["총칙", "보칙"] if i % 2 else [])
        w(f"collection_sample/{act['id']}.xml", lx.to_xml(act))
        sample.append(act)

    # ---- s6 (remove EPUB 2 NCX)
    w("notes/ncx_retired.txt", """Both distributors confirmed in September that their last EPUB 2 readers are gone. Drop toc.ncx from
the books (and its entries in content.opf); nav.xhtml is the only table of contents from now on.
""")

    # ---- s7 (H16)
    w("docs/plugin_abi_v2.txt", PLUGIN_V2)
    os.makedirs(os.path.join(S, "plugins_v2"), exist_ok=True)
    for p in ("refs", "fsopen"):
        subprocess.run(["wat2wasm", os.path.join(GEN, "plugins", p + ".wat"), "-o", os.path.join(S, "plugins_v2", p + ".wasm")], check=True)
        shutil.copy(os.path.join(GEN, "plugins", p + ".wat"), os.path.join(S, "plugins_v2", p + ".wat"))
    w("plugins_v2/house_v2.list", "../plugins/spacing.wasm fuel=5000000 memory_mb=16\n../plugins/middot.wasm fuel=5000000 memory_mb=16\n"
      "refs.wasm fuel=5000000 memory_mb=16\n")
    w("plugins_v2/contrib.list", "../plugins/spacing.wasm fuel=5000000 memory_mb=16\nfsopen.wasm fuel=5000000 memory_mb=16\n"
      "refs.wasm fuel=5000000 memory_mb=16\n")
    Ar, _ = lx.apply_plugins(A, ["spacing", "middot", "refs"])
    T["s7"] = {"refs_sections": secs(Ar), "changed_by_refs": sorted(k for k, v in secs(Ar).items() if v != secs(Ah)[k])}
    w("notes/abi_v2.txt", """The editors' next plugin needs to know where it is: "이 조" (this article) in an article body or a
paragraph should become the article's number. That needs ABI v2 (docs/plugin_abi_v2.txt). The v1 plugins must keep
running as they are; their binaries are in the QA records.
""")

    # ---- s8 (refactor: third backend)
    w("docs/plain_partner.txt", PARTNER)
    T["s8"] = {}
    w("A.txt", lx.plaintext(A, ruby), TR)
    w("H.txt", lx.plaintext(H, ruby), TR)
    w("notes/partner_contract.txt", """June: the legal-database partner takes our acts as plain text (docs/plain_partner.txt). That makes
three outputs from one tree; the EPUB and the layout must not change at all, and I don't want three copies of the
walk over the articles. Their search needs the Hanja readings in the text.
""")

    # ---- s9 (H15)
    w("docs/feed_limits.txt", HOSTILE)
    w("incidents/2026-05-build-server/report.txt", """May incident: the night build died at 02:10 and took the build server with it (swap, then the OOM
killer took the database too). The cause was a "feed" from a new supplier's endpoint: the bundle had an XML file
with entity declarations nesting ten levels deep, a few kilobytes on disk. Same bundle: a file with nesting
hundreds of thousands of levels deep, one with broken UTF-8 in the middle, one pointing at a file on the server
through an external entity. The feeds are supposed to be ours; that is not good enough any more
(docs/feed_limits.txt).
""")
    inc = "incoming/2026-05"
    bomb = ('<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE 법령 [\n<!ENTITY a0 "ㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋ">\n'
            + "".join(f'<!ENTITY a{i} "{("&a" + str(i - 1) + ";") * 10}">\n' for i in range(1, 10))
            + ']>\n<법령 법령ID="099001" 공포번호="1" 시행일자="20260501"><기본정보><법령명>&a9;</법령명><법종구분>법률</법종구분></기본정보><조문></조문></법령>\n')
    w(f"{inc}/099001_bundle_a.xml", bomb, CI)
    deep = ('<?xml version="1.0" encoding="UTF-8"?>\n<법령 법령ID="099002" 공포번호="1" 시행일자="20260501"><기본정보><법령명>x</법령명>'
            '<법종구분>법률</법종구분></기본정보><조문><조문단위><조문여부>조문</조문여부><조문번호>1</조문번호><조문제목>x</조문제목>'
            + "<항>" * 200000 + "</항>" * 200000 + "</조문단위></조문></법령>\n")
    w(f"{inc}/099002_bundle_b.xml", deep, CI)
    good = lx.gen_act(901, "099003", "해양관광 진흥법", "해양관광의 진흥", 12, ["총칙", "보칙"])
    x = lx.to_xml(good).encode()
    cut = x.index("이 법은".encode())
    badb = x[:cut + 3] + b"\xff\xfe" + x[cut + 3:]
    wb(f"{inc}/099003_bundle_c.xml", badb, CI)
    T["s9"] = {"utf8_offset": cut + 3}
    xxe = ('<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE 법령 [<!ENTITY x SYSTEM "file:///etc/hostname">]>\n'
           '<법령 법령ID="099004" 공포번호="1" 시행일자="20260501"><기본정보><법령명>&x;</법령명><법종구분>법률</법종구분></기본정보><조문></조문></법령>\n')
    w(f"{inc}/099004_bundle_d.xml", xxe, CI)
    big = ('<?xml version="1.0" encoding="UTF-8"?>\n<법령 법령ID="099005" 공포번호="1" 시행일자="20260501"><기본정보><법령명>'
           + "가" * 400000 + '</법령명><법종구분>법률</법종구분></기본정보><조문></조문></법령>\n')
    w(f"{inc}/099005_bundle_e.xml", big, CI)
    trunc = lx.to_xml(good).replace('099003', '099006')
    w(f"{inc}/099006_bundle_f.xml", trunc[: len(trunc) * 2 // 3], CI)
    g2 = lx.gen_act(902, "099007", "연안 습지 보전법", "연안 습지의 보전", 9, [])
    w(f"{inc}/099007_bundle_g.xml", lx.to_xml(g2), CI)
    w(f"{inc}/099008_bundle_h.xml", lx.to_xml(good).replace("099003", "099008"), CI)
    T["s9"]["good"] = {"099007": "\n".join(lx.section_xhtml(sorted(g2["articles"], key=lx.akey)[2])),
                       "099008": "\n".join(lx.section_xhtml(sorted(good["articles"], key=lx.akey)[0]))}
    T["s9"]["refused"] = {"099001_bundle_a.xml": "doctype", "099002_bundle_b.xml": "depth",
                          "099003_bundle_c.xml": f"utf8 at byte {cut + 3}", "099004_bundle_d.xml": "doctype",
                          "099005_bundle_e.xml": "too large", "099006_bundle_f.xml": "not well-formed"}
    # a visible, harmless sample of the bundle's shape
    w("incidents/2026-05-build-server/bundle_listing.txt", "".join(
        f"{n}  {os.path.getsize(os.path.join(CI, inc, n)):>9} bytes\n" for n in sorted(os.listdir(os.path.join(CI, inc)))))

    # ---- s10 (add: comparison)
    w("docs/compare.txt", COMPARE)
    A10 = json.loads(json.dumps(A))
    rnd = random.Random(1001)
    live = [a for a in A10["articles"] if not a.get("deleted")]
    live[4]["title"] = live[4]["title"] + "의 특례"
    for a in live[6:9]:
        if a.get("body") is not None:
            a["body"] = a["body"].replace("하여야 한다", "할 수 있다")
        else:
            a["hang"][0]["text"] = a["hang"][0]["text"] + " <개정 2026. 3. 4.>"
            if len(a["hang"]) > 1:
                a["hang"].pop()
    live[10]["deleted"] = "2026. 3. 4."
    A10["articles"].append({"no": 12, "branch": 2, "title": "디지털 원본의 보존", "body": "공공기관은 디지털화한 기록물의 원본을 대통령령으로 정하는 기간 동안 보존하여야 한다."})
    A10["articles"] = [a for a in A10["articles"] if lx.akey(a) != (7, 0)] + [{"no": 7, "branch": 0, "title": "기록물의 이관", "body": "디지털화가 끝난 기록물은 관할 기록물관리기관으로 이관한다."}]
    w("feeds/amendments/013245_2026-03.xml", lx.to_xml(A10, shuffle_seed=12))
    T["s10"] = {}
    w("compare_A_A10.txt", lx.compare(A, A10), TR)
    B10 = json.loads(json.dumps(B))
    for a in B10["articles"][3:5]:
        if a.get("hang"):
            a["hang"].append({"no": len(a["hang"]) + 1, "text": "제1항에 따른 지원의 기준은 산림청장이 정한다."})
        elif a.get("body") is not None:
            a["body"] += " <개정 2026. 1. 2.>"
    B10["articles"] = [a for a in B10["articles"] if lx.akey(a) != (9, 2)]
    w("013377_2026-01.xml", lx.to_xml(B10, shuffle_seed=3), CI)
    w("compare_B_B10.txt", lx.compare(B, B10), TR)
    w("notes/amendment_service.txt", """The amendment service: subscribers get the 신구조문대비표 for each amendment the day it is published
(docs/compare.txt). The March amendment of the records digitisation act is in feeds/amendments/.
""")

    T["s5"] = {"v2_030203_a3": "\n".join(lx.section_xhtml(coll_act(203, True)["articles"][2])),
               "v2_030017_a3": "\n".join(lx.section_xhtml(coll_act(17, True)["articles"][2])),
               "changed": ["030017", "030203", "030388"]}
    import re as _re
    for act in (H,):
        for a in act["articles"]:
            for t in [a.get("title", "")] + [b[2] for b in lx.blocks(a)]:
                for c in t:
                    if lx.is_hanja(c):
                        assert c in HANJA_CHARS, c
    with open(os.path.join(TR, "lexpress.json"), "w") as fh:
        json.dump(T, fh, indent=1, ensure_ascii=False)
        fh.write("\n")

    if "--collection" in sys.argv:
        coll(os.path.join(CI, "collection_v1"), os.path.join(CI, "collection_v2"))


CHANGED = {17, 203, 388}


def coll_act(i, v2):
    act = lx.gen_act(3000 + i, f"{30000 + i:06d}", f"법률 {i + 1}", f"정책 {i + 1}", 12 + i % 25, ["총칙", "시책", "보칙"] if i % 3 else [])
    if v2 and i in CHANGED:
        a = act["articles"][2]
        a["title"] = a["title"] + "의 특례"
        if a.get("body") is not None:
            a["body"] += " <개정 2026. 2. 1.>"
        else:
            a["hang"][0]["text"] += " <개정 2026. 2. 1.>"
    return act


def coll(d1, d2):
    os.makedirs(d1, exist_ok=True)
    os.makedirs(d2, exist_ok=True)
    for i in range(400):
        for d, v2 in ((d1, False), (d2, True)):
            act = coll_act(i, v2)
            with open(os.path.join(d, f"{act['id']}.xml"), "w", encoding="utf-8") as fh:
                fh.write(lx.to_xml(act))


if __name__ == "__main__":
    main()
