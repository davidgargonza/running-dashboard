"""Clasificación en PDF de atletismomadrid.com -> CSV, uno por carrera del PDF.

Uso: python3 -I scripts/parse_atletismomadrid.py <pdf> <salida.csv> [primera_página]
  python3 -I scripts/parse_atletismomadrid.py data/carabanchel10k_2026.pdf data/carabanchel10k.csv 2
  python3 -I scripts/parse_atletismomadrid.py data/alcorcon_2026.pdf "data/alcorcon{km}k.csv"

Si el PDF trae varias carreras (cada página lleva su distancia, «10 KM», «5 KM»...), la salida debe llevar
{km} y sale un CSV por carrera. Usa pdftotext (poppler-utils) si está instalado; si no, pypdf
(uv run --with pypdf python -I scripts/parse_atletismomadrid.py ...).
"""
import csv, re, shutil, subprocess, sys

ROW = re.compile(r"^\s*(\d+)\s+(\d+)\s+(\d+(?::\d+){1,2})\s+(\d+(?::\d+){1,2})\s+(\d+:\d+)\s+(.+?)\s+((?:19|20)\d\d)\s+(\d+)\s+([A-Z]{2,3})\s+(\d+)(?:\s+(.*?))?\s*$")
HEAD = re.compile(r"^\s*Puesto\s+Dorsal")
KM = re.compile(r"^\s*(\d+(?:[.,]\d+)?)\s*KM\s*$", re.I)
FOOT = re.compile(r"^\s*\d\d/\d\d/\d{4} \d\d:\d\d:\d\d(\s+\d+)?\s*$")

def pages(pdf, first):
    if shutil.which("pdftotext"):
        txt = subprocess.run(["pdftotext", "-f", str(first), "-layout", pdf, "-"], capture_output=True, text=True, check=True).stdout
        return txt.split("\f")
    from pypdf import PdfReader
    return [p.extract_text(extraction_mode="layout") for p in PdfReader(pdf).pages[first - 1:]]

def main(pdf, out, first="1"):
    races, km = {}, None
    for page in pages(pdf, int(first)):
        table = False   # la cabecera de cada página (título, fecha, distancia) va antes de «Puesto Dorsal...»
        for line in page.splitlines():
            if not table:
                m = KM.match(line)
                if m:
                    km = m.group(1).replace(",", ".")
                table = bool(HEAD.match(line))
                continue
            if not line.strip() or FOOT.match(line):
                continue
            rows = races.setdefault(km, [])
            m = ROW.match(line)
            if m:
                pos, dor, tg, tn, rit, nom, ano, ps, cat, pc, eq = m.groups()
                ap, _, nb = nom.partition(",")
                rows.append(dict(pos=pos, dorsal=dor, tiempo=tg, neto=tn, ritmo=rit, nombre=nb.strip(), apellidos=ap.strip(),
                                 ano=ano, pos_sexo=ps, cat=cat, pos_cat=pc, equipo=(eq or "").strip()))
            elif rows and line.startswith(" " * 80):   # el nombre del equipo sigue en la línea siguiente
                rows[-1]["equipo"] = (rows[-1]["equipo"] + " " + line.strip()).strip()
            elif rows and line.startswith(" " * 30):   # y a veces el nombre de pila
                rows[-1]["nombre"] = (rows[-1]["nombre"] + " " + line.strip()).strip()
            else:
                sys.exit(f"Línea no reconocida: {line!r}")
    if len(races) > 1 and "{km}" not in out:
        sys.exit(f"El PDF trae {len(races)} carreras ({', '.join(f'{k} km' for k in races)}): pon {{km}} en la salida")
    for km, rows in races.items():
        assert [int(r["pos"]) for r in rows] == list(range(1, len(rows) + 1)), f"faltan puestos en {km} km"
        path = out.replace("{km}", km)
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader(); w.writerows(rows)
        print(path, len(rows), "corredores")

main(*sys.argv[1:4])
