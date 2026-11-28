"""Inserta datos (Behobia y 10K de Carabanchel) y tipografía en src/template.html -> index.html (un único archivo, sin dependencias)."""
import base64
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
tpl = (ROOT / "src/template.html").read_text(encoding="utf-8")
js = lambda f: (ROOT / "data" / f).read_text(encoding="utf-8").replace("</", "<\\/")
font = lambda f: base64.b64encode((ROOT / "src/fonts" / f).read_bytes()).decode()
out = ROOT / "index.html"
html = (tpl.replace("/*__FONT_LATIN__*/", font("archivo-latin.woff2"))
           .replace("/*__FONT_LATIN_EXT__*/", font("archivo-latin-ext.woff2"))
           .replace("/*__PERFIL__*/[]", (ROOT / "data/perfil.json").read_text().strip())
           .replace("/*__DATA__*/null", js("dashboard.json"))
           .replace("/*__DATA_CARABANCHEL__*/null", js("carabanchel10k.json")))
out.write_text(html, encoding="utf-8")
print(out, out.stat().st_size // 1024, "KB")
