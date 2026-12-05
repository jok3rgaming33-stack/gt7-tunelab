# GT7 TuneLab

Outil pour **automatiser les réglages Gran Turismo 7** : voiture + circuit + rang collectionneur + règlement → liste d’achats (atelier + GT Auto) et feuille de setup.

**Démo :** [https://gt7-tunelab.vercel.app](https://gt7-tunelab.vercel.app)

Ce n’est pas un dump officiel Polyphony. Les PP exacts, la dispo pièce par pièce et les swaps post-v1.61 peuvent différer en jeu. L’outil te donne un **plan d’attaque** à vérifier dans l’atelier.

## Lancer en local

Double-clic sur `lancer.bat`  
ou :

```bat
python -m pip install -r requirements.txt
python app.py
```

Puis ouvre [http://127.0.0.1:8765](http://127.0.0.1:8765)

## Déploiement Vercel

Flask est détecté automatiquement (`app.py` + `requirements.txt`). Les CSS/JS passent par `public/static` (CDN Vercel). Un push sur `main` redéploie la prod.

```bat
npx vercel --prod
```

## Workflow

1. Cherche une **voiture** (marque, nom, Gr.3…).
2. Cherche un **circuit**.
3. Règle ton **rang collectionneur** (débloque Sports → Extreme).
4. Ajoute le règlement si besoin :
   - pneus imposés (CH → RS, Dirt, pluie…)
   - limite PP
   - catégories (Road, Gr.1–4, Gr.B, Super Formula, Kart, N100–N1000)
   - type (Road / Racing / Hypercar / VGT / préparateur)
   - traction (FF, FR, MR, RR, 4WD)
5. Options : GT Auto, kit large, **swap moteur** (uniquement si la voiture est éligible), pièces Ultimate (roulette).
6. **Générer le plan** — ou **Proposer une voiture** si tu n’as pas encore choisi.

## Ce que tu reçois

- Liste d’achats par étage d’atelier, avec **prix boutique relevés en jeu** (Roadster NA → AMG GT Black Series, sept. 2026) et le *pourquoi*
- GT Auto : kit large, jantes, aéro, **swap choisi** (prix GT Auto du moteur)
- Feuille de réglages : hauteur, ressorts, ARB, amortos, carrossage, LSD, aéro, boîte, ECU/lest, aides
- Plan de session (ordre de montage, PP, T° pneus)
- Copie presse-papiers / impression

## Données

| Source | Contenu |
| --- | --- |
| [gt7info](https://github.com/ddm999/gt7info) | IDs voitures, circuits, swaps |
| Wiki GT7 (atelier) | Catalogue Sports → Ultimate + GT Auto, rangs de déblocage |
| Moteur TuneLab | Profil de circuit (rapide / technique / terre / neige), priorité chassis vs puissance, detune PP |

La traction (FF/FR/MR/RR/4WD) est **déduite du nom** + table d’exceptions. Tu peux la forcer dans Options atelier.

La feuille de réglages reprend la présentation GT7 (AV / AR, crans exacts). L’interface est prévue PC et mobile (modales plein écran, boutons 44 px, feuille lisible au pouce).

## Couverture (patch 1.72 — Spec IV partie 1, oct. 2026)

- **590 voitures** (gt7info) : nouveautés 1.72 incluses (Citroën 2 CV, Ferrari F355, Honda Step WGN, Civic Si Group A, RX-VISION GT3 EVO, Xiaomi VGT).
- **294 swaps** : toutes les combinaisons connues jusqu’à la 1.72 (gt7info jusqu’à la 1.63, compendium GTPlanet pour 1.64 → 1.71, notes de patch pour les 12 swaps 1.72).
- **Sportsland SUGO** ajouté (tracé principal ; données réelles, à confirmer avec la fiche officielle GT7).
- Miniatures : gtplus.app (repli sur initiales si l’image n’existe pas).

## Limites honnêtes

- PP stock Road / Hypercar / VGT : fourchettes *indicatives* + seed `data/car_overrides.csv` (N-class dérivée). Pas un dump officiel Polyphony.
- Les Gr. / racing ont souvent les pièces déjà montées ou indisponibles : n’achète que ce que le menu affiche.
- Un swap change poids et PP : retaille ECU / lest / boîte après.
- Les pièces Ultimate ne s’achètent pas, elles sortent des tickets roulette 3★/4★.
- L’outil ne lit pas ta PS5 : c’est un copilote, pas un extracteur de replay.

## API

```
GET  /api/meta
GET  /api/cars?q=supra
GET  /api/tracks?q=spa
POST /api/tune     { car_id, track_id, collector_level, ... }
POST /api/suggest  { track_id, categories, drivetrains, ... }
```
