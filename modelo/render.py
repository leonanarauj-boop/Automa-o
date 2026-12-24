"""Gera slides 1080x1350. Uso: python3 render.py entrada.html saida.png
Antes, nesta pasta: npm i @fontsource/plus-jakarta-sans @fontsource/inter @fontsource/caveat @fontsource/sora
O HTML pode usar src="logo.png"."""
import sys, pathlib
from playwright.sync_api import sync_playwright
aqui = pathlib.Path(__file__).resolve().parent
F = {"Plus Jakarta Sans": ("plus-jakarta-sans", (500, 600, 700, 800)), "Inter": ("inter", (400, 500, 600, 700, 800, 900)), "Caveat": ("caveat", (600, 700)), "Sora": ("sora", (400, 600, 700, 800))}
css = ""
for nome, (p, pesos) in F.items():
    for w in pesos:
        for sub, faixa in (("latin-ext", "U+0100-02FF,U+1E00-1EFF,U+20A0-20AB"), ("latin", "U+0000-00FF,U+0131,U+0152-0153,U+02BB-02DC,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212")):
            f = aqui / "node_modules/@fontsource" / p / "files" / ("%s-%s-%d-normal.woff2" % (p, sub, w))
            if f.exists(): css += "@font-face{font-family:'%s';font-weight:%d;src:url(%s);unicode-range:%s}" % (nome, w, f.as_uri(), faixa)
if not css: sys.exit("ERRO: instale as fontes com npm")
html = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8").replace("/*FONTES*/", css).replace('src="logo.png"', 'src="%s"' % (aqui / "logo.png").as_uri())
tmp = pathlib.Path(sys.argv[1]).resolve().with_suffix(".tmp.html"); tmp.write_text(html, encoding="utf-8")
with sync_playwright() as p:
    b = p.chromium.launch(); g = b.new_page(viewport={"width": 1080, "height": 1350})
    g.goto(tmp.as_uri()); g.evaluate("document.fonts.ready")
    r = g.evaluate("""() => { const d = document.body.firstElementChild; const c = document.documentElement;
      return [c.scrollWidth, c.scrollHeight, d.scrollHeight, [...document.images].every(i => i.naturalWidth > 0)] }""")
    g.screenshot(path=sys.argv[2]); b.close()
tmp.unlink()
print(sys.argv[2], r)
if r[0] != 1080 or r[1] != 1350 or r[2] > 1350 or not r[3]: sys.exit("ERRO: conteudo maior que o slide ou imagem ausente")
