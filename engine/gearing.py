"""Étalonnage de boîte GT7 (Vmax + rapports progressifs + pont)."""

from __future__ import annotations

import math

# Part « vitesses régulières » dans l'étagement (le reste = écart de régime constant).
# 0.8 reproduit l'étagement des boîtes GT7 : gros saut 1re → 2e, rapports qui se
# resserrent ensuite (ex. 919 : 3.20 / 2.10 / 1.55 / 1.20 / 0.98 / 0.82 / 0.70).
PROGRESSIVE = 0.8


def _progressive(n: int, first: float, last: float, vmax: int) -> list[dict]:
    """Rapports + vitesse au rupteur, la dernière tombant pile à la Vmax."""
    if n <= 1:
        return [{"gear": 1, "ratio": round(first, 3), "speed": vmax}]
    v1 = vmax * last / first
    rows = []
    for i in range(n):
        t = i / (n - 1)
        v_lin = v1 + (vmax - v1) * t
        v_geo = v1 * (vmax / v1) ** t
        v = math.exp(PROGRESSIVE * math.log(v_lin) + (1 - PROGRESSIVE) * math.log(v_geo))
        rows.append({"gear": i + 1, "ratio": round(vmax * last / v, 3), "speed": int(round(v))})
    rows[0]["ratio"] = round(first, 3)
    rows[-1]["ratio"] = round(last, 3)
    rows[-1]["speed"] = vmax
    return rows


def build_gearing(track: dict, profile: dict, style: str, symptoms: list[str] | None = None,
                  vmax: int | None = None) -> dict:
    """vmax : Vmax retenue par la feuille. C'est la seule valeur affichée partout."""
    symptoms = symptoms or []
    name = (track.get("name") or "").lower()
    layout = profile.get("layout") or "mixed"
    base_vmax = int(profile.get("target_speed") or 270)
    straight = int(track.get("longest_straight") or 0)

    gears = 6
    first, last, final = 3.850, 0.920, 3.950
    nurb = any(k in name for k in ("nordschleife", "nurburgring", "nürburgring", "green hell"))
    if "route x" in name:
        gears, base_vmax, first, last, final = 8, max(base_vmax, 430), 3.150, 0.720, 2.850
    elif profile.get("oval"):
        gears, base_vmax, first, last, final = 6, max(base_vmax, 320), 3.250, 0.780, 3.350
    elif nurb:
        gears, base_vmax, first, last, final = 7, 310, 3.200, 0.700, 3.250
    elif layout == "high_speed" or profile.get("endurance"):
        gears, first, last, final = 7, 3.450, 0.820, 3.550
    elif layout == "technical":
        gears, base_vmax, first, last, final = 6, min(base_vmax, 245), 4.150, 0.980, 4.250
    elif style == "drift":
        gears, first, last, final = 5, 3.600, 1.050, 4.400

    # Symptômes de rupteur : on bouge la Vmax, le pont suit plus bas.
    vmax_delta = 0
    if "limiter_early" in symptoms:
        vmax_delta += 20
    if "limiter_never" in symptoms:
        vmax_delta -= 20
    if "launch_slow" in symptoms:
        first = round(first + 0.35, 3)
        final = round(final + 0.15, 3)
    if "gear_gap" in symptoms and gears < 8:
        gears += 1

    # Une seule Vmax : celle de la feuille si elle est fournie. Le pont suit
    # (pont plus court = Vmax plus basse) pour garder les rapports cohérents.
    target = max(120, int(vmax or base_vmax) + vmax_delta)
    if target != base_vmax and base_vmax > 0:
        final = final * base_vmax / target
    final = round(min(max(final, 2.0), 6.0), 3)

    rows = _progressive(gears, first, last, target)
    shifts = [round(100 * (1 - rows[i + 1]["ratio"] / rows[i]["ratio"])) for i in range(gears - 1)]

    howto = [
        "Réglages → Transmission (full custom / séquentielle) → Réglages manuels.",
        f"Entre le pont {final:.3f} puis chaque rapport. L'écran GT7 affiche « rapport / km/h » : "
        f"vise la vitesse indiquée à côté de chaque rapport.",
        f"La dernière ({rows[-1]['ratio']:.3f}) doit tomber sur {target} km/h (ligne de {straight} m). "
        "Si le jeu affiche plus, monte le pont ; s'il affiche moins, baisse-le. Ne touche pas aux rapports : "
        "le pont décale toute la boîte d'un bloc.",
        "Étagement progressif : gros saut 1re → 2e, puis les rapports se resserrent pour rester dans la "
        "plage de puissance quand l'aéro freine la voiture.",
    ]
    if "launch_slow" in symptoms:
        howto.append("Départ mou : la 1re est raccourcie, ne la rallonge pas.")
    if layout == "technical":
        howto.append("Circuit technique : mieux vaut taper le rupteur 5 m avant le freinage que relancer trop bas.")
    if layout == "high_speed" or nurb:
        howto.append("Circuit rapide : la dernière doit atteindre le rupteur pile en bout de ligne droite, pas 20 km/h plus loin.")

    return {
        "gears": gears,
        "max_speed": target,
        "final_drive": final,
        "ratios": rows,
        "shift_drop_pct": shifts,
        "spread": "serré (relance)" if layout == "technical" else ("long (Vmax)" if layout == "high_speed" else "équilibré"),
        "howto": howto,
        "note": (
            "Rapports calculés pour que la dernière atteigne la Vmax au rupteur. "
            "Le pont dépend de la voiture : cale-le avec la vitesse affichée par le jeu."
        ),
    }
