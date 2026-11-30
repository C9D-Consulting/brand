#!/usr/bin/env python3
"""C9D Consulting HTML build (The Dossier, screen mode).

Markdown with the C9D Consulting front matter in, one branded HTML page out.
Same source dialect as c9d_docx_build.py, so one .md builds both files.

  python3 c9d_html_build.py build  source.md output.html            # standalone page
  python3 c9d_html_build.py build  source.md output.html --artifact # fragment for the Artifact tool
  python3 c9d_html_build.py check  source.md output.html [--draft]  # parity + voice checks

Tokens: the dark, light and print palettes, the attribution line and the closing line are
read from the brand repo's tokens.json (--tokens PATH, $C9D_TOKENS, the repo copy, ./tokens.json
beside this script, or fetched from github.com/C9D-Consulting/brand; --refresh-tokens re-fetches).
Nothing is compiled in.

No dependencies beyond the Python 3 standard library.
"""
import html
import os
import re
import sys
from collections import Counter
from datetime import date

VERSION = "2.0"

REQUIRED_KEYS = ["file_id", "classification", "title", "subtitle",
                 "prepared_for", "prepared_by", "version", "section_marker"]
CLASSIFICATIONS = {"OPERATING EVIDENCE", "REFERENCE DESIGN", "CLIENT CONFIDENTIAL", "INTERNAL DRAFT", "REFUSED"}

# ---- tokens: read from the brand repo's tokens.json, never compiled in -------------------
# Same resolution order as c9d_pdf_build.py and c9d_docx_build.py: --tokens PATH, $C9D_TOKENS,
# the repo copy when run from the brand repo's generators/ folder, tokens.json beside this
# script, then the source of record on GitHub (cached beside this script).
TOKENS_URL = ("https://raw.githubusercontent.com/C9D-Consulting/brand/main/"
              "c9d-consulting-brand/assets/tokens.json")
HERE = os.path.dirname(os.path.abspath(__file__))
BRAND = {}
TOKEN_ORDER = [("ground", "bg"), ("ground", "bg-2"), ("ground", "bg-3"), ("ground", "paper"),
               ("rule", "rule"), ("rule", "rule-bright"),
               ("ink", "ink-bright"), ("ink", "ink"), ("ink", "ink-mute"), ("ink", "ink-dim"),
               ("signal", "stamp"), ("signal", "stamp-dim"), ("crit", "classified")]

def load_tokens(path=None, refresh=False):
    import json, urllib.request
    repo = os.path.join(HERE, "..", "c9d-consulting-brand", "assets", "tokens.json")
    cands = [path, os.environ.get("C9D_TOKENS"), repo, os.path.join(HERE, "tokens.json")]
    src = next((c for c in cands if c and os.path.exists(c)), None)
    cache = os.path.join(HERE, "tokens.json")
    if src is None or refresh:
        try:
            data = urllib.request.urlopen(TOKENS_URL, timeout=20).read()
            open(cache, "wb").write(data); src = cache
        except Exception as e:
            if src is None:
                sys.exit(f"tokens.json not found and could not be fetched ({e}). "
                         "Pass --tokens path/to/c9d-consulting-brand/assets/tokens.json.")
    d = json.load(open(src, encoding="utf8"))
    pal = lambda mode: {k: d["color"][mode][g][k]["value"] for g, k in TOKEN_ORDER}
    BRAND.update(source=src, dark=pal("dark"), light=pal("light"),
                 document=pal("document") if "document" in d["color"] else pal("light"),
                 attribution=d["naming"]["founder"]["attribution"],
                 closing=d["naming"]["tagline"]["value"])
    return BRAND

def css_vars(p):
    return "".join(f"--{k}:{v};" for k, v in p.items())

