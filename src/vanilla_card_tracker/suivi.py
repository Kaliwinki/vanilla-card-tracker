"""Données locales du suivi manuel.

On n'enregistre que le surnom, les 4 derniers chiffres, le montant acheté
et les soldes notés à la main. Jamais de numéro complet ni de CVV.
"""

from __future__ import annotations

import json
import re
import uuid
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

FICHIER_PAR_DEFAUT = Path.cwd() / "cartes-locales.json"


def analyser_montant(texte: str) -> Decimal:
    correspondance = re.search(r"\d[\d\s.,]*\d|\d", texte.strip())
    if not correspondance:
        raise ValueError("Montant illisible, par exemple : 50 ou 50,00")
    brut = correspondance.group(0).replace(" ", "")
    if "," in brut and "." in brut:
        if brut.rfind(",") > brut.rfind("."):
            brut = brut.replace(".", "").replace(",", ".")
        else:
            brut = brut.replace(",", "")
    elif "," in brut:
        parties = brut.split(",")
        brut = brut.replace(",", ".") if len(parties[-1]) == 2 else brut.replace(",", "")
    try:
        montant = Decimal(brut)
    except InvalidOperation as erreur:
        raise ValueError("Montant illisible, par exemple : 50 ou 50,00") from erreur
    if montant < 0:
        raise ValueError("Le montant ne peut pas être négatif.")
    return montant


def valider_derniers4(texte: str) -> str:
    chiffres = texte.strip()
    if not (chiffres.isdigit() and len(chiffres) == 4):
        raise ValueError("Tape seulement les 4 derniers chiffres de la carte.")
    return chiffres


def valider_date(texte: str) -> str:
    try:
        return date.fromisoformat(texte.strip()).isoformat()
    except ValueError as erreur:
        raise ValueError("Date attendue au format AAAA-MM-JJ, par exemple 2026-12-18.") from erreur


def nouvelle_carte(surnom: str, derniers4: str, montant_achete: str, date_achat: str) -> dict:
    surnom = surnom.strip()
    if not surnom:
        raise ValueError("Donne un surnom à la carte, par exemple : Visa 1.")
    return {
        "id": uuid.uuid4().hex,
        "surnom": surnom,
        "derniers4": valider_derniers4(derniers4),
        "montant_achete": f"{analyser_montant(montant_achete):.2f}",
        "date_achat": valider_date(date_achat),
        "historique": [],
    }


def dernier_solde(carte: dict) -> Decimal | None:
    if not carte["historique"]:
        return None
    return Decimal(carte["historique"][-1]["solde"])


def noter_solde(carte: dict, solde_texte: str, quand: datetime | None = None) -> Decimal:
    """Ajoute un solde noté à la main. Retourne la variation.

    La variation est calculée par rapport au solde noté précédent,
    ou par rapport au montant acheté pour la première note.
    Une variation négative veut dire que le solde a baissé.
    """
    solde = analyser_montant(solde_texte)
    precedent = dernier_solde(carte)
    reference = precedent if precedent is not None else Decimal(carte["montant_achete"])
    moment = quand or datetime.now().astimezone()
    carte["historique"].append(
        {"date": moment.isoformat(timespec="seconds"), "solde": f"{solde:.2f}"}
    )
    return solde - reference


def etat_carte(carte: dict) -> str:
    """'baisse', 'stable', 'hausse' ou 'jamais vérifiée'."""
    historique = carte["historique"]
    if not historique:
        return "jamais vérifiée"
    dernier = Decimal(historique[-1]["solde"])
    if len(historique) >= 2:
        reference = Decimal(historique[-2]["solde"])
    else:
        reference = Decimal(carte["montant_achete"])
    if dernier < reference:
        return "baisse"
    if dernier > reference:
        return "hausse"
    return "stable"


def charger(fichier: Path = FICHIER_PAR_DEFAUT) -> list[dict]:
    if not fichier.exists():
        return []
    donnees = json.loads(fichier.read_text(encoding="utf-8"))
    if not isinstance(donnees, list):
        raise ValueError("Le fichier de données locales est illisible.")
    return donnees


def sauvegarder(cartes: list[dict], fichier: Path = FICHIER_PAR_DEFAUT) -> None:
    fichier.write_text(
        json.dumps(cartes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
