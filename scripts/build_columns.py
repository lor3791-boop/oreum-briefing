"""columns/*.md 중 published 날짜가 있는 칼럼을 사이트 페이지로 만든다.

생성물
- public/column/<파일이름>/index.html : 칼럼 한 편
- public/column/index.html : 주간 칼럼 목록 (게시일 최신순)
- 모든 페이지 머리글의 '주간 칼럼' 링크(href="#")를 /column/ 으로 바꿈
배포 워크플로에서 매번 실행된다. 칼럼을 올리려면 해당 md의 published: 에 게시일(YYYY-MM-DD)만 적으면 된다.
"""
import html
import pathlib
import re

BASE = pathlib.Path(__file__).resolve().parent.parent
SRC = BASE / "columns"
PUB = BASE / "public"
RED, INK, SUB = "#D9001B", "#1C1C1A", "#5B5A55"


def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)",
               lambda m: f'<a href="{html.escape(m.group(2))}" style="color:{RED}">{m.group(1)}</a>', t)
    return t


def render(md):
    out, lines, i = [], md.strip("\n").split("\n"), 0
    while i < len(lines):
        ln = lines[i]
        if not ln.strip() or ln.startswith("<?claude"):
            i += 1
        elif ln.startswith("## "):
            out.append(f'<h2 style="font-size:22px;margin:34px 0 12px;padding-left:12px;border-left:5px solid {RED}">{inline(ln[3:])}</h2>')
            i += 1
        elif ln.startswith("# "):
            i += 1
        elif ln.strip() == "---":
            out.append('<hr style="border:none;border-top:1px solid #E2E0DA;margin:30px 0 18px">')
            i += 1
        elif ln.startswith(">"):
            items = []
            while i < len(lines) and lines[i].startswith(">"):
                items.append(re.sub(r"^>\s*(\d+\.\s*)?", "", lines[i]))
                i += 1
            lis = "".join(f'<li style="margin:4px 0">{inline(x)}</li>' for x in items if x)
            out.append(f'<div style="background:#FFF4F4;border-left:5px solid {RED};border-radius:10px;padding:14px 18px 14px 14px;margin:8px 0 6px">'
                       f'<div style="font-weight:700;font-size:15px;color:{RED};margin-bottom:4px">세 줄 요약</div><ol style="margin:0;padding-left:24px">{lis}</ol></div>')
        elif ln.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
                    rows.append(cells)
                i += 1
            head = "".join(f'<th style="background:{INK};color:#fff;text-align:left;padding:10px;font-size:15px">{inline(c)}</th>' for c in rows[0])
            body = "".join("<tr>" + "".join(f'<td style="padding:10px;border-bottom:1px solid #ECEAE4;vertical-align:top">{inline(c)}</td>' for c in r) + "</tr>" for r in rows[1:])
            out.append(f'<div style="overflow-x:auto;margin:14px 0"><table style="border-collapse:collapse;width:100%;background:#fff;font-size:15px"><tr>{head}</tr>{body}</table></div>')
        elif ln.startswith("- "):
            items = []
            while i < len(lines) and lines[i].startswith("- "):
                items.append(lines[i][2:])
                i += 1
            if all(x.startswith("[ ]") for x in items):
                lis = "".join(f'<li style="list-style:none;margin:8px 0;padding-left:30px;text-indent:-30px">☐&nbsp; {inline(x[3:].strip())}</li>' for x in items)
                out.append(f'<ul style="padding:14px 18px;margin:8px 0;background:#fff;border-radius:12px">{lis}</ul>')
            else:
                lis = "".join(f'<li style="margin:6px 0">{inline(x)}</li>' for x in items)
                out.append(f'<ul style="padding-left:22px;margin:8px 0">{lis}</ul>')
        else:
            para = []
            while i < len(lines) and lines[i].strip() and not re.match(r"(#|>|\||- |---$|<\?claude)", lines[i]):
                para.append(lines[i])
                i += 1
            out.append(f'<p style="margin:10px 0">{inline(" ".join(para))}</p>')
    return "\n".join(out)


def parse(path):
    text = path.read_text(encoding="utf-8")
    _, fm, body = text.split("---\n", 2)
    meta = {}
    for ln in fm.strip().split("\n"):
        k, _, v = ln.partition(":")
        meta[k.strip()] = v.strip()
    meta["slug"] = path.stem
    meta["body"] = body
    return meta