def render_css():
    """CSS with the palettes filled from tokens.json. Document mode (light paper) is the
    default; front matter `mode: dark` switches the screen palette. Print is always
    document mode on white paper."""
    doc = BRAND["document"]
    prnt = dict(doc, bg=doc["paper"])
    return (CSS.replace("/*@DOC@*/", css_vars(doc))
               .replace("/*@DARK@*/", css_vars(BRAND["dark"]))
               .replace("/*@PRINT@*/", css_vars(prnt)))

FONTS_HREF = ("https://fonts.googleapis.com/css2?family=Inter+Tight:wght@400..700"
              "&family=Instrument+Serif:ital@1&family=JetBrains+Mono:wght@400..600&display=swap")

CSS = r"""
/* Document mode (brand v3.0). Evidence-based reading defaults: dark ink on light paper,
   17px body, 64-68 character measure, sentence-case headings, no letterspaced caps in
   the reading flow, summary first. See references/document-system.md. */
:root{
  /*@DOC@*/
  --accent:var(--stamp-dim);
  --font-sans:'Inter Tight',Inter,-apple-system,system-ui,sans-serif;
  --font-italic:'Instrument Serif',Georgia,serif;
  --font-mono:'JetBrains Mono',ui-monospace,SFMono-Regular,Menlo,monospace;
  --measure:40rem;--wide:56rem;
  color-scheme:light;
}
:root[data-mode="dark"]{
  /*@DARK@*/
  --accent:var(--stamp);
  color-scheme:dark;
}
*,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
html,body{background:var(--bg);color:var(--ink)}
body{font-family:var(--font-sans);font-size:17px;line-height:1.62;font-weight:400;
  font-feature-settings:'tnum' 0;-webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility}
a{color:var(--stamp);text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:3px;
  text-decoration-color:color-mix(in srgb,var(--stamp) 40%,transparent)}
a:hover{text-decoration-color:var(--stamp)}
strong{font-weight:600;color:var(--ink-bright)}
em{font-style:italic}
code{font-family:var(--font-mono);font-size:.86em;color:var(--ink-bright)}
.ph{color:var(--stamp);font-weight:500}
.wordmark{font-weight:500;letter-spacing:-0.03em;color:var(--ink-bright);white-space:nowrap}
.wordmark__c9d{color:var(--stamp)}
.shell{max-width:var(--wide);margin:0 auto;padding:0 32px}

/* masthead: one quiet line */
.mast{display:flex;justify-content:space-between;align-items:center;gap:16px;
  padding:20px 0 16px;border-bottom:1px solid var(--rule);font-size:14px}
.mast .wordmark{font-size:16px}
.mast__meta{display:flex;align-items:center;gap:12px;white-space:nowrap;color:var(--ink-dim);font-size:13px}
.tag{display:inline-block;font-size:12.5px;font-weight:600;line-height:1;padding:5px 8px 5px;
  border-radius:3px;background:var(--bg-2);color:var(--ink-mute);border:1px solid var(--rule);white-space:nowrap}
.tag--class{color:var(--stamp);border-color:color-mix(in srgb,var(--stamp) 35%,transparent);background:transparent}
.tag--refused{color:var(--classified);border-color:var(--classified)}
.tag--verified{color:var(--ink);background:var(--bg-2)}
.tag--soft{background:transparent;color:var(--ink-mute)}

/* title block: compact, answers who and what in one screen */
.head{padding:48px 0 32px}
.head h1{font-size:clamp(34px,4.6vw,46px);font-weight:600;letter-spacing:-0.025em;line-height:1.1;
  color:var(--ink-bright);max-width:22ch;text-wrap:balance}
.head__sub{margin-top:12px;font-size:20px;line-height:1.45;color:var(--ink-mute);max-width:36em;text-wrap:pretty}
.facts{display:grid;grid-template-columns:repeat(3,auto);justify-content:start;gap:8px 48px;margin-top:28px;
  padding-top:16px;border-top:1px solid var(--rule)}
.facts div{display:flex;flex-direction:column;gap:2px}
.facts dt{font-size:13px;font-weight:500;color:var(--ink-dim)}
.facts dd{font-size:15px;color:var(--ink)}

/* summary first */
.summary{margin:8px 0 40px;padding:20px 24px;background:var(--bg-2);border-left:4px solid var(--accent);
  border-radius:0 4px 4px 0;max-width:calc(var(--measure) + 48px)}
.summary__label{display:block;font-size:13px;font-weight:600;color:var(--stamp);margin-bottom:6px}
.summary p{font-size:19px;line-height:1.5;color:var(--ink-bright)}

/* contents: compact, two columns */
.contents{margin:0 0 8px;padding:16px 0 20px;border-top:1px solid var(--rule);border-bottom:1px solid var(--rule)}
.contents__label{display:block;font-size:13px;font-weight:600;color:var(--ink-dim);margin-bottom:8px}
.contents ol{list-style:none;columns:2;column-gap:48px}
.contents li{break-inside:avoid;padding:3px 0}
.contents a{display:flex;gap:10px;color:var(--ink);text-decoration:none;font-size:15px}
.contents a:hover{color:var(--stamp)}
.contents .n{min-width:1.4em;color:var(--stamp);font-weight:600;font-variant-numeric:tabular-nums}

/* reading column */
.prose{padding:8px 0 48px}
.prose p,.prose ul,.prose ol,.prose h3,.prose h4,.points{max-width:var(--measure)}
.prose > p,.section > p{margin-bottom:16px;text-wrap:pretty}
.section{padding-top:48px;scroll-margin-top:16px}
.section h2{font-size:28px;font-weight:600;letter-spacing:-0.02em;
  line-height:1.2;color:var(--ink-bright);padding-bottom:12px;margin-bottom:20px;border-bottom:1px solid var(--rule);
  text-wrap:balance}
.section h2 .n,.section h2 .lbl{display:inline-block;margin-right:.45em}
.section h2 .n{color:var(--stamp);font-variant-numeric:tabular-nums}
.section h2 + .points{border-top:0}
.section h2 .lbl{font-size:14px;font-weight:600;color:var(--stamp);letter-spacing:0}
.prose h3{font-size:20px;font-weight:600;letter-spacing:-0.01em;line-height:1.3;color:var(--ink-bright);
  margin:32px 0 10px}
.prose h4{font-size:17px;font-weight:600;color:var(--ink-bright);margin:24px 0 6px}
.prose ul,.prose ol{list-style:none;margin:0 0 18px}
.prose li{position:relative;padding-left:28px;margin-bottom:8px}
.prose ul > li::before{content:"";position:absolute;left:6px;top:.72em;width:6px;height:6px;border-radius:50%;
  background:var(--accent)}
.prose ol{counter-reset:n}
.prose ol > li{counter-increment:n}
.prose ol > li::before{content:counter(n) ".";position:absolute;left:0;font-weight:600;color:var(--stamp);
  font-variant-numeric:tabular-nums}
.sig{font-family:var(--font-mono);color:var(--ink-dim)}

/* key points: "**Label.** text" paragraphs become a scannable label column */
.points{margin:0 0 20px;border-top:1px solid var(--rule)}
.point{display:grid;grid-template-columns:11rem 1fr;gap:20px;padding:14px 0;border-bottom:1px solid var(--rule)}
.point dt{font-weight:600;color:var(--ink-bright);line-height:1.45}
.point dd{min-width:0}
.point dd p + p,.point dd p + ul,.point dd p + ol{margin-top:10px}
.point dd ul,.point dd ol{margin-bottom:0}

/* tables: readable size, quiet header, hairlines */
.table-wrap{margin:8px 0 24px;overflow-x:auto}
table{width:100%;border-collapse:collapse;font-size:15px;line-height:1.5}
th{font-size:13px;font-weight:600;color:var(--ink-mute);text-align:left;padding:8px 14px 8px 0;
  border-bottom:1.5px solid var(--rule-bright);vertical-align:bottom}
td{padding:10px 14px 10px 0;border-bottom:1px solid var(--rule);vertical-align:top;color:var(--ink)}
td:first-child{font-weight:600;color:var(--ink-bright)}
th:last-child,td:last-child{padding-right:0}
td.nw{white-space:nowrap}
td .tag{font-weight:500}

/* footer */
.foot{border-top:1px solid var(--rule);padding:24px 0 40px;display:flex;flex-wrap:wrap;
  justify-content:space-between;gap:12px 32px;align-items:baseline;font-size:13.5px;color:var(--ink-mute)}
.foot__brand{display:flex;flex-wrap:wrap;gap:4px 12px;align-items:baseline}
.foot__brand .wordmark{font-size:15px}
.foot__meta{display:flex;flex-wrap:wrap;gap:4px 20px;color:var(--ink-dim)}
.foot__closer{flex-basis:100%;font-family:var(--font-italic);font-style:italic;font-size:18px;color:var(--ink-mute)}

@media (max-width:720px){
  .shell{padding:0 18px}
  .mast__meta .v{display:none}
  .head{padding:32px 0 24px}
  .head__sub{font-size:18px}
  .facts{grid-template-columns:1fr;gap:10px}
  .summary{padding:16px 18px}
  .summary p{font-size:18px}
  .contents ol{columns:1}
  .section{padding-top:36px}
  .section h2{font-size:24px}
  .point{grid-template-columns:1fr;gap:4px}
  table{font-size:14px}
}

@media print{
  @page{size:Letter;margin:0.75in 0.9in 0.8in}
  :root,:root[data-mode="dark"]{
    /*@PRINT@*/--accent:var(--stamp-dim);color-scheme:light;
  }
  html,body{background:#fff!important}
  body{font-size:11.5pt;line-height:1.5;-webkit-print-color-adjust:exact;print-color-adjust:exact}
  .shell{max-width:none;padding:0}
  .mast{padding-top:0}
  .head{padding:22pt 0 16pt}
  .head h1{font-size:26pt}
  .head__sub{font-size:13pt}
  .facts dd{font-size:10.5pt}.facts dt{font-size:9pt}
  .summary{margin-bottom:18pt;break-inside:avoid}
  .summary p{font-size:12pt}
  .contents{display:none}
  .prose p,.prose ul,.prose ol,.prose h3,.prose h4{max-width:4.8in}
  .summary{max-width:5.6in}
  .points{max-width:none}
  .point dd p,.point dd ul,.point dd ol{max-width:none}
  .section{padding-top:20pt}
  .section h2{font-size:16pt;margin-bottom:10pt;break-after:avoid}
  .prose h3{font-size:12.5pt;margin-top:16pt;break-after:avoid}
  .prose h4{break-after:avoid}
  .point{grid-template-columns:1.45in 1fr;gap:14pt;padding:7pt 0;break-inside:avoid}
  table{font-size:10pt}
  th{font-size:9pt}
  td,th{padding-top:5pt;padding-bottom:5pt}
  .table-wrap{overflow:visible}
  .table-wrap.keep{break-inside:avoid}
  tr{break-inside:avoid}
  thead{display:table-header-group}
  a{text-decoration:none;color:inherit}
  .foot{break-inside:avoid;padding:14pt 0 0;font-size:9pt}
  .foot__closer{font-size:13pt}
}
"""

