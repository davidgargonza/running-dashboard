# Running dashboard · resultados de carreras, corredor a corredor

**Ver el dashboard:** https://davidgargonza.github.io/running-dashboard/

Busca por nombre o dorsal y compara hasta 6 corredores: dónde iba cada uno en cada momento de la carrera (tiempo neto), tiempos de paso, puestos y su lugar entre todos los que llegaron. Un selector arriba cambia de carrera; cada carrera tiene su propia página y su propia miniatura para compartir.

| Carrera | Página | Datos |
|---|---|---|
| Behobia – San Sebastián (8/11/2026) | `/` (y `/#d=25,1` con dorsales) | clasificación oficial de clasificacion.behobia-sansebastian.com, aún provisional |
| 10K de Carabanchel «Del Alto al Bajo» (28/11/2026) | `/carabanchel/` | PDF de la clasificación oficial de atletismomadrid.com (copia en `data/carabanchel10k_2026.pdf`) |
| San Silvestre de Alcorcón, 10 km (12/12/2026) | `/alcorcon-10k/` | PDF de la clasificación oficial de atletismomadrid.com, con las dos carreras (copia en `data/alcorcon_2026.pdf`) |
| San Silvestre de Alcorcón, 5 km (12/12/2026) | `/alcorcon-5k/` | el mismo PDF |

Los enlaces antiguos del tipo `/#c=carabanchel&d=…` llevan a la página de su carrera con los mismos dorsales.

**Carreras con PDF de atletismomadrid.com (Carabanchel, Alcorcón).** Su clasificación no tiene pasos intermedios ni cajones, así que se ocultan las cuestas, los puestos por tramo, la segunda mitad, el ritmo por tramo y los retirados; en la carretera cada uno avanza a su ritmo medio. La tabla añade el tiempo y el puesto oficiales (de pistola), el club y el año de nacimiento, y el buscador también encuentra por club. Como los cajones no constan, se agrupa a cada uno por lo que tardó en cruzar la alfombra tras el pistoletazo, en tramos de 20 s: la sección «Entre los que salieron a la vez» compara esos tramos, y el selector «quienes salieron a la vez» cuenta puestos, medianas y percentiles solo dentro del tramo de cada uno.

## Cómo está hecho

- `data/carreras.json`: la lista de carreras, con la dirección base de la web y, para cada una, su ruta, su archivo de datos y sus textos (título, miniatura, pie…). La primera va en la raíz.
- `src/template.html`: la plantilla común. `scripts/build_html.py` genera `site/<ruta>/index.html` por carrera, un único archivo autocontenido con sus datos y la tipografía incrustados.
- Los datos de cada carrera van en el formato columnar de `data/dashboard.json`. Lo que no tenga una carrera (pasos intermedios, cajones, perfil) se deja vacío y la página oculta lo que depende de ello.
- La rama `gh-pages` es una copia de `site/`.

## Regenerar

```bash
# Behobia
python3 -I scripts/scrape_oficial.py 2026 <total> data/oficial.csv            # clasificación oficial
python3 -I scripts/scrape_oficial.py 2026 <total_mujeres> data/oficial_mujeres.csv 2
python3 -I scripts/merge_oficial.py      # añade la hora de salida del directo (data/directo.csv)
python3 -I scripts/build_data.py         # data/dashboard.json
# PDF de atletismomadrid.com -> CSV (pdftotext si está; si no, pypdf: uv run --no-project --with pypdf python -I ...)
python3 -I scripts/parse_atletismomadrid.py data/carabanchel10k_2026.pdf data/carabanchel10k.csv 2   # la pág. 1 son los premios
python3 -I scripts/parse_atletismomadrid.py data/alcorcon_2026.pdf "data/alcorcon{km}k.csv"         # un CSV por carrera del PDF
# CSV -> JSON: <csv> <json> <id> <nombre> <fecha> <km>
python3 -I scripts/build_atletismomadrid.py data/carabanchel10k.csv data/carabanchel10k.json carabanchel "10K de Carabanchel 2026" 2026-11-28 10
python3 -I scripts/build_atletismomadrid.py data/alcorcon10k.csv data/alcorcon10k.json alcorcon-10k "San Silvestre de Alcorcón 2026 · 10 km" 2026-12-12 10
python3 -I scripts/build_atletismomadrid.py data/alcorcon5k.csv data/alcorcon5k.json alcorcon-5k "San Silvestre de Alcorcón 2026 · 5 km" 2026-12-12 5
# web y miniaturas
python3 -I scripts/build_html.py         # site/
python3 -I scripts/build_og.py && node scripts/screenshot_og.js   # site/<ruta>/og.png
```

Los totales de la Behobia son los que muestra oficial.php en «Número total de resultados». Después, copia el contenido de `site/` a la rama `gh-pages`.

Para añadir una carrera: deja sus datos en `data/` con el mismo formato, añade su entrada a `data/carreras.json` y regenera. Si la clasificación es un PDF de atletismomadrid.com, los dos scripts de arriba la dejan en ese formato; una categoría que aún no conozcan se añade a `CAT` en `build_atletismomadrid.py`. Su miniatura será la genérica (la distribución por tramo de salida si los hay; si no, cuántos llegaron en cada minuto).

Tipografía: Archivo (SIL Open Font License), incrustada en el HTML desde `src/fonts/`.

`data/perfil.json`: altitud de la Behobia cada 100 m, digitalizada del perfil del dossier técnico oficial 2026 (pág. 11). Desnivel positivo resultante: 193 m (oficial: 192 m).
