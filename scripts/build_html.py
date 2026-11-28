"""Genera la web en site/: una página por carrera de data/carreras.json, cada una un único archivo
autocontenido (sus datos y la tipografía incrustados, sin dependencias).

  site/index.html               primera carrera de la lista (path "")
  site/<path>/index.html        el resto
  site/<path>/og.png            miniatura para compartir (scripts/build_og.py + scripts/screenshot_og.js)

La rama gh-pages es una copia de site/.
"""
import base64, html, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / "data/carreras.json").read_text(encoding="utf-8"))
tpl = (ROOT / "src/template.html").read_text(encoding="utf-8")
font = lambda f: base64.b64encode((ROOT / "src/fonts" / f).read_bytes()).decode()
js = lambda v: json.dumps(v, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
esc = lambda v: html.escape(v, quote=True)
tpl = tpl.replace("/*__FONT_LATIN__*/", font("archivo-latin.woff2")).replace("/*__FONT_LATIN_EXT__*/", font("archivo-latin-ext.woff2"))
paths = {c["id"]: c["path"] for c in CFG["carreras"]}
# lo que el código de la página usa de cada carrera
JS_KEYS = ("id", "path", "from", "to", "origin", "slug", "story", "storyHead", "src", "note", "altos")

for c in CFG["carreras"]:
    up = "../" * c["path"].count("/")   # de la página de esta carrera a la raíz
    nav = "".join(f'<a href="{up + o["path"] or "./"}"{" aria-current=\"page\"" if o is c else ""}>{esc(o["boton"])}</a>' for o in CFG["carreras"])
    url = CFG["base"] + c["path"]
    fill = {"TITULO": c["titulo"], "OG_URL": url, "OG_TITLE": c["og_title"], "OG_DESCRIPTION": c["og_description"],
            "OG_IMAGE": url + "og.png", "OG_ALT": c["og_alt"], "DESCRIPTION": c["description"],
            "H1": c["h1"], "SUB": c["sub"], "INTRO": c["intro"], "BUSCAR": c["buscar"]}
    page = tpl
    for k, v in fill.items():
        page = page.replace(f"%%{k}%%", esc(v))
    page = (page.replace("%%NAV%%", nav)
                .replace("%%PIE%%", "\n".join(f"    <p>{p}</p>" for p in c["pie"]))
                .replace("/*__PERFIL__*/[]", (ROOT / "data" / c["perfil"]).read_text().strip() if c.get("perfil") else "[]")
                .replace("/*__DATA__*/null", (ROOT / "data" / c["datos"]).read_text(encoding="utf-8").replace("</", "<\\/"))
                .replace("/*__RACE__*/null", js({k: c[k] for k in JS_KEYS if k in c}))
                .replace('/*__BASE__*/""', js(CFG["base"]))
                .replace("/*__PATHS__*/{}", js(paths)))
    assert "%%" not in page.split("<script>")[0] and "/*__" not in page, c["id"]
    out = ROOT / "site" / c["path"] / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")
    print(out.relative_to(ROOT), out.stat().st_size // 1024, "KB")