# ---------------------------------------------------------------- parsing

def parse_front_matter(text):
    if not text.startswith("---"):
        sys.exit("error: source has no YAML front matter")
    end = text.find("\n---", 3)
    if end < 0:
        sys.exit("error: front matter is not closed with ---")
    fm = {}
    for line in text[3:end].strip().splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        k, _, v = line.partition(":")
        v = v.strip()
        if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
            v = v[1:-1]
        fm[k.strip()] = v
    missing = [k for k in REQUIRED_KEYS if not fm.get(k)]
    if missing:
        sys.exit("error: front matter missing " + ", ".join(missing))
    fm["classification"] = fm["classification"].upper()
    if fm["classification"] not in CLASSIFICATIONS:
        sys.exit("error: classification must be one of " + ", ".join(sorted(CLASSIFICATIONS)))
    body = text[end + 4:].lstrip("\n")
    return fm, body


def slug(s):
    s = re.sub(r"<[^>]+>", "", s)
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-") or "section"


def inline(s):
    """Escape, then apply the dialect's inline marks."""
    stash = []

    def keep(fragment):
        stash.append(fragment)
        return f"\x00{len(stash) - 1}\x00"

    s = re.sub(r"`([^`]+)`", lambda m: keep(f"<code>{html.escape(m.group(1))}</code>"), s)
    s = html.escape(s, quote=False)
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+|mailto:[^)\s]+|#[^)\s]*)\)",
               lambda m: keep(f'<a href="{html.escape(m.group(2))}">{m.group(1)}</a>'), s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\*\w])\*(?!\s)(.+?)(?<!\s)\*(?![\*\w])", r"<em>\1</em>", s)
    s = re.sub(r"\[([^\]]+)\]", r'<span class="ph">[\1]</span>', s)
    s = re.sub(r"_{20,}", lambda m: f'<span class="sig">{m.group(0)}</span>', s)
    s = re.sub(r"\x00(\d+)\x00", lambda m: stash[int(m.group(1))], s)
    return s


