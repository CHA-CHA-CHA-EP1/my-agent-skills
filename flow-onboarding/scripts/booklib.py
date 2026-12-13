"""Single-file paged HTML book with hand-drawn SVG diagrams. Needs: pip install markdown"""
import re, html, pathlib
import markdown

NAR = 0
def wrap(t, n):
    lines, cur = [], ''
    for tok in re.findall(r'[^\-/ .]*[\-/ .]|[^\-/ .]+$', t):
        if cur and len(cur + tok) > n:
            lines.append(cur.rstrip()); cur = tok
        else:
            cur += tok
    return lines + [cur.rstrip()]

def seq(names, steps, label):
    global NAR
    NAR += 1
    ar = "ar%d" % NAR
    n = len(names); gap = 152 if n > 4 else 230; side = 76
    W = side * 2 + gap * (n - 1); X = [side + i * gap for i in range(n)]
    heads = [wrap(x, 19) for x in names]; hh = 16 * max(map(len, heads)) + 14
    out = []; y = 10 + hh + 8; num = 0
    def text(x, top, lines, cls):
        return ''.join(f'<text x="{x:.0f}" y="{top+i*15}" text-anchor="middle" class="{cls}">{html.escape(l)}</text>' for i, l in enumerate(lines))
    for s in steps:
        if s[0] == 'msg':
            _, a, b, t, back = s
            num += 1
            span = abs(X[b] - X[a]); parts = []
            for i, p in enumerate(t.split('\n')):
                parts += wrap((f'{num}. ' if i == 0 else '') + p, int(span / 6.4))
            y += 22 + 15 * len(parts)
            out.append(text((X[a] + X[b]) / 2, y - 7 - 15 * (len(parts) - 1), parts, 't'))
            d = ' stroke-dasharray="5 4"' if back else ''
            out.append(f'<line x1="{X[a]:.0f}" y1="{y}" x2="{X[b]:.0f}" y2="{y}" class="l"{d} marker-end="url(#{ar})"/>')
        else:
            _, a, t = s
            parts = wrap(t, 21); w = 144; x = X[a] - w / 2; h = 15 * len(parts) + 12
            y += 14
            out.append(f'<rect x="{x:.0f}" y="{y}" width="{w}" height="{h}" rx="4" class="n"/>')
            out.append(text(X[a], y + 17, parts, 't'))
            y += h
    H = y + 24
    head = ''.join(f'<line x1="{x:.0f}" y1="{10+hh}" x2="{x:.0f}" y2="{H-8}" class="life"/><rect x="{x-72:.0f}" y="10" width="144" height="{hh}" rx="4" class="b"/>' + text(x, 10 + (hh - 15*len(l))/2 + 12, l, 'h') for x, l in zip(X, heads))
    return f'<div class="fig"><svg viewBox="0 0 {W} {H}" style="max-width:{W}px" role="img" aria-label="{label}"><defs><marker id="{ar}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" class="h"/></marker></defs>{head}{"".join(out)}</svg></div>'

def l3(names, steps, label):
    """L3 sequence with tasks. steps: ('msg', a, b, tag, text, is_reply) or ('task', participant, tag, text)."""
    global NAR
    NAR += 1
    ar = f'l3{NAR}'
    gap, side = 250, 125
    W = side * 2 + gap * (len(names) - 1); X = [side + i * gap for i in range(len(names))]
    heads = [wrap(x, 24) for x in names]; hh = 16 * max(map(len, heads)) + 14
    out = []; y = 10 + hh + 8
    def text(x, top, lines, cls, anchor='middle'):
        return ''.join(f'<text x="{x:.0f}" y="{top+i*15}" text-anchor="{anchor}" class="{cls}">{html.escape(l)}</text>' for i, l in enumerate(lines))
    for s in steps:
        if s[0] == 'msg':
            _, a, c, tag, t, back = s
            parts = wrap(f'{tag}) {t}', 36)
            y += 24 + 15 * len(parts)
            out.append(text((X[a] + X[c]) / 2, y - 7 - 15 * (len(parts) - 1), parts, 't'))
            dash = ' stroke-dasharray="5 4"' if back else ''
            out.append(f'<line x1="{X[a]:.0f}" y1="{y}" x2="{X[c]:.0f}" y2="{y}" class="l"{dash} marker-end="url(#{ar})"/>')
        else:
            _, a, tag, t = s
            parts = wrap(f'{tag}) {t}', 32); h = 15 * len(parts) + 12
            y += 14
            out.append(f'<rect x="{X[a]-115:.0f}" y="{y}" width="230" height="{h}" rx="4" class="n"/>')
            out.append(text(X[a] - 106, y + 17, parts, 't', 'start'))
            y += h
    H = y + 24
    head = ''.join(f'<line x1="{x:.0f}" y1="{10+hh}" x2="{x:.0f}" y2="{H-8}" class="life"/><rect x="{x-92:.0f}" y="10" width="184" height="{hh}" rx="4" class="b"/>' + text(x, 10 + (hh - 15*len(l))/2 + 12, l, 'h') for x, l in zip(X, heads))
    return f'<div class="fig"><svg viewBox="0 0 {W} {H}" style="max-width:{W}px" role="img" aria-label="{label}"><defs><marker id="{ar}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" class="h"/></marker></defs>{head}{"".join(out)}</svg></div>'

