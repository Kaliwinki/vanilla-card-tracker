# Développement

## Règles du projet

- Suivi manuel seulement : aucune vérification automatique du solde,
  aucune surveillance en continu, aucune alerte externe.
- Jamais de numéro complet, d'expiration ou de CVV dans l'interface
  ni dans les données locales : surnom et 4 derniers chiffres seulement.
- `cartes-locales.json` reste sur le PC de l'utilisateur, hors Git.

## À valider sur un vrai PC Windows

1. `lancer.bat` ouvre l'interface.
2. Ajout d'une carte, note d'un solde, baisse détectée en rouge.
3. Le bouton du site officiel ouvre la bonne adresse.
4. Les données survivent à la fermeture et à la réouverture.
