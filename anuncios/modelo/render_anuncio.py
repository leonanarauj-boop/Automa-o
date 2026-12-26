"""Gera anúncios. Uso: python3 render_anuncio.py ideia.html pasta_saida
Lê fontes e logo de ../../modelo (instale as fontes como diz modelo/render.py).
Cria feed.png (1080x1350) e story.png (1080x1920) do mesmo HTML; o <body> recebe a classe feed ou story.
No story, confere se textos, logo e botão ficam fora de 270 px (topo), 672 px (base) e 65 px (lados)."""
import sys, pathlib
from playwright.sync_api import sync_playwright
aqui = pathlib.Path(__file__).resolve().parent; mod = aqui.parents[1] / "modelo"
F = {"Plus Jakarta Sans": ("plus-jakarta-sans", (500, 600, 700, 800)), "Inter": ("inter", (400, 500, 600, 700, 800, 900)), "Caveat": ("caveat", (600, 700))}
css = ""
for nome, (p, pesos) in F.items():
    for w in pesos:
        f = mod / "node_modules/@fontsource" / p / "files" / ("%s-latin-%d-normal.woff2" % (p, w))
        if f.exists(): css += "@font-face{font-family:'%s';font-weight:%d;src:url(%s)}" % (nome, w, f.as_uri())
if not css: sys.exit("ERRO: instale as fontes com npm em modelo/")
base = (aqui / "base.css").read_text(encoding="utf-8")
src = pathlib.Path(sys.argv[1]); out = pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
CHECA = """(st) => { const L=st?65:40, T=st?270:40, B=st?1248:1310, r=[]; const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);
 const test=(b,n)=>{ if(b.width && (b.left<L-1||b.right>1080-L+1||b.top<T-1||b.bottom>B+1)) r.push(n+' '+[b.left,b.top,b.right,b.bottom].map(Math.round)) };
 let n; while(n=w.nextNode()){ if(!n.textContent.trim()||n.parentElement.closest('style')) continue; const g=document.createRange(); g.selectNodeContents(n); let e=n.parentElement; while(getComputedStyle(e).display==='inline') e=e.parentElement; const c=e.getBoundingClientRect(); for(const q of g.getClientRects()) test({width:q.width,left:q.left,right:q.right,top:Math.max(q.top,c.top),bottom:Math.min(q.bottom,c.bottom)},n.textContent.trim()) }
 document.querySelectorAll('img,.btn').forEach(e=>test(e.getBoundingClientRect(),e.className||'img'));
 if(![...document.images].every(i=>i.naturalWidth>0)) r.push('imagem ausente'); return r }"""
erro = 0
with sync_playwright() as p:
    b = p.chromium.launch()
    for nome, h in (("feed", 1350), ("story", 1920)):
        html = src.read_text(encoding="utf-8").replace("/*BASE*/", css + base).replace('src="logo.png"', 'src="%s"' % (mod / "logo.png").as_uri()).replace("<body", '<body class="%s"' % nome, 1)
        tmp = src.resolve().with_suffix("." + nome + ".tmp.html"); tmp.write_text(html, encoding="utf-8")
        g = b.new_page(viewport={"width": 1080, "height": h}); g.goto(tmp.as_uri()); g.evaluate("document.fonts.ready")
        r = g.evaluate(CHECA, nome == "story"); g.screenshot(path=str(out / (nome + ".png"))); tmp.unlink()
        print(out.name, nome, r or "ok"); erro |= bool(r)
    b.close()
sys.exit(1 if erro else 0)