HEAD = """<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="https://oreum-briefing.web.app/img/logo.png">
<meta property="og:url" content="https://oreum-briefing.web.app{url}">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap">
<style>body{{margin:0;background:#F7F6F3;font-family:'Noto Sans KR',sans-serif;color:#1C1C1A;line-height:1.75}}a:hover{{opacity:.8}}</style></head>
<body>
<header style="background:#FFFFFF;border-bottom:4px solid #D9001B"><div style="max-width:760px;margin:0 auto;padding:12px 20px;display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px">
<a href="/" style="display:flex;align-items:center;gap:4px;text-decoration:none"><img src="/img/logo.png" alt="돈" style="height:40px"><span style="font-weight:900;font-size:20px;color:#1C1C1A">되는 <span style="color:#D9001B">오름브리핑</span></span></a>
<nav style="display:flex;gap:4px;font-size:15px"><a href="/" style="padding:8px 10px;color:#1C1C1A;text-decoration:none;font-weight:500">오늘 브리핑</a><a href="/column/" style="padding:8px 10px;color:#D9001B;text-decoration:none;font-weight:700">주간 칼럼</a></nav></div></header>
"""

FOOT = """<div style="margin-top:36px;background:#fff;border-radius:16px;padding:20px;display:flex;align-items:center;gap:14px;flex-wrap:wrap">
<img src="/img/profile.jpg" alt="이오름" style="width:56px;height:56px;border-radius:50%;object-fit:cover;object-position:50% 22%">
<div style="flex:1;min-width:180px;line-height:1.5"><div style="font-weight:700">이오름 지역부장 <span style="font-weight:400;color:#5B5A55;font-size:14px">팜스코바이오인티 비육계열3팀</span></div>
<div style="font-size:14px;color:#5B5A55">사장님의 농장 성적표가 곧 저의 성적표입니다.</div></div>
<a href="https://pf.kakao.com/_bxkUvX/friend" style="background:#FEE500;color:#1C1C1A;font-weight:700;font-size:15px;padding:11px 16px;border-radius:10px;text-decoration:none">카톡으로 받기</a></div>
</main></body></html>
"""


def main():
    cols = [c for c in map(parse, sorted(SRC.glob("*.md"))) if re.fullmatch(r"\d{4}-\d{2}-\d{2}", c.get("published", ""))]
    cols.sort(key=lambda c: (c["published"], c["slug"]), reverse=True)
    for c in cols:
        url = f"/column/{c['slug']}/"
        d = c["published"]
        page = HEAD.format(title=html.escape(c["title"]), desc=html.escape(c.get("summary", "")), url=url)
        page += (f'<main style="max-width:760px;margin:0 auto;padding:24px 20px 48px;font-size:17px">'
                 f'<div style="font-size:14px;font-weight:700;color:{RED}">주간 칼럼</div>'
                 f'<h1 style="font-size:27px;line-height:1.4;margin:6px 0 8px">{html.escape(c["title"])}</h1>'
                 f'<div style="font-size:14px;color:{SUB}">{d[:4]}.{d[5:7]}.{d[8:]} · 이오름</div>\n'
                 + render(c["body"]) + "\n"
                 + f'<p style="margin-top:28px"><a href="/column/" style="color:{RED};font-weight:700;text-decoration:none">← 다른 칼럼 보기</a></p>'
                 + FOOT)
        (PUB / "column" / c["slug"]).mkdir(parents=True, exist_ok=True)
        (PUB / "column" / c["slug"] / "index.html").write_text(page, encoding="utf-8")

    rows = "\n".join(
        f'<a href="/column/{c["slug"]}/" style="display:block;background:#fff;border-radius:14px;padding:16px 20px;text-decoration:none;color:{INK}">'
        f'<div style="font-size:13px;color:{SUB}">{c["published"].replace("-", ".")}</div>'
        f'<div style="font-size:18px;font-weight:700;line-height:1.45;margin:2px 0">{html.escape(c["title"])}</div>'
        f'<div style="font-size:15px;color:{SUB}">{html.escape(c.get("summary", ""))}</div></a>'
        for c in cols) or f'<p style="color:{SUB}">곧 첫 칼럼이 올라옵니다.</p>'
    page = HEAD.format(title="주간 칼럼 · 돈되는 오름브리핑", desc="농장주를 위한 현장 실무 칼럼", url="/column/")
    page += (f'<main style="max-width:760px;margin:0 auto;padding:24px 20px 48px;display:flex;flex-direction:column;gap:10px">'
             f'<h1 style="font-size:24px;margin:0 0 6px">주간 칼럼</h1>{rows}' + FOOT)
    (PUB / "column").mkdir(exist_ok=True)
    (PUB / "column" / "index.html").write_text(page, encoding="utf-8")

    for f in PUB.glob("*/index.html"):
        t = f.read_text(encoding="utf-8")
        n = t.replace('<a href="#" style="padding: 10px 14px; font-weight: 500; color: #1C1C1A; text-decoration: none">주간 칼럼</a>',
                      '<a href="/column/" style="padding: 10px 14px; font-weight: 500; color: #1C1C1A; text-decoration: none">주간 칼럼</a>')
        if n != t:
            f.write_text(n, encoding="utf-8")


if __name__ == "__main__":
    main()
