"""ICE Lab procedure template: JSON spec -> printable Arabic A4 HTML/PDF.
Usage: python3 build_procedure.py spec.json out.pdf   (needs Playwright + Chromium for PDF)
Spec format: see gt100.json. Block kinds: note, warn, info, ok, checklist, steps, table, bullets, legend, chart, h3, records.
"""
import json, sys, html, subprocess, os, base64, io
IMAGES={}; BASE='.'
E = lambda s: html.escape(str(s))
def md(s):  # **bold** and `code` only
    import re
    s = E(s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    s = re.sub(r'`(.+?)`', r'<code>\1</code>', s)
    return s
CSS = """
*{box-sizing:border-box}html,body{width:100%;overflow:hidden}body{font-family:'DejaVu Sans',Tahoma,sans-serif;direction:rtl;color:#1d2430;font-size:10.5pt;line-height:1.75;margin:0}
h1{font-size:19pt;color:#0f2a4a;margin:0 0 2mm;line-height:1.4}
.sub{color:#5b6678;font-size:9.5pt;margin-bottom:4mm}
.box{border:1px solid #c9d3e3;border-radius:7px;padding:3mm 4mm;margin:3mm 0;break-inside:avoid}
.note{background:#eef3fb;border-color:#b8c7e2}.warn{background:#fff4e5;border-color:#f3b562}.warn b.t{color:#b35c00}
.info{background:#f1eefb;border-color:#b9aee6}.info b.t{color:#5b3fb0}.ok{background:#eaf6ee;border-color:#9fd3b0}
.err{background:#fdecec;border-color:#f0a8a8}.err b.t{color:#b42318}
h2{background:#0f2a4a;color:#fff;font-size:13pt;padding:2.2mm 4mm;border-radius:6px;margin:6mm 0 3mm;break-after:avoid}
h3{color:#0f2a4a;font-size:11pt;margin:4mm 0 2mm;break-after:avoid}
.hint{color:#5b6678;font-size:9pt}.hl{background:#f5b301;color:#1d1400;padding:0 4px;border-radius:3px;font-weight:bold}
table{width:100%;border-collapse:collapse;margin:2mm 0;font-size:9.5pt;break-inside:avoid}
th{background:#e3e9f3;color:#0f2a4a;padding:1.6mm 2mm;border:1px solid #c9d3e3}td{padding:1.6mm 2mm;border:1px solid #d6dce7;text-align:center}
td.l{text-align:right}
ul{margin:0;padding-right:5mm}.chk{list-style:none;padding:0}.chk li:before{content:'☐ ';font-size:11pt}
.step{display:flex;align-items:center;gap:4mm;border:1px solid #d6dce7;background:#f7f9fc;border-radius:7px;padding:2.5mm 3mm;margin:2mm 0;break-inside:avoid}
.num{flex:0 0 9mm;height:9mm;border-radius:50%;background:#0f2a4a;color:#fff;display:flex;align-items:center;justify-content:center;font-weight:bold}
.txt{flex:1}.txt b{color:#0f2a4a}.txt .s{color:#5b6678;font-size:9.5pt}
.dev{flex:0 0 52mm;background:#22262e;border-radius:6px;padding:2mm;direction:ltr}
.scr{background:#0b0d12;border-radius:4px;padding:1mm 2.5mm;text-align:right;font-family:'DejaVu Sans Mono',monospace}
.scr .a{color:#ff4b3a;font-size:13pt;font-weight:bold;line-height:1.3}.scr .b{color:#38d27a;font-size:10.5pt;font-weight:bold;line-height:1.3}
.keys{display:flex;flex-wrap:wrap;gap:1mm;margin-top:1.5mm;justify-content:center}
.k{font-size:6.6pt;background:#444b57;color:#cfd5df;border-radius:3px;padding:.4mm 1.2mm;font-family:'DejaVu Sans',sans-serif;line-height:1.5}
.k.on{background:#f5b301;color:#1d1400;font-weight:bold}
.legend{display:grid;grid-template-columns:1fr 1fr 1fr;gap:2mm}.legend .box{margin:0;display:flex;gap:2mm;align-items:center}
.legend .k{font-size:8.5pt;padding:1mm 2mm;white-space:nowrap}
.chart{margin:3mm 0}.foot{position:fixed;bottom:-10mm;left:0;right:0;text-align:center;color:#8a94a6;font-size:8pt}
.shot{flex:0 0 74mm;background:#fff;border:1px solid #d6dce7;border-radius:6px;padding:1mm;display:flex;align-items:center;justify-content:center}.shot img{max-width:100%;max-height:44mm}.fig{text-align:center}.fig img{max-width:100%;max-height:120mm}
code{font-family:'DejaVu Sans Mono',monospace;background:#eef1f6;padding:0 3px;border-radius:3px;direction:ltr;unicode-bidi:embed}
.line{display:inline-block;width:28mm;border-bottom:1px solid #555}
"""
def pic(spec, cls='pic'):
    """spec = {"src": name, "hl": [[x,y,r],...]} with x,y,r in the manual page coordinates of that image (110 dpi)."""
    from PIL import Image, ImageDraw
    im_def = IMAGES[spec['src']]; k = im_def.get('scale', 3); ox, oy = im_def.get('origin', [0, 0])
    im = Image.open(os.path.join(BASE, im_def['file'])).convert('RGB'); dr = ImageDraw.Draw(im)
    for x, y, r in spec.get('hl', []):
        cx, cy, R = (x-ox)*k, (y-oy)*k, max(r*k, 40)
        for w in range(int(R*0.09)+6):
            dr.ellipse([cx-R-w, cy-R-w, cx+R+w, cy+R+w], outline=(255, 90, 31))
    if spec.get('crop'):  # optional crop box in page coords
        x0, y0, x1, y1 = spec['crop']; im = im.crop(((x0-ox)*k, (y0-oy)*k, (x1-ox)*k, (y1-oy)*k))
    im.thumbnail((1400, 1400)); b = io.BytesIO(); im.save(b, 'JPEG', quality=82)
    return f'<img class="{cls}" src="data:image/jpeg;base64,{base64.b64encode(b.getvalue()).decode()}">'
def dev(d, keys):
    if not d and not keys: return ''
    s = '<div class="dev">'
    if d: s += f'<div class="scr"><div class="a">{E(d.get("top",""))}</div><div class="b">{E(d.get("bot",""))}</div></div>'
    if keys: s += '<div class="keys">' + ''.join(f'<span class="k{" on" if k in d.get("hl",[]) else ""}">{E(k)}</span>' for k in keys) + '</div>'
    return s + '</div>'
def chart(c):
    W,H,L,B,T=640,190,40,30,15
    xs=[p[0] for p in c['points']]; ys=[p[1] for p in c['points']]
    mx=max(xs) or 1; my=c.get('ymax',max(ys) or 1)
    X=lambda x:L+(W-L-10)*x/mx; Y=lambda y:H-B-(H-B-T)*y/my
    pts=' '.join(f'{X(x):.1f},{Y(y):.1f}' for x,y in c['points'])
    s=f'<svg class="chart" viewBox="0 0 {W} {H}" width="100%"><line x1="{L}" y1="{H-B}" x2="{W-5}" y2="{H-B}" stroke="#999"/><line x1="{L}" y1="{T}" x2="{L}" y2="{H-B}" stroke="#999"/>'
    s+=f'<polyline points="{pts}" fill="none" stroke="#d9480f" stroke-width="3" stroke-linejoin="round"/>'
    for x,y,t in c.get('labels',[]): s+=f'<text x="{X(x):.0f}" y="{Y(y)-7:.0f}" font-size="11" text-anchor="middle" fill="#333" direction="ltr">{E(t)}</text>'
    for x,t in c.get('xlabels',[]): s+=f'<text x="{X(x):.0f}" y="{H-10}" font-size="10" text-anchor="middle" fill="#d9480f" direction="ltr">{E(t)}</text>'
    s+=f'<text x="{L+6}" y="{T+4}" font-size="10" text-anchor="start" fill="#555" direction="ltr">{E(c.get("ylabel",""))}</text>'
    s+=f'<text x="{(W+L)/2}" y="{H/2}" font-size="10" text-anchor="middle" fill="#aaa" direction="ltr">(time axis not to scale)</text></svg>'
    return s
def block(b):
    k=b['kind']
    if k in ('note','warn','info','ok','err'):
        t=f'<b class="t">{md(b["title"])}</b> ' if b.get('title') else ''
        body=md(b.get('text','')) + (('<ul>'+''.join(f'<li>{md(x)}</li>' for x in b['items'])+'</ul>') if b.get('items') else '')
        return f'<div class="box {k}">{t}{body}</div>'
    if k=='h3': return f'<h3>{md(b["text"])}</h3>'
    if k=='hint': return f'<p class="hint">{md(b["text"])}</p>'
    if k=='checklist': return '<div class="box"><ul class="chk">'+''.join(f'<li>{md(x)}</li>' for x in b['items'])+'</ul></div>'
    if k=='bullets': return '<ul>'+''.join(f'<li>{md(x)}</li>' for x in b['items'])+'</ul>'
    if k=='table':
        h='<tr>'+''.join(f'<th>{md(x)}</th>' for x in b['head'])+'</tr>'
        r=''.join('<tr>'+''.join(f'<td class="{"l" if i==len(row)-1 and b.get("lastleft") else ""}">{md(c)}</td>' for i,c in enumerate(row))+'</tr>' for row in b['rows'])
        cap=f'<p class="hint">{md(b["caption"])}</p>' if b.get('caption') else ''
        return f'<table>{h}{r}</table>{cap}'
    if k=='records':
        rows=''.join(f'<tr><td>{md(e)}</td><td>{md(w)}</td><td><span class="line"></span></td></tr>' for e,w in b['rows'])
        return f'<p><b>{md(b.get("title","اكتب المواعيد هنا:"))}</b></p><table><tr><th>الحدث</th><th>المتوقع</th><th>الساعة / القراءة</th></tr>{rows}</table>'
    if k=='legend':
        return '<div class="legend">'+''.join(f'<div class="box"><span class="k on">{E(key)}</span><div><b>{md(t)}</b><div class="hint">{md(d)}</div></div></div>' for key,t,d in b['items'])+'</div>'+(f'<p class="hint">{md(b["foot"])}</p>' if b.get('foot') else '')
    if k=='chart': return chart(b)
    if k=='image': return f'<div class="box fig">{pic(b)}'+(f'<p class="hint">{md(b["caption"])}</p>' if b.get('caption') else '')+'</div>'
    if k=='steps':
        out=''
        for s in b['steps']:
            vis=('<div class="shot">'+pic(s["img"])+'</div>') if s.get("img") else dev(s.get("d",{}), b.get("keys") if s.get("d") else None)
            out+=f'<div class="step"><div class="num">{s["n"]}</div><div class="txt"><b>{md(s["t"])}</b>'+(f'<div class="s">{md(s["s"])}</div>' if s.get('s') else '')+'</div>'+vis+'</div>'
        return out
    raise ValueError(k)
def build(spec):
    h=f'<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><title>{E(spec["title"])}</title><style>{CSS}</style></head><body>'
    h+=f'<h1>{md(spec["title"])}</h1><div class="sub">{md(spec.get("subtitle",""))}</div>'
    for b in spec.get('intro',[]): h+=block(b)
    for sec in spec['sections']:
        h+=f'<h2>{md(sec["title"])}</h2>'+''.join(block(b) for b in sec['blocks'])
    return h+'</body></html>'
if __name__=='__main__':
    spec=json.load(open(sys.argv[1])); out=sys.argv[2]
    IMAGES.update(spec.get('images',{})); BASE=os.path.dirname(os.path.abspath(sys.argv[1])); htmlp=out.rsplit('.',1)[0]+'.html'
    open(htmlp,'w').write(build(spec))
    if out.endswith('.pdf'):
        js=f"""const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://{os.path.abspath(htmlp)}');await p.pdf({{path:{json.dumps(os.path.abspath(out))},format:'A4',printBackground:true,displayHeaderFooter:true,headerTemplate:'<span></span>',footerTemplate:'<div style="font-size:8px;width:100%;text-align:center;color:#8a94a6"><span class=pageNumber></span> / <span class=totalPages></span></div>',margin:{{top:'14mm',bottom:'16mm',left:'12mm',right:'12mm'}}}});await b.close();}})();"""
        subprocess.run(['node','-e',js],check=True)
    print('ok',out)