M = lambda a, b, t, back=False: ('msg', a, b, t, back)
N = lambda a, t: ('note', a, t)

CX, MW, SX, SW, W = 230, 380, 500, 300, 820
_n = [0]
def flowchart(items, label):
    """('start'|'step'|'end', text) | ('gate', question, exit_label, exit_text) | ('opt', question, yes_label, action)"""
    _n[0] += 1; m = f'fc{_n[0]}'
    o = []; y = 8
    def text(x, cy, s, cls='t'):
        ls = s.split('\n')
        o.extend(f'<text x="{x}" y="{cy+4-(len(ls)-1)*8+i*16}" text-anchor="middle" class="{cls}">{html.escape(l)}</text>' for i, l in enumerate(ls))
    def arrow(d): o.append(f'<path d="{d}" class="l" fill="none" marker-end="url(#{m})"/>')
    for k, it in enumerate(items):
        kind, s = it[0], it[1]
        h = 16 * len(s.split('\n')) + 22
        if kind in ('gate', 'opt'): h += 12
        if k: arrow(f'M{CX} {y} V{y+26}'); y += 26
        x = CX - MW / 2
        if kind in ('gate', 'opt'):
            o.append(f'<path d="M{x} {y+h/2} L{x+22} {y} H{x+MW-22} L{x+MW} {y+h/2} L{x+MW-22} {y+h} H{x+22} Z" class="tp"/>')
        else:
            o.append(f'<rect x="{x}" y="{y}" width="{MW}" height="{h}" rx="{h/2 if kind in ("start","end") else 4}" class="b"/>')
        text(CX, y + h / 2, s)
        if kind in ('gate', 'opt'):
            lab, act = it[2], it[3]; sh = 16 * len(act.split('\n')) + 18; cy = y + h / 2
            o.append(f'<rect x="{SX}" y="{cy-sh/2}" width="{SW}" height="{sh}" rx="{sh/2 if kind=="gate" else 4}" class="st"/>')
            arrow(f'M{x+MW} {cy} H{SX}'); text((x + MW + SX) / 2, cy - 10, lab, 'bt t'); text(SX + SW / 2, cy, act)
            if kind == 'opt':
                by = max(y + h, cy + sh / 2) + 13
                o.append(f'<path d="M{SX+SW/2} {cy+sh/2} V{by} H{CX+6}" class="dt" fill="none" marker-end="url(#{m})"/>')
                o.append(f'<path d="M{CX} {y+h} V{by}" class="l" fill="none"/>')
                y = by - h
        y += h
    H = y + 8
    defs = f'<defs><marker id="{m}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" markerUnits="userSpaceOnUse" orient="auto"><path d="M0 0L10 5L0 10z" class="h"/></marker></defs>'
    return f'<div class="fig"><svg viewBox="0 0 {W} {H}" style="max-width:{W}px" role="img" aria-label="{label}">{defs}{"".join(o)}</svg></div>'


_G = [0]

def graph(nodes, edges, bands=(), width=1100, height=800, label='overview'):
    """nodes: id -> (x, y, w, h, 'line1\nline2', kind) with kind svc | topic | store.
    edges: (from_id, to_id, [(x, y), ...], kind, tag, (tag_x, tag_y)) with kind http | kafka | data; tag may be None.
    bands: (x, y, w, h, title)."""
    _G[0] += 1; pre = f'g{_G[0]}'; o = []
    for x, y, w, h, t in bands:
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" class="band"/><text x="{x+8}" y="{y+18}" class="t bt">{html.escape(t)}</text>')
    for x, y, w, h, text, k in nodes.values():
        cls = {'svc': 'b', 'topic': 'tp', 'store': 'st'}[k]; rx = h / 2 if k == 'topic' else 4; ls = text.split('\n')
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" class="{cls}"/>')
        o += [f'<text x="{x+w/2}" y="{y+h/2+4-(len(ls)-1)*7.5+i*15}" text-anchor="middle" class="{"h" if k == "svc" else "t"}">{html.escape(l)}</text>' for i, l in enumerate(ls)]
    for _, _, pts, kind, _, _ in edges:
        cls, m = {'http': ('l', 'a'), 'kafka': ('k', 'b'), 'data': ('dt', 'a')}[kind]
        o.append(f'<path d="M{" L".join(f"{x} {y}" for x, y in pts)}" class="{cls}" fill="none" marker-end="url(#{pre}{m})"/>')
    for *_, tag, at in edges:
        if tag:
            x, y = at; o.append(f'<circle cx="{x}" cy="{y}" r="11" class="num"/><text x="{x}" y="{y+4}" text-anchor="middle" class="nt">{tag}</text>')
    defs = '<defs>' + ''.join(f'<marker id="{pre}{i}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" markerUnits="userSpaceOnUse" orient="auto"><path d="M0 0L10 5L0 10z" class="{c}"/></marker>' for i, c in (('a', 'h'), ('b', 'kh'))) + '</defs>'
    return f'<div class="fig"><svg viewBox="0 0 {width} {height}" style="max-width:{width}px" role="img" aria-label="{label}">{defs}{"".join(o)}</svg></div>'