def eyebrow_for(label):
    label = label.strip()
    if re.fullmatch(r"\d+", label):
        return f"SECTION {int(label):02d}"
    return label.upper()


def split_row(line):
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    return [c.strip() for c in re.split(r"(?<!\\)\|", line)]


STATUS_WORD = re.compile(r"[A-Z][A-Z\- ]{2,22}")
LEAD_IN = re.compile(r"\*\*([^*]{2,80}?[.:?])\*\*\s+(.+)")


def cell_html(c):
    """Status words in all caps (VERIFIED, REPORTED, OPEN) render as quiet sentence-case tags:
    lowercase reads faster than capitals and the tag keeps the column scannable."""
    if STATUS_WORD.fullmatch(c) and not re.fullmatch(r"[A-Z]{2,4}", c):
        kind = "verified" if c in ("VERIFIED", "CONFIRMED", "DONE", "SIGNED") else "soft"
        return f'<span class="tag tag--{kind}">{html.escape(c.capitalize())}</span>'
    return inline(c)


def list_html(lines, i, n):
    ordered = bool(re.match(r"\s*\d+[.)]\s+", lines[i]))
    pat = r"\s*\d+[.)]\s+" if ordered else r"\s*[-*+]\s+"
    items = []
    while i < n and re.match(pat, lines[i]):
        items.append(re.sub("^" + pat, "", lines[i])); i += 1
    tag = "ol" if ordered else "ul"
    return f"<{tag}>" + "".join(f"<li>{inline(x)}</li>" for x in items) + f"</{tag}>", i


