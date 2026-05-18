import math
from typing import List, Dict, Any

# Constantes métier
LONGUEUR_BARRE_STANDARD = 12.0
PRIX_TONNE = 525000.0

# Correspondance Diamètre -> Nombre de barres par tonne
BARRES_PAR_TONNE = {
    6: 375,
    8: 210,
    10: 135,
    12: 93,
    14: 68
}

def clean_float(value_str: str) -> float:
    """Nettoie une chaîne de caractères et la convertit en float."""
    if not value_str or not str(value_str).strip():
        return 0.0
    s = str(value_str).replace("A =", "").replace("B =", "").replace("C =", "").strip()
    s = s.replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return 0.0

def process_armature_csv_lines(all_lines: List[str]) -> Dict[str, Any]:
    """
    Traite une liste de lignes CSV (combinées depuis plusieurs fichiers).
    Retourne un dictionnaire contenant les longueurs par diamètre et le récapitulatif financier.
    """
    # Cumul des longueurs par diamètre (en ml)
    lengths_ml = {6: 0.0, 8: 0.0, 10: 0.0, 12: 0.0, 14: 0.0}

    for line in all_lines:
        line = line.strip()
        if not line or line.startswith(";"):
            continue
            
        parts = line.split(";")
        if len(parts) < 8:
            continue
            
        try:
            # D'après l'analyse du CSV :
            # parts[4] -> Diamètre (6, 8, 10, 12, 14)
            # parts[6] -> Quantité
            # parts[7] -> Variable A
            # parts[8] -> Variable B (si présent)
            # parts[9] -> Variable C (si présent)
            
            diametre_str = parts[4].strip()
            if not diametre_str.isdigit():
                continue
                
            diametre = int(diametre_str)
            if diametre not in lengths_ml:
                continue

            quantite = clean_float(parts[6])
            var_a = clean_float(parts[7])
            var_b = clean_float(parts[8]) if len(parts) > 8 else 0.0
            var_c = clean_float(parts[9]) if len(parts) > 9 else 0.0

            # Calcul de la longueur
            ml = 0.0
            if diametre == 6:
                ml = quantite * (var_b * 2 + var_c * 2 + 0.05)
            elif diametre in [8, 10, 12, 14]:
                ml = quantite * var_a
                
            lengths_ml[diametre] += ml
            
        except Exception as e:
            # On ignore les lignes mal formatées (headers, etc.)
            continue

    # Préparation du résultat final
    results = []
    prix_total_fer = 0.0

    for diam in [6, 8, 10, 12, 14]:
        ml_total = lengths_ml[diam]
        if ml_total <= 0:
            continue

        # Calculs identiques à la macro VBA
        # Nbr barre = Plafond( Plafond(ml, 1) / 12, 1 )
        ml_ceil = math.ceil(ml_total)
        nbr_barre = math.ceil(ml_ceil / LONGUEUR_BARRE_STANDARD)
        
        nbr_barre_tonne = BARRES_PAR_TONNE[diam]
        prix_par_barre = PRIX_TONNE / nbr_barre_tonne
        prix_total = nbr_barre * prix_par_barre

        prix_total_fer += prix_total

        results.append({
            "diametre": f"HA{diam}",
            "longueur_ml": round(ml_total, 2),
            "nbr_barre": nbr_barre,
            "prix_tonne": PRIX_TONNE,
            "nbr_barre_tonne": nbr_barre_tonne,
            "prix_par_barre": round(prix_par_barre, 0),
            "prix_total": round(prix_total, 0)
        })

    return {
        "lignes": results,
        "prix_total_fer": round(prix_total_fer, 0)
    }