def drawio(nodes, edges, bands=(), name='Overview'):
    """Same data as graph(); returns .drawio XML."""
    NODES, EDGES, BANDS = nodes, edges, bands
    q=lambda s: html.escape(s,quote=True).replace('\n','&#10;')
    c=['<mxCell id="0"/><mxCell id="1" parent="0"/>']
    geo=lambda x,y,w,h: f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/>'
    for i,(x,y,w,h,t) in enumerate(BANDS):
        c.append(f'<mxCell id="band{i}" value="{q(t)}" style="rounded=1;arcSize=4;html=0;fillColor=none;strokeColor=#d9dde3;align=left;verticalAlign=top;spacingLeft=8;fontStyle=1" vertex="1" parent="1">{geo(x,y,w,h)}</mxCell>')
    style={'svc':'rounded=1;arcSize=8;fillColor=#f4f5f7;strokeColor=#d9dde3;fontStyle=1','topic':'rounded=1;arcSize=50;fillColor=#ffffff;strokeColor=#1f6feb;strokeWidth=2','store':'rounded=1;arcSize=8;dashed=1;fillColor=#ffffff;strokeColor=#667085'}
    for k,(x,y,w,h,label,kind) in NODES.items():
        c.append(f'<mxCell id="{k}" value="{q(label)}" style="{style[kind]};html=0;whiteSpace=wrap" vertex="1" parent="1">{geo(x,y,w,h)}</mxCell>')
    line={'http':'strokeColor=#1d2127','kafka':'strokeColor=#1f6feb;strokeWidth=2;dashed=1','data':'strokeColor=#667085;dashed=1;dashPattern=1 4'}
    for i,(a,b,pts,kind,tag,at) in enumerate(EDGES):
        ax,ay,aw,ah=NODES[a][:4]; bx,by,bw,bh=NODES[b][:4]
        (sx,sy),(tx,ty)=pts[0],pts[-1]
        st=f'html=0;endArrow=block;endFill=1;{line[kind]};exitX={(sx-ax)/aw:.3f};exitY={(sy-ay)/ah:.3f};exitDx=0;exitDy=0;entryX={(tx-bx)/bw:.3f};entryY={(ty-by)/bh:.3f};entryDx=0;entryDy=0;fontStyle=1;labelBackgroundColor=#ffffff'
        mid=''.join(f'<mxPoint x="{x}" y="{y}"/>' for x,y in pts[1:-1])
        arr=f'<Array as="points">{mid}</Array>' if mid else ''
        c.append(f'<mxCell id="e{i}" value="{tag or ""}" style="{st}" edge="1" parent="1" source="{a}" target="{b}"><mxGeometry relative="1" as="geometry">{arr}</mxGeometry></mxCell>')
    return f'<mxfile><diagram name="{name}"><mxGraphModel grid="1" gridSize="10" page="0"><root>{"".join(c)}</root></mxGraphModel></diagram></mxfile>'

