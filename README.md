# Vanilla Card Tracker

Petite interface Windows pour suivre **manuellement** tes propres cartes
prépayées Vanilla et repérer si un solde a baissé depuis ta dernière
vérification.

## Ce que ça fait

- Tu ajoutes une carte avec un surnom, ses **4 derniers chiffres**, le
  montant acheté et la date d'achat.
- Un bouton ouvre le site officiel de vérification dans ton navigateur.
  Tu y tapes toi-même les informations de ta carte, comme d'habitude.
- Tu notes ensuite le solde que tu as vu dans l'interface.
- Si le solde a baissé depuis la dernière note, la carte passe en rouge
  et l'interface t'avertit : quelqu'un l'a peut-être utilisée.

## Ce que ça ne fait pas

- Aucune vérification automatique, aucune surveillance en continu.
- Aucun numéro de carte complet, aucune date d'expiration, aucun CVV
  n'est demandé ni enregistré.
- Aucune alerte Discord, Telegram ou courriel.
- Tes données restent sur ton PC, dans `cartes-locales.json`.

## Utilisation sous Windows

1. Sur GitHub, clique **Code → Download ZIP**.
2. Décompresse le zip où tu veux, par exemple sur le Bureau.
3. Installe Python 3.11 ou plus récent depuis python.org, en cochant
   « Add python.exe to PATH », si ce n'est pas déjà fait.
4. Double-clique sur **`lancer.bat`**.

Aucune autre installation : le programme n'utilise que la bibliothèque
standard de Python.

## Si un solde a baissé sans que tu l'aies utilisée

Appelle le numéro imprimé au dos de la carte, demande l'historique des
transactions et fais bloquer ou remplacer la carte.

## Tests

```powershell
python -m unittest discover -s tests -v
```

GitHub lance aussi les tests automatiquement sur une machine Windows
à chaque envoi sur `main`.

## Structure

```text
vanilla-card-tracker/
├── lancer.bat
├── README.md
├── LICENSE
├── pyproject.toml
├── .gitignore
├── .github/workflows/tests-windows.yml
├── docs/DEVELOPPEMENT.md
├── src/vanilla_card_tracker/
│   ├── __init__.py
│   ├── __main__.py
│   ├── suivi.py      # données locales et détection de baisse
│   └── ui.py         # interface graphique Windows (Tkinter)
└── tests/test_suivi.py
```

Projet personnel, sans affiliation avec Vanilla, Visa ou Mastercard.
Vérifie toujours que l'adresse ouverte est celle imprimée au dos de ta carte.
