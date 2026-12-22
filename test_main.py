"""Tests de main.py, sans appel réseau."""

import json
import os
import tempfile
import unittest
from unittest.mock import MagicMock, patch

import pandas as pd
import requests

import main


def fausse_reponse(contenu):
    """Fabrique une réponse HTTP qui ressemble à celle de l'API OpenAI."""
    reponse = MagicMock()
    reponse.json.return_value = {"choices": [{"message": {"content": contenu}}]}
    reponse.raise_for_status.return_value = None
    return reponse


MESSAGES = [
    {"id": 1, "client": "Léa", "email": "lea@example.com", "message": "Pouvez-vous me rappeler ?", "date": "2026-01-10"},
    {"id": 2, "client": "Marc", "email": "marc@example.com", "message": "Tout est bloqué !", "date": "2026-01-10"},
]


class NormaliserAnalyseTest(unittest.TestCase):
    def test_reponse_valide(self):
        resultat = main.normaliser_analyse(
            '{"sentiment": "Négatif", "urgence": "Haute", "raison": "Client bloqué"}'
        )
        self.assertEqual(
            resultat,
            {"sentiment": "Négatif", "urgence": "Haute", "raison": "Client bloqué"},
        )

    def test_reponse_entre_balises_code(self):
        contenu = '```json\n{"sentiment": "Positif", "urgence": "Faible", "raison": "Remarque"} \n```'
        resultat = main.normaliser_analyse(contenu)
        self.assertEqual(resultat["sentiment"], "Positif")
        self.assertEqual(resultat["urgence"], "Faible")

    def test_valeurs_inconnues(self):
        resultat = main.normaliser_analyse('{"sentiment": "Content", "urgence": "Basse"}')
        self.assertEqual(resultat["sentiment"], "Inconnu")
        self.assertEqual(resultat["urgence"], "Inconnue")
        self.assertEqual(resultat["raison"], "Analyse non détaillée")

    def test_reponse_invalide(self):
        with self.assertRaises(ValueError):
            main.normaliser_analyse("Je ne sais pas.")


class AnalyserMessagesTest(unittest.TestCase):
    @patch("main.time.sleep")
    def test_tri_par_urgence_et_erreur_continue(self, _sleep):
        reponses = [
            fausse_reponse('{"sentiment": "Neutre", "urgence": "Moyenne", "raison": "Question simple"}'),
            requests.exceptions.ConnectionError("réseau coupé"),
        ]
        with patch("main.requests.post", side_effect=reponses) as post:
            lignes = main.analyser_messages(MESSAGES, "cle-test")

        self.assertEqual(post.call_count, 2)
        self.assertEqual(lignes[0]["urgence"], "Moyenne")
        self.assertEqual(lignes[1]["urgence"], "Inconnue")
        self.assertEqual(lignes[1]["raison"], "Analyse impossible")
        self.assertEqual(lignes[1]["client"], "Marc")


class EcrireExcelTest(unittest.TestCase):
    def test_fichier_ecrit_et_colore(self):
        lignes = [
            {"id": 1, "client": "Léa", "email": "lea@example.com", "date": "2026-01-10",
             "message": "Question", "sentiment": "Neutre", "urgence": "Moyenne", "raison": "Question simple"},
            {"id": 2, "client": "Marc", "email": "marc@example.com", "date": "2026-01-10",
             "message": "Bloqué", "sentiment": "Négatif", "urgence": "Haute", "raison": "Client bloqué"},
        ]
        with tempfile.TemporaryDirectory() as dossier:
            sortie = os.path.join(dossier, "resultats.xlsx")
            main.ecrire_excel(lignes, sortie)

            self.assertTrue(os.path.exists(sortie))
            tableau = pd.read_excel(sortie)
            self.assertEqual(list(tableau.columns), main.COLONNES)
            self.assertEqual(len(tableau), 2)


class MainTest(unittest.TestCase):
    def test_cle_api_manquante(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(SystemExit) as erreur:
                main.main()
        self.assertEqual(erreur.exception.code, 1)


if __name__ == "__main__":
    unittest.main()
