import sys
import tempfile
import unittest
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from vanilla_card_tracker.suivi import (  # noqa: E402
    analyser_montant,
    charger,
    etat_carte,
    noter_solde,
    nouvelle_carte,
    sauvegarder,
)


class TestSuivi(unittest.TestCase):
    def test_montants(self):
        self.assertEqual(analyser_montant("50"), Decimal("50"))
        self.assertEqual(analyser_montant("50,00 $"), Decimal("50.00"))
        self.assertEqual(analyser_montant("$1,234.56"), Decimal("1234.56"))
        with self.assertRaises(ValueError):
            analyser_montant("aucun")

    def test_carte_sans_numero_complet(self):
        carte = nouvelle_carte("Visa 1", "1234", "50", "2026-12-18")
        self.assertEqual(carte["derniers4"], "1234")
        with self.assertRaises(ValueError):
            nouvelle_carte("Visa 1", "4111111111111111", "50", "2026-12-18")

    def test_baisse_detectee(self):
        carte = nouvelle_carte("Visa 1", "1234", "50", "2026-12-18")
        moment = datetime(2026, 12, 18, tzinfo=timezone.utc)
        self.assertEqual(noter_solde(carte, "50", quand=moment), Decimal("0.00"))
        self.assertEqual(etat_carte(carte), "stable")
        self.assertEqual(noter_solde(carte, "35,50", quand=moment), Decimal("-14.50"))
        self.assertEqual(etat_carte(carte), "baisse")

    def test_sauvegarde_locale(self):
        carte = nouvelle_carte("Mastercard 1", "9876", "100", "2026-12-18")
        with tempfile.TemporaryDirectory() as dossier:
            fichier = Path(dossier) / "cartes-locales.json"
            sauvegarder([carte], fichier)
            relues = charger(fichier)
        self.assertEqual(relues[0]["surnom"], "Mastercard 1")
        self.assertNotIn("numero", relues[0])


if __name__ == "__main__":
    unittest.main()
