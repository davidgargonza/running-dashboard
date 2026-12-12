"""CSV de scripts/parse_atletismomadrid.py -> JSON en el mismo formato columnar que data/dashboard.json.

Uso: python3 -I scripts/build_atletismomadrid.py <csv> <json> <id> <nombre> <fecha> <km>
  python3 -I scripts/build_atletismomadrid.py data/carabanchel10k.csv data/carabanchel10k.json carabanchel "10K de Carabanchel 2026" 2026-11-28 10

Sin pasos intermedios: t5/t10/t15 van a 0. Los cajones de la salida no constan en estas clasificaciones, así que
se agrupa a los corredores por lo que tardaron en cruzar la alfombra tras el pistoletazo, en tramos de 20 s
(grupo 1: de 0 a 19 s, grupo 2: de 20 a 39 s...). Ese grupo va en «cj», donde la Behobia lleva el cajón.
En el campo de procedencia (towns) va el club, que es lo que trae la clasificación.
"""
import csv, json, sys

GRUPO = 20   # segundos de cada tramo de salida
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CAT = {"SM": "SENIOR MASCULINO", "SF": "SENIOR FEMENINO", "MMA": "MÁSTER MASCULINO A", "MFA": "MÁSTER FEMENINO A",
       "MMB": "MÁSTER MASCULINO B", "MFB": "MÁSTER FEMENINO B", "MMC": "MÁSTER MASCULINO C", "MFC": "MÁSTER FEMENINO C",
       "VMA": "VETERANO MASCULINO A", "VFA": "VETERANO FEMENINO A", "VMB": "VETERANO MASCULINO B", "VFB": "VETERANO FEMENINO B",
       "ABM": "ABSOLUTO MASCULINO", "ABF": "ABSOLUTO FEMENINO"}

def sec(t):
    p = [int(x) for x in t.split(":")]
    return p[0] * 3600 + p[1] * 60 + p[2] if len(p) == 3 else p[0] * 60 + p[1]

def main(src, dst, rid, nombre, fecha, km):
    rows = list(csv.DictReader(open(ROOT / src, encoding="utf-8")))
    gcats = sorted(set(CAT[r["cat"]] for r in rows), key=lambda c: list(CAT.values()).index(c))
    clubs = []
    cols = {k: [] for k in ["d", "n", "s", "c", "g", "o", "p", "a", "t", "t5", "t10", "t15", "st", "pos", "ab", "cj", "tg", "y", "pc"]}
    for r in rows:
        club = r["equipo"].strip() or "INDEPENDIENTE"
        if club not in clubs:
            clubs.append(club)
        tg, tn = sec(r["tiempo"]), sec(r["neto"])
        cols["d"].append(int(r["dorsal"]))
        cols["n"].append(f'{r["nombre"]} {r["apellidos"]}'.strip())
        cols["s"].append(1 if "F" in r["cat"][1:] else 0)   # SF, MFA, VFA, ABF
        cols["g"].append(gcats.index(CAT[r["cat"]]))
        cols["c"].append(cols["g"][-1])
        cols["o"].append(clubs.index(club))
        cols["p"].append(0); cols["a"].append(0)
        cols["t"].append(tn)
        for k in ("t5", "t10", "t15", "ab"):
            cols[k].append(0)
        cols["st"].append(tg - tn)            # segundos que tardó en cruzar la salida tras el pistoletazo
        cols["cj"].append((tg - tn) // GRUPO + 1)
        cols["tg"].append(tg)                 # tiempo oficial (de pistola)
        cols["pos"].append(int(r["pos"]))     # puesto oficial, por tiempo de pistola
        cols["pc"].append(int(r["pos_cat"]))  # puesto oficial en su categoría
        cols["y"].append(int(r["ano"]))       # año de nacimiento
    top = max(cols["st"])
    grupos = [{"desde": g * GRUPO, "hasta": min(g * GRUPO + GRUPO - 1, top)} for g in range(top // GRUPO + 1)]
    out = {"cajones": grupos, "meta": {"carrera": rid, "nombre": nombre, "fecha": fecha,
                                   "distancia_km": int(km), "pasos": False, "grupo_s": GRUPO,
                                   "fuente": "atletismomadrid.com (clasificación oficial)"},
           "cats": gcats, "gcats": gcats, "towns": clubs, "provs": [""], "ccaas": [""], "cols": cols}
    (ROOT / dst).write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(dst, len(rows), "corredores,", sum(cols["s"]), "mujeres,", len(clubs), "clubes,", len(grupos), "grupos de salida de", GRUPO, "s:",
          [sum(1 for c in cols["cj"] if c == g + 1) for g in range(len(grupos))], "último en cruzar la salida:", top, "s")

main(*sys.argv[1:7])
