"""Render the Vietnamese app runbooks (docs/guides/*.vi.md) to HTML for the meeting page (small Markdown subset)."""
import html
import re
from pathlib import Path

GUIDES = Path("/home/nghiep/projects/AA-Ecosys/.tmp-session/wt/s303-root-session/docs/guides")
ORG = "https://github.com/AdventureAsia365-Ecosys/AA-Ecosys/blob/master/docs/guides/"
BOOKS = [
    ("cis-admin-runbook", "CIS admin"),
    ("booking-admin-runbook", "Booking admin"),
    ("crm-runbook", "CRM đại lý"),
    ("content-studio-runbook", "Content studio"),
    ("tripplanner-runbook", "TripPlanner"),
]


def _inline(t: str, base: str) -> str:
    t = html.escape(t, quote=False)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![*\w])\*([^*\n]+)\*(?!\*)", r"<em>\1</em>", t)

    def link(m):
        label, url = m.group(1), html.unescape(m.group(2))
        if not re.match(r"https?://", url):
            if url.startswith("#"):
                return label
            url = base + url
        return f'<a href="{html.escape(url)}" target="_blank" rel="noopener">{label}</a>'

    return re.sub(r"!?\[([^\]]+)\]\(([^)\s]+)\)", link, t)


def md_to_html(md: str, base: str = ORG) -> str:
    md = re.sub(r"^---\n.*?\n---\n", "", md, flags=re.S)
    out, lines, i = [], md.split("\n"), 0
    while i < len(lines):
        ln = lines[i]
        if not ln.strip():
            i += 1
            continue
        if ln.startswith("```"):
            j = i + 1
            while j < len(lines) and not lines[j].startswith("```"):
                j += 1
            out.append("<pre>" + html.escape("\n".join(lines[i + 1:j])) + "</pre>")
            i = j + 1
            continue
        m = re.match(r"^(#{1,6})\s+(.*)", ln)
        if m:
            lv = min(len(m.group(1)) + 2, 6)
            out.append(f"<h{lv}>{_inline(m.group(2), base)}</h{lv}>")
            i += 1
            continue
        if ln.lstrip().startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|?\s*:?-{2,}", lines[i + 1]):
            hdr = [c.strip() for c in ln.strip().strip("|").split("|")]
            j, rows = i + 2, []
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                rows.append([c.strip() for c in lines[j].strip().strip("|").split("|")])
                j += 1
            th = "".join(f"<th>{_inline(c, base)}</th>" for c in hdr)
            tb = "".join("<tr>" + "".join(f"<td>{_inline(c, base)}</td>" for c in r) + "</tr>" for r in rows)
            out.append(f'<div class="scroll"><table class="stack rb"><thead><tr>{th}</tr></thead><tbody>{tb}</tbody></table></div>')
            i = j
            continue
        if re.match(r"^\s*([-*]|\d+\.)\s+", ln):
            ordered = bool(re.match(r"^\s*\d+\.", ln))
            items, j = [], i
            while j < len(lines) and (re.match(r"^\s*([-*]|\d+\.)\s+", lines[j]) or (lines[j].startswith("  ") and lines[j].strip())):
                if re.match(r"^\s*([-*]|\d+\.)\s+", lines[j]):
                    items.append(re.sub(r"^\s*([-*]|\d+\.)\s+", "", lines[j]))
                else:
                    items[-1] += " " + lines[j].strip()
                j += 1
            tag = "ol" if ordered else "ul"
            out.append(f"<{tag}>" + "".join(f"<li>{_inline(x, base)}</li>" for x in items) + f"</{tag}>")
            i = j
            continue
        if ln.startswith(">"):
            j, buf = i, []
            while j < len(lines) and lines[j].startswith(">"):
                buf.append(lines[j].lstrip("> "))
                j += 1
            out.append(f'<div class="adv">{_inline(" ".join(buf), base)}</div>')
            i = j
            continue
        j, buf = i, []
        while j < len(lines) and lines[j].strip() and not re.match(r"^(#|\||```|>|\s*([-*]|\d+\.)\s)", lines[j]):
            buf.append(lines[j].strip())
            j += 1
        out.append(f"<p>{_inline(' '.join(buf), base)}</p>")
        i = j
    return "\n".join(out)


def build():
    res = []
    for slug, label in BOOKS:
        p = GUIDES / f"{slug}.vi.md"
        if not p.exists():
            continue
        md = p.read_text()
        t = re.search(r"^title:\s*\"?(.*?)\"?\s*$", md, re.M)
        res.append({"slug": slug, "label": label, "title": t.group(1) if t else label,
                    "html": md_to_html(md), "url": ORG + slug + ".vi.md", "en": ORG + slug + ".md"})
    return res