JS = "<script>(function(){\nvar pages=[].slice.call(document.querySelectorAll('main section')),links=[].slice.call(document.querySelectorAll('nav a'));\ndocument.body.classList.add('paged');\nfunction show(i){pages.forEach(function(p,j){p.hidden=j!==i});links.forEach(function(a,j){a.classList.toggle('on',j===i);if(j===i)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')});window.scrollTo({top:0,behavior:'instant'})}\nlinks.forEach(function(a,i){a.addEventListener('click',function(e){e.preventDefault();show(i)})});\npages.forEach(function(p,i){var bar=document.createElement('div');bar.className='pager';\n[[i-1,'← ','prev'],[i+1,' →','next']].forEach(function(d){var j=d[0];if(j<0||j>=pages.length)return;var b=document.createElement('button');b.type='button';b.className=d[2];var t=links[j].textContent;b.textContent=d[2]==='prev'?d[1]+t:t+d[1];b.onclick=function(){show(j)};bar.appendChild(b)});p.appendChild(bar)});\nshow(0)})();</script>"
css = ''':root{--bg:#fff;--fg:#1d2127;--mute:#667085;--line:#d9dde3;--soft:#f4f5f7;--acc:#1f6feb}
@media (prefers-color-scheme:dark){:root{--bg:#16181d;--fg:#e6e8eb;--mute:#9aa4b2;--line:#353a43;--soft:#20242b;--acc:#6cabff}}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.7 system-ui,"Noto Sans Thai",sans-serif;display:flex}
nav{position:sticky;top:0;height:100vh;overflow:auto;width:240px;flex:none;background:var(--soft);border-right:1px solid var(--line);padding:16px}
nav a{display:block;color:var(--fg);text-decoration:none;padding:4px 0;font-size:14px}nav a:hover{color:var(--acc)}
.part{margin-top:14px;font-weight:700;font-size:13px;color:var(--mute)}
main{flex:1;min-width:0;max-width:1180px;padding:8px 24px 80px}section{border-bottom:1px solid var(--line);padding-bottom:24px}
h1{font-size:23px;margin-top:32px}h2{font-size:18px}h3{font-size:16px}
table{border-collapse:collapse;display:block;overflow-x:auto;margin:12px 0}th,td{border:1px solid var(--line);padding:6px 10px;text-align:left;vertical-align:top}th{background:var(--soft)}
code{background:var(--soft);padding:1px 4px;border-radius:3px;font-size:13px}pre{background:var(--soft);padding:12px;border-radius:6px;overflow-x:auto}pre code{padding:0}
blockquote{border-left:3px solid var(--acc);margin:0;padding:0 12px;color:var(--mute)}
.fig{overflow-x:auto;margin:16px 0}.fig svg{width:100%;min-width:760px;height:auto}main p,main li,main pre{max-width:840px}
svg .t{fill:var(--fg);font-size:12px}svg text.h{fill:var(--fg);font-size:12.5px;font-weight:600}svg path.h{fill:var(--fg)}
svg .l{stroke:var(--fg);stroke-width:1.2}svg .life{stroke:var(--line);stroke-width:1}svg .b{fill:var(--soft);stroke:var(--line)}svg .n{fill:var(--soft);stroke:var(--line)}
svg .k{stroke:var(--acc);stroke-width:2.2;stroke-dasharray:8 4}svg path.kh{fill:var(--acc)}svg .dt{stroke:var(--mute);stroke-width:1.2;stroke-dasharray:2 4}svg .band{fill:none;stroke:var(--line)}svg text.bt{font-weight:700;fill:var(--mute)}svg .tp{fill:var(--bg);stroke:var(--acc);stroke-width:2}svg .st{fill:var(--bg);stroke:var(--mute);stroke-dasharray:4 3}svg .num{fill:var(--fg)}svg text.nt{fill:var(--bg);font-size:11px;font-weight:700}
nav a.on{color:var(--acc);font-weight:700}.pager{display:flex;gap:12px;margin-top:32px}.pager button{font:inherit;font-size:14px;color:var(--fg);background:var(--soft);border:1px solid var(--line);border-radius:6px;padding:8px 14px;cursor:pointer}.pager .next{margin-left:auto}body.paged section{border-bottom:0}@media (max-width:700px){body{display:block}nav{position:static;width:auto;height:auto;border-right:0;border-bottom:1px solid var(--line)}main{padding:8px 16px 60px}}'''

def build(title, nav_items, out, figures=None):
    """nav_items: list of (markdown_path, part_heading_or_None). figures: {'KEY': svg_html}; a line holding only KEY is replaced."""
    nav, body = [], []
    for i, (path, part) in enumerate(nav_items):
        md = pathlib.Path(path).read_text()
        for key, fig in (figures or {}).items():
            md = re.sub(rf'(?m)^{key}$', lambda m: fig, md)
        heading = md.split('\n', 1)[0].lstrip('# ')
        if part: nav.append(f'<div class="part">{html.escape(part)}</div>')
        nav.append(f'<a href="#p{i}">{html.escape(heading)}</a>')
        body.append(f'<section id="p{i}">' + markdown.markdown(md, extensions=['tables', 'fenced_code']) + '</section>')
    page = f'<!DOCTYPE html><html lang="th"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)}</title><style>{css}</style></head><body><nav><strong>{html.escape(title)}</strong>{"".join(nav)}</nav><main>{"".join(body)}</main>' + JS + '</body></html>'
    pathlib.Path(out).write_text(page)
