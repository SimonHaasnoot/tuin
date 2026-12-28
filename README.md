# Tuin in 3D

Interactieve 3D-weergave van onze tuin, met elke ontwerpversie naast elkaar.
Rondkijken, op ooghoogte door de tuin lopen en wisselen tussen dag en avond.

## Online zetten
Settings → Pages → *Deploy from a branch* → `main` / `(root)` → Save.

## Lokaal bekijken
`python3 -m http.server` in deze map en dan http://localhost:8000 openen.

## Versie toevoegen
1. Exporteer het Blender-bestand: `python web_export.py tuin.blend v3.glb v3.json`
   (Blender rekent dan ook het hemellicht en de lampen uit; met `SPP=64` duurt dat enkele minuten.)
2. Comprimeer: `npx @gltf-transform/cli meshopt v3.glb assets/modellen/v3.glb --level high`
3. Zet `v3.json` ook in `assets/modellen/` en voeg de versie toe aan `versies.json`.

## Mappen
- `assets/modellen`: per versie het model en de loopkaart, lampen en standpunten
- `assets/beelden`: renders uit Blender
- `blender`: scripts waarmee de modellen zijn gebouwd (Python met `bpy`). De `.blend`-bestanden zijn te groot voor deze repo. Paden in de `web_*`-scripts staan nog op de werkmap waarin ze gemaakt zijn.

Texturen en lucht: [Poly Haven](https://polyhaven.com) (CC0) en eigen werk. 3D in de browser: [three.js](https://threejs.org) (MIT).
