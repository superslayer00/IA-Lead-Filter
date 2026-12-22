"""Analyse des messages clients avec l'API OpenAI et export vers Excel.

Usage :
    python main.py                       # donnees_test.json -> resultats_lead_filter.xlsx
    python main.py entrees.json sortie.xlsx
"""

import json
import os
import sys
import time

import pandas as pd
import requests
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill

API_URL = "https://api.openai.com/v1/chat/completions"
MODELE = "gpt-4o-mini"

ENTREE_DEFAUT = "donnees_test.json"
SORTIE_DEFAUT = "resultats_lead_filter.xlsx"

SENTIMENTS = ["Positif", "Neutre", "Négatif"]
URGENCES = ["Faible", "Moyenne", "Haute"]
ORDRE_URGENCE = {"Haute": 0, "Moyenne": 1, "Faible": 2, "Inconnue": 3}

COLONNES = ["id", "client", "email", "date", "message", "sentiment", "urgence", "raison"]
LARGEURS = {"A": 6, "B": 20, "C": 30, "D": 20, "E": 70, "F": 12, "G": 12, "H": 50}
COULEURS = {
    "Haute": "FDE2E1",
    "Moyenne": "FFF3C4",
    "Faible": "DDF4E4",
    "Inconnue": "EEEEEE",
}

CONSIGNE = (
    "Tu analyses un message envoyé par un client à une entreprise. "
    "Réponds uniquement par un objet JSON, sans texte autour, avec exactement ces clés : "
    '"sentiment" (Positif, Neutre ou Négatif), '
    '"urgence" (Faible, Moyenne ou Haute), '
    '"raison" (une courte phrase en français qui explique ta réponse).'
)

PAUSE = 0.3


def charger_messages(chemin):
    """Lit le fichier JSON et renvoie la liste des messages."""
    with open(chemin, "r", encoding="utf-8") as fichier:
        messages = json.load(fichier)
    if not isinstance(messages, list):
        raise ValueError("Le fichier doit contenir une liste de messages.")
    return messages


def normaliser_analyse(contenu):
    """Transforme la réponse texte de l'IA en dictionnaire vérifié."""
    contenu = contenu.strip()
    if contenu.startswith("```"):
        contenu = contenu.strip("`").strip()
        if contenu.lower().startswith("json"):
            contenu = contenu[4:].strip()

    analyse = json.loads(contenu)
    if not isinstance(analyse, dict):
        raise ValueError("La réponse de l'IA n'est pas un objet JSON.")

    sentiment = analyse.get("sentiment")
    urgence = analyse.get("urgence")
    raison = str(analyse.get("raison") or "").strip()

    return {
        "sentiment": sentiment if sentiment in SENTIMENTS else "Inconnu",
        "urgence": urgence if urgence in URGENCES else "Inconnue",
        "raison": raison or "Analyse non détaillée",
    }


def analyser_message(texte, cle_api):
    """Demande à l'API le sentiment et l'urgence d'un message."""
    reponse = requests.post(
        API_URL,
        headers={
            "Authorization": "Bearer " + cle_api,
            "Content-Type": "application/json",
        },
        json={
            "model": MODELE,
            "messages": [
                {"role": "system", "content": CONSIGNE},
                {"role": "user", "content": texte},
            ],
            "temperature": 0.2,
            "response_format": {"type": "json_object"},
        },
        timeout=20,
    )
    reponse.raise_for_status()
    contenu = reponse.json()["choices"][0]["message"]["content"]
    return normaliser_analyse(contenu)


def analyser_messages(messages, cle_api):
    """Analyse chaque message puis trie les lignes par urgence."""
    lignes = []
    for message in messages:
        texte = str(message.get("message", "")).strip()
        client = message.get("client", "")
        try:
            analyse = analyser_message(texte, cle_api)
        except (requests.exceptions.RequestException, KeyError, IndexError, ValueError) as erreur:
            print(f"  ! {client} : analyse impossible ({erreur})")
            analyse = {
                "sentiment": "Inconnu",
                "urgence": "Inconnue",
                "raison": "Analyse impossible",
            }

        lignes.append(
            {
                "id": message.get("id"),
                "client": client,
                "email": message.get("email", ""),
                "date": message.get("date", ""),
                "message": texte,
                "sentiment": analyse["sentiment"],
                "urgence": analyse["urgence"],
                "raison": analyse["raison"],
            }
        )
        print(f"  {client} : {analyse['sentiment']} / {analyse['urgence']}")
        time.sleep(PAUSE)

    lignes.sort(key=lambda ligne: ORDRE_URGENCE.get(ligne["urgence"], 3))
    return lignes


def ecrire_excel(lignes, chemin_sortie):
    """Écrit les lignes dans un fichier Excel lisible et coloré par urgence."""
    pd.DataFrame(lignes, columns=COLONNES).to_excel(chemin_sortie, index=False)

    classeur = load_workbook(chemin_sortie)
    feuille = classeur.active

    feuille.freeze_panes = "A2"
    for cellule in feuille[1]:
        cellule.font = Font(bold=True)
    for colonne, largeur in LARGEURS.items():
        feuille.column_dimensions[colonne].width = largeur
    for ligne in range(2, feuille.max_row + 1):
        urgence = feuille.cell(row=ligne, column=7).value
        couleur = COULEURS.get(urgence, "FFFFFF")
        for colonne in range(1, len(COLONNES) + 1):
            feuille.cell(row=ligne, column=colonne).fill = PatternFill("solid", fgColor=couleur)
    feuille.auto_filter.ref = f"A1:H{feuille.max_row}"

    classeur.save(chemin_sortie)


def main():
    cle_api = os.getenv("OPENAI_API_KEY", "").strip()
    if not cle_api:
        print("Clé API manquante. Définissez la variable d'environnement OPENAI_API_KEY, par exemple :")
        print("  export OPENAI_API_KEY=sk-...")
        sys.exit(1)

    chemin_entree = sys.argv[1] if len(sys.argv) > 1 else ENTREE_DEFAUT
    chemin_sortie = sys.argv[2] if len(sys.argv) > 2 else SORTIE_DEFAUT

    try:
        messages = charger_messages(chemin_entree)
    except (OSError, ValueError) as erreur:
        print(f"Impossible de lire {chemin_entree} : {erreur}")
        sys.exit(1)

    print(f"{len(messages)} message(s) à analyser avec {MODELE}...")
    lignes = analyser_messages(messages, cle_api)
    ecrire_excel(lignes, chemin_sortie)
    print(f"Terminé : {len(lignes)} ligne(s) écrite(s) dans {chemin_sortie}")


if __name__ == "__main__":
    main()
