"""Clasificación del 10K de Carabanchel (PDF de atletismomadrid.com) -> data/carabanchel10k.csv

Uso: python3 -I scripts/parse_carabanchel.py data/carabanchel10k_2026.pdf data/carabanchel10k.csv
Necesita pdftotext (poppler-utils). La primera página son los premios; la clasificación general empieza en la 2.
"""
import csv, re, subprocess, sys

ROW = re.compile(r"^\s*(\d+)\s+(\d+)\s+(\d+(?::\d+){1,2})\s+(\d+(?::\d+){1,2})\s+(\d+:\d+)\s+(.+?)\s+((?:19|20)\d\d)\s+(\d+)\s+([A-Z]{2,3})\s+(\d+)(?:\s+(.*?))?\s*$")
SKIP = re.compile(r'^\s*(10 Km de Carabanchel|Madrid - |10 KM\s*$|Puesto\s+Dorsal|\d\d/\d\d/\d{4} \d\d:\d\d:\d\d)')

def main(pdf, out):
    txt = subprocess.run(["pdftotext", "-f", "2", "-layout", pdf, "-"], capture_output=True, text=True, check=True).stdout
    rows = []
    for line in txt.splitlines():
        if not line.strip() or SKIP.match(line):
            continue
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
    assert [int(r["pos"]) for r in rows] == list(range(1, len(rows) + 1)), "faltan puestos"
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    print(out, len(rows), "corredores")

main(*sys.argv[1:3])
