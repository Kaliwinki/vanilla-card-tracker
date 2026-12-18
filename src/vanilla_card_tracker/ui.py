"""Interface graphique Windows du suivi manuel (Tkinter).

Aucune vérification automatique : le bouton du site officiel ouvre ton
navigateur, tu vérifies toi-même, puis tu notes le solde vu ici.
"""

from __future__ import annotations

import os
import tkinter as tk
import webbrowser
from datetime import date
from tkinter import messagebox, ttk

from .suivi import (
    charger,
    dernier_solde,
    etat_carte,
    noter_solde,
    nouvelle_carte,
    sauvegarder,
)

URL_OFFICIELLE = os.environ.get(
    "VANILLA_BALANCE_URL", "https://www.vanillaprepaid.com/"
)

FOND = "#f4f6fb"
CARTE = "#ffffff"
TEXTE = "#17203a"
MUTED = "#667085"
ACCENT = "#1d4ed8"
ACCENT_SURVOL = "#1e40af"
ROUGE = "#b42318"
VERT = "#067647"
BORDURE = "#d0d5dd"


class Application(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Vanilla Card Tracker — suivi manuel")
        self.geometry("860x640")
        self.minsize(760, 560)
        self.configure(bg=FOND)
        try:
            self.cartes: list[dict] = charger()
        except Exception as erreur:
            self.cartes = []
            self.after(
                200,
                lambda: messagebox.showerror(
                    "Données locales", f"Impossible de lire les données : {erreur}"
                ),
            )
        self._construire()
        self._rafraichir_tableau()

    # ---------- construction ----------

    def _construire(self) -> None:
        cadre = tk.Frame(self, bg=FOND, padx=24, pady=20)
        cadre.pack(fill="both", expand=True)

        tk.Label(
            cadre, text="Vanilla Card Tracker", bg=FOND, fg=TEXTE,
            font=("Segoe UI", 20, "bold"),
        ).pack(anchor="w")
        tk.Label(
            cadre,
            text="Suivi manuel de tes propres cartes. Aucun numéro complet, "
                 "aucun CVV, aucune vérification automatique.",
            bg=FOND, fg=MUTED, font=("Segoe UI", 10),
        ).pack(anchor="w", pady=(4, 16))

        # Tableau des cartes
        colonnes = ("carte", "achete", "solde", "etat", "verifiee")
        self.tableau = ttk.Treeview(
            cadre, columns=colonnes, show="headings", height=7, selectmode="browse"
        )
        for colonne, titre, largeur in [
            ("carte", "Carte", 220),
            ("achete", "Montant acheté", 130),
            ("solde", "Dernier solde noté", 150),
            ("etat", "État", 140),
            ("verifiee", "Dernière vérification", 170),
        ]:
            self.tableau.heading(colonne, text=titre)
            self.tableau.column(colonne, width=largeur, anchor="w")
        self.tableau.tag_configure("baisse", foreground=ROUGE)
        self.tableau.tag_configure("stable", foreground=VERT)
        self.tableau.pack(fill="x")
        self.tableau.bind("<<TreeviewSelect>>", lambda _e: self._rafraichir_historique())

        bas = tk.Frame(cadre, bg=FOND)
        bas.pack(fill="both", expand=True, pady=(16, 0))

        # Ajouter une carte
        ajout = self._panneau(bas, "Ajouter une carte")
        ajout.pack(side="left", fill="y", padx=(0, 12))
        self.champ_surnom = self._champ(ajout, "Surnom (ex. Visa 1)")
        self.champ_derniers4 = self._champ(ajout, "4 derniers chiffres seulement")
        self.champ_montant = self._champ(ajout, "Montant acheté (ex. 50)")
        self.champ_date = self._champ(ajout, "Date d'achat (AAAA-MM-JJ)")
        self.champ_date.insert(0, date.today().isoformat())
        self._bouton(ajout, "Ajouter la carte", self._ajouter)

        # Vérifier / noter
        verification = self._panneau(bas, "Vérifier une carte")
        verification.pack(side="left", fill="both", expand=True)
        tk.Label(
            verification,
            text="1. Sélectionne la carte dans le tableau.\n"
                 "2. Ouvre le site officiel et vérifie toi-même.\n"
                 "3. Note ici le solde que tu as vu.",
            bg=CARTE, fg=MUTED, font=("Segoe UI", 10), justify="left",
        ).pack(anchor="w")
        self._bouton(
            verification, "Ouvrir le site officiel de vérification",
            lambda: webbrowser.open(URL_OFFICIELLE),
        )
        self.champ_solde = self._champ(verification, "Solde vu sur le site (ex. 50,00)")
        self._bouton(verification, "Noter ce solde", self._noter)
        tk.Label(
            verification, text="Historique de la carte sélectionnée",
            bg=CARTE, fg=TEXTE, font=("Segoe UI", 10, "bold"),
        ).pack(anchor="w", pady=(12, 4))
        self.historique = tk.Listbox(
            verification, height=6, font=("Segoe UI", 10),
            relief="solid", bd=1, highlightbackground=BORDURE,
        )
        self.historique.pack(fill="both", expand=True)
        bouton_supprimer = tk.Button(
            verification, text="Supprimer la carte sélectionnée",
            command=self._supprimer, bg=CARTE, fg=ROUGE,
            font=("Segoe UI", 10), relief="flat", cursor="hand2",
        )
        bouton_supprimer.pack(anchor="w", pady=(10, 0))

    def _panneau(self, parent, titre: str) -> tk.Frame:
        panneau = tk.Frame(
            parent, bg=CARTE, padx=16, pady=14,
            highlightbackground=BORDURE, highlightthickness=1,
        )
        tk.Label(
            panneau, text=titre, bg=CARTE, fg=TEXTE,
            font=("Segoe UI", 12, "bold"),
        ).pack(anchor="w", pady=(0, 8))
        return panneau

    def _champ(self, parent, etiquette: str) -> tk.Entry:
        tk.Label(
            parent, text=etiquette, bg=CARTE, fg=TEXTE,
            font=("Segoe UI", 10, "bold"),
        ).pack(anchor="w", pady=(8, 0))
        champ = tk.Entry(
            parent, font=("Segoe UI", 12), relief="solid", bd=1,
            highlightbackground=BORDURE, highlightcolor=ACCENT,
            highlightthickness=1, width=30,
        )
        champ.pack(fill="x", pady=(3, 0), ipady=5)
        return champ

    def _bouton(self, parent, texte: str, commande) -> tk.Button:
        bouton = tk.Button(
            parent, text=texte, command=commande,
            bg=ACCENT, fg="#ffffff", activebackground=ACCENT_SURVOL,
            activeforeground="#ffffff", font=("Segoe UI", 11, "bold"),
            relief="flat", cursor="hand2", pady=9,
        )
        bouton.pack(fill="x", pady=(14, 0))
        return bouton

    # ---------- actions ----------

    def _carte_selectionnee(self) -> dict | None:
        selection = self.tableau.selection()
        if not selection:
            return None
        identifiant = selection[0]
        for carte in self.cartes:
            if carte["id"] == identifiant:
                return carte
        return None

    def _ajouter(self) -> None:
        try:
            carte = nouvelle_carte(
                self.champ_surnom.get(),
                self.champ_derniers4.get(),
                self.champ_montant.get(),
                self.champ_date.get(),
            )
        except ValueError as erreur:
            messagebox.showwarning("Vérifie la saisie", str(erreur))
            return
        self.cartes.append(carte)
        sauvegarder(self.cartes)
        for champ in (self.champ_surnom, self.champ_derniers4, self.champ_montant):
            champ.delete(0, "end")
        self._rafraichir_tableau(selectionner=carte["id"])

    def _noter(self) -> None:
        carte = self._carte_selectionnee()
        if carte is None:
            messagebox.showwarning(
                "Aucune carte sélectionnée",
                "Sélectionne d'abord une carte dans le tableau.",
            )
            return
        try:
            variation = noter_solde(carte, self.champ_solde.get())
        except ValueError as erreur:
            messagebox.showwarning("Vérifie la saisie", str(erreur))
            return
        sauvegarder(self.cartes)
        self.champ_solde.delete(0, "end")
        self._rafraichir_tableau(selectionner=carte["id"])
        if variation < 0:
            messagebox.showwarning(
                "Solde en baisse",
                f"{carte['surnom']} (****{carte['derniers4']}) : "
                f"le solde a baissé de {abs(variation):.2f} $ depuis la "
                "dernière note.\n\nSi ce n'est pas toi qui l'as utilisée, "
                "appelle le numéro au dos de la carte pour l'historique "
                "des transactions et fais-la bloquer ou remplacer.",
            )
        else:
            messagebox.showinfo(
                "Solde noté",
                f"{carte['surnom']} (****{carte['derniers4']}) : "
                "aucune baisse depuis la dernière note.",
            )

    def _supprimer(self) -> None:
        carte = self._carte_selectionnee()
        if carte is None:
            return
        if not messagebox.askokcancel(
            "Supprimer",
            f"Supprimer {carte['surnom']} (****{carte['derniers4']}) "
            "et son historique local ?",
        ):
            return
        self.cartes = [c for c in self.cartes if c["id"] != carte["id"]]
        sauvegarder(self.cartes)
        self._rafraichir_tableau()

    # ---------- affichage ----------

    def _rafraichir_tableau(self, selectionner: str | None = None) -> None:
        for ligne in self.tableau.get_children():
            self.tableau.delete(ligne)
        for carte in self.cartes:
            solde = dernier_solde(carte)
            etat = etat_carte(carte)
            derniere = (
                carte["historique"][-1]["date"][:16].replace("T", " ")
                if carte["historique"] else "—"
            )
            etiquette = "baisse" if etat == "baisse" else (
                "stable" if etat in ("stable", "hausse") else ""
            )
            self.tableau.insert(
                "", "end", iid=carte["id"],
                values=(
                    f"{carte['surnom']}  ****{carte['derniers4']}",
                    f"{carte['montant_achete']} $",
                    f"{solde:.2f} $" if solde is not None else "—",
                    {"baisse": "⚠ en baisse", "stable": "stable",
                     "hausse": "en hausse"}.get(etat, etat),
                    derniere,
                ),
                tags=(etiquette,) if etiquette else (),
            )
        if selectionner and self.tableau.exists(selectionner):
            self.tableau.selection_set(selectionner)
        elif self.cartes:
            self.tableau.selection_set(self.cartes[0]["id"])
        self._rafraichir_historique()

    def _rafraichir_historique(self) -> None:
        self.historique.delete(0, "end")
        carte = self._carte_selectionnee()
        if carte is None:
            return
        self.historique.insert(
            "end",
            f"Achat le {carte['date_achat']} : {carte['montant_achete']} $",
        )
        for note in carte["historique"]:
            moment = note["date"][:16].replace("T", " ")
            self.historique.insert("end", f"{moment} : solde noté {note['solde']} $")


def main() -> int:
    Application().mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