def parse_body(md):
    """Return (lede, blocks html list, toc entries).
    toc entries: (number or label, title html, id)."""
    lines = md.splitlines()
    out, toc = [], []
    lede = None
    i, n = 0, len(lines)
    in_section = False
    points = []          # open key-point group: list of (label, [html...])
    seen_ids = Counter()

    def flush_points():
        if points:
            rows = "".join(f'<div class="point"><dt>{lab}</dt><dd>{"".join(parts)}</dd></div>'
                           for lab, parts in points)
            out.append(f'<dl class="points">{rows}</dl>')
            points.clear()

    def close_section():
        nonlocal in_section
        flush_points()
        if in_section:
            out.append("</section>")
            in_section = False

    while i < n:
        line = lines[i]
        s = line.strip()
        if not s or re.fullmatch(r"-{3,}|\*{3,}|_{3,}", s):
            i += 1
            continue
        if s.startswith("# "):
            # Title lives in the head block. A whole-line *description* under it is the summary.
            i += 1
            while i < n and not lines[i].strip():
                i += 1
            if i < n and re.fullmatch(r"\*[^*].*[^*]\*", lines[i].strip()):
                lede = inline(lines[i].strip()[1:-1])
                i += 1
            continue
        if s.startswith("## "):
            close_section()
            head = s[3:].strip()
            head = re.sub(r"^(\d+)\.\s+", r"\1 · ", head)
            num, lbl = "", ""
            if " · " in head:
                label, title = head.split(" · ", 1)
                if re.fullmatch(r"\d+", label.strip()):
                    num = str(int(label))
                else:
                    lbl = label.strip()
            else:
                title = head
            sid = slug(title)
            seen_ids[sid] += 1
            if seen_ids[sid] > 1:
                sid = f"{sid}-{seen_ids[sid]}"
            toc.append((num or lbl, inline(title), sid))
            mark = (f'<span class="n">{num}</span>' if num else
                    f'<span class="lbl">{html.escape(lbl)}</span>' if lbl else "")
            out.append(f'<section class="section" id="{sid}">')
            out.append(f"<h2>{mark}<span>{inline(title)}</span></h2>")
            in_section = True
            i += 1
            continue
        if s.startswith("#### "):
            flush_points(); out.append(f"<h4>{inline(s[5:])}</h4>"); i += 1; continue
        if s.startswith("### "):
            flush_points(); out.append(f"<h3>{inline(s[4:])}</h3>"); i += 1; continue
        if s.startswith("|"):
            flush_points()
            rows = []
            while i < n and lines[i].strip().startswith("|"):
                rows.append(lines[i]); i += 1
            header = split_row(rows[0])
            body_rows = [split_row(r) for r in rows[1:]
                         if not re.fullmatch(r"\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?", r.strip())]
            keep = " keep" if len(body_rows) <= 5 else ""
            t = [f'<div class="table-wrap{keep}"><table><thead><tr>']
            t += [f"<th>{inline(c)}</th>" for c in header]
            t.append("</tr></thead><tbody>")
            for r in body_rows:
                r = r + [""] * (len(header) - len(r))
                cells = []
                for c in r[:len(header)]:
                    nw = ' class="nw"' if len(c) <= 12 and " " not in c else ""
                    cells.append(f"<td{nw}>{cell_html(c)}</td>")
                t.append("<tr>" + "".join(cells) + "</tr>")
            t.append("</tbody></table></div>")
            out.append("".join(t))
            continue
        if re.match(r"[-*+]\s+|\d+[.)]\s+", s):
            block, i = list_html(lines, i, n)
            if points:
                points[-1][1].append(block)   # a list right after a key point belongs to it
            else:
                out.append(block)
            continue
        para = []
        while i < n and lines[i].strip() and not re.match(r"\s*(#{1,4} |\||[-*+]\s+|\d+[.)]\s+)", lines[i]):
            para.append(lines[i].strip()); i += 1
        text = " ".join(para)
        m = LEAD_IN.fullmatch(text)
        if m:
            points.append((inline(m.group(1).rstrip(".:")), [f"<p>{inline(m.group(2))}</p>"]))
            continue
        flush_points()
        out.append(f"<p>{inline(text)}</p>")
    close_section()
    return lede, out, toc

