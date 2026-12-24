"""Gera a arte 1080x1350 a partir de um HTML. Uso: python3 render.py entrada.html saida.png
Antes: npm i @fontsource/sora (na pasta modelo) e playwright para Python com chromium."""
import sys, pathlib
from playwright.sync_api import sync_playwright
base = pathlib.Path(__file__).resolve().parent / "node_modules/@fontsource/sora/files"
fontes = "".join("@font-face{font-family:Sora;font-weight:%d;src:url(%s)}" % (w, (base / ("sora-latin-%d-normal.woff2" % w)).as_uri()) for w in (400, 600, 700, 800))
html = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8").replace("/*FONTES*/", fontes)
tmp = pathlib.Path(sys.argv[1]).resolve().with_suffix(".tmp.html"); tmp.write_text(html, encoding="utf-8")
with sync_playwright() as p:
    b = p.chromium.launch(); g = b.new_page(viewport={"width": 1080, "height": 1350})
    g.goto(tmp.as_uri()); g.evaluate("document.fonts.ready")
    r = g.evaluate("[document.fonts.check('700 20px Sora'), document.documentElement.scrollWidth, document.documentElement.scrollHeight]")
    g.screenshot(path=sys.argv[2]); b.close()
tmp.unlink()
print("fonte ok:", r[0], "| tamanho:", r[1], "x", r[2])
if not r[0] or r[1] != 1080 or r[2] != 1350: sys.exit("ERRO: fonte ausente ou conteudo maior que a arte")