# ---------------------------------------------------------------- render

def wordmark():
    return '<span class="wordmark"><span class="wordmark__c9d">C9D</span> Consulting</span>'


def classification_tag(c):
    kind = "tag--refused" if c == "REFUSED" else "tag--class"
    return f'<span class="tag {kind}">{html.escape(c.capitalize())}</span>'


def render(fm, body_md, artifact=False):
    lede, blocks, toc = parse_body(body_md)
    esc = lambda k: html.escape(fm[k])
    mode = fm.get("mode", "document").lower()
    year = date.today().year
    desc = html.escape(fm.get("description") or fm["subtitle"])

    toc_html = ""
    if len(toc) >= 4:
        toc_html = ('<nav class="contents" aria-label="Contents"><span class="contents__label">Contents</span><ol>'
                    + "".join(f'<li><a href="#{sid}"><span class="n">{html.escape(k)}</span>'
                              f"<span>{t}</span></a></li>" for k, t, sid in toc)
                    + "</ol></nav>")
    summary = (f'<aside class="summary" aria-label="Summary"><span class="summary__label">Summary</span>'
               f"<p>{lede}</p></aside>") if lede else ""

    page = f"""<div class="page">
<div class="shell">
<header class="mast">
  {wordmark()}
  <span class="mast__meta"><span class="v">{esc('version')}</span>{classification_tag(fm['classification'])}</span>
</header>
<section class="head" aria-label="Title">
  <h1>{esc('title')}</h1>
  <p class="head__sub">{inline(fm['subtitle'])}</p>
  <dl class="facts">
    <div><dt>Prepared for</dt><dd>{esc('prepared_for')}</dd></div>
    <div><dt>Prepared by</dt><dd>{esc('prepared_by')}</dd></div>
    <div><dt>Version</dt><dd>{esc('version')}</dd></div>
  </dl>
</section>
{summary}
{toc_html}
<main class="prose">
{chr(10).join(blocks)}
</main>
<footer class="foot">
  <div class="foot__brand">{wordmark()}<span>{html.escape(BRAND["attribution"])}</span></div>
  <div class="foot__meta"><span>c9d.consulting</span><span>{esc('file_id')} · {esc('version')}</span><span>© {year} C9D Consulting LLC</span></div>
  <div class="foot__closer">{html.escape(BRAND["closing"])}</div>
</footer>
</div>
</div>"""

    title = f"{fm['title']} · C9D Consulting"
    fonts = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
             '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
             f'<link rel="stylesheet" href="{html.escape(FONTS_HREF)}">')
    mode_script = ('<script>document.documentElement.setAttribute("data-mode","dark")</script>'
                   if mode == "dark" else "")
    head_bits = (f"<title>{html.escape(title)}</title>\n"
                 f'<meta name="description" content="{desc}">\n'
                 f'<meta name="generator" content="c9d_html_build {VERSION}">\n'
                 f"{fonts}\n<style>{render_css()}</style>")
    if artifact:
        return f"{head_bits}\n{mode_script}\n{page}\n"
    root_attr = ' data-mode="dark"' if mode == "dark" else ""
    return f"""<!doctype html>
<html lang="en"{root_attr}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{head_bits}
</head>
<body>
{page}
</body>
</html>
"""

# ---------------------------------------------------------------- checks

REFUSED = [r"\btransform(ation|ative|s|ed|ing)?\b", r"\bjourney\b", r"\binnovat(ive|ion)\b",
           r"\bempower(ment|s|ed|ing)?\b", r"\bAI maturity model\b", r"\bAI cent(er|re) of excellence\b"]
WATCH = [r"\bthought leader(ship)?\b", r"\bbest-in-class\b", r"\bworld-class\b", r"\bindustry-leading\b",
         r"\bsynerg(y|ies)\b", r"\bleverag(e|es|ed|ing)\b", r"\bbandwidth\b", r"\bcircle back\b",
         r"\btouch base\b", r"\bdigital transformation\b", r"\bAI strategy roadmap\b", r"\bfractional CTO\b",
         r"\bwatchers?\b"]


def words(text):
    return Counter(w.lower() for w in re.findall(r"[A-Za-z0-9$%']+", text))


def html_text(h):
    h = re.sub(r"(?s)<(style|script|title)[^>]*>.*?</\1>", " ", h)
    h = re.sub(r"(?s)<nav .*?</nav>", " ", h)
    h = re.sub(r"<[^>]+>", " ", h)
    return html.unescape(h)


def md_text(body):
    t = re.sub(r"(?m)^#\s+.*$", " ", body)            # title lives on the cover
    t = re.sub(r"(?m)^\s*\|?\s*:?-{2,}.*$", " ", t)   # table separators
    t = re.sub(r"\[([^\]]+)\]\((?:[^)]+)\)", r"\1", t)  # link targets
    t = re.sub(r"(?m)^\s*\d+[.)]\s+", " ", t)         # list numbers render as CSS counters
    t = re.sub(r"(?m)^(##\s+)\d+\s*[·.]\s+", r"\1", t)  # numeric section labels become SECTION 0N
    return t


def check(src, out_path, draft=False):
    text = open(src, encoding="utf-8").read()
    fm, body = parse_front_matter(text)
    h = open(out_path, encoding="utf-8").read()
    problems, warnings = [], []

    src_words = words(md_text(body))
    out_words = words(html_text(h))
    missing = src_words - out_words
    if missing:
        problems.append("parity: words in source missing from HTML: " + ", ".join(
            f"{w}×{c}" for w, c in missing.most_common(20)))

    prose = body + "\n" + fm["title"] + "\n" + fm["subtitle"]
    if "\u2014" in prose:
        problems.append(f"voice: {prose.count(chr(0x2014))} em-dash(es) in source")
    bare = [m.group(0) for m in re.finditer(r"\bC9D\b(?! Consulting)(?! Holdings)(?!-)", prose)]
    if bare:
        problems.append(f"voice: bare 'C9D' used {len(bare)} time(s); write 'C9D Consulting'")
    for pat in REFUSED:
        hits = re.findall(pat, prose, re.I)
        if hits:
            problems.append(f"voice: refused vocabulary /{pat}/ ({len(hits)})")
    for pat in WATCH:
        if re.search(pat, prose, re.I):
            warnings.append(f"voice: watch-list term /{pat}/ (derived list, confirm intent)")
    brackets = re.findall(r"(?<!\])\[[^\]]+\](?!\()", body)
    if brackets and not draft:
        problems.append(f"placeholders: {len(brackets)} unresolved [bracket](s), e.g. {brackets[0]}")
    attr = BRAND["attribution"]
    if attr not in h:
        problems.append("chrome: attribution line missing")
    elif re.search(re.escape(attr) + r"[.,;:]", h):
        problems.append("chrome: attribution carries trailing punctuation")
    if re.search(r"https?://(?!fonts\.googleapis\.com|fonts\.gstatic\.com)[^\"'\s)]+\.(js|css)\b", h):
        problems.append("self-contained: external script or stylesheet other than Google Fonts")
    title_lines = len(fm["title"])
    if title_lines > 48:
        warnings.append(f"cover: title is {title_lines} characters; aim for two lines (about 32)")

    for w in warnings:
        print("WARN ", w)
    for p in problems:
        print("FAIL ", p)
    if not problems:
        print("PASS  parity, voice, placeholders, chrome")
    return 1 if problems else 0

# ---------------------------------------------------------------- cli

def main(argv):
    if len(argv) < 4 or argv[1] not in ("build", "check"):
        print(__doc__)
        return 2
    cmd, src, dst = argv[1], argv[2], argv[3]
    tok = argv[argv.index("--tokens") + 1] if "--tokens" in argv else None
    load_tokens(tok, refresh="--refresh-tokens" in argv)
    if cmd == "check":
        return check(src, dst, draft="--draft" in argv)
    fm, body = parse_front_matter(open(src, encoding="utf-8").read())
    open(dst, "w", encoding="utf-8").write(render(fm, body, artifact="--artifact" in argv))
    print(f"built {dst} ({'artifact fragment' if '--artifact' in argv else 'standalone'})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
