# 🚀 IA-Lead-Filter (POC)

**Automatisaton du Support Client par l'Intelligence Artificielle.**

Ce projet est une **Proof of Concept (POC)** démontrant comment une IA peut pré-traiter les messages clients pour aider les équipes de support à prioriser les urgences.

## 🎯 Objectif
Analyser automatiquement une liste de messages clients entrants pour :
1. **Détecter le sentiment** (Positif, Neutre, Négatif).
2. **Évaluer l'urgence** (Haute, Moyenne, Faible).
3. **Expliquer la raison** de cette classification.

Idéal pour être intégré ensuite dans un workflow **Make (Integromat)** ou **n8n**.

## 📂 Structure du projet
- `main.py` : Le cerveau du projet. Lit les données, interroge l'IA, et sauvegarde le résultat.
- `donnees_test.json` : Fichier simulant des emails ou messages reçus (tickets support).
- `resultats_lead_filter.xlsx` : (Généré) Le fichier Excel final avec les colonnes d'analyse ajoutées.

## 🛠️ Installation

1. **Pré-requis** : Avoir Python installé.
2. **Installer les librairies** :
   Ouvrez votre terminal et exécutez :
   ```bash
   pip install requests pandas openpyxl
   ```

## 🚀 Utilisation

1. **Configurer la clé API** (Optionnel pour tester le flux, Requis pour l'IA) :
   - Le script cherche une variable d'environnement `OPENAI_API_KEY`.
   - Vous pouvez la définir temporairement dans votre terminal :
     ```bash
     # Mac/Linux
     export OPENAI_API_KEY="sk-..."
     
     # Windows (Powershell)
     $env:OPENAI_API_KEY="sk-..."
     ```
   - *Note : Si aucune clé n'est trouvée, le script fonctionnera en mode "simulation" et indiquera "Analyse non effectuée".*

2. **Lancer le script** :
   ```bash
   python main.py
   ```

3. **Voir les résultats** :
   Ouvrez le fichier `resultats_lead_filter.xlsx` créé dans le dossier.

## 🔮 Et après ? (Intégration No-Code)
Ce script Python est une brique logique. Dans un système de production réel (SaaS), cette logique serait remplacée ou encapsulée par des outils comme **n8n** ou **Make** :
- **Trigger** : Nouveau mail reçu (Gmail/Outlook).
- **Action HTTP** : Appel à l'API OpenAI (comme fait ici dans `analyser_message`).
- **Action Table** : Ajouter une ligne dans Airtable ou Notion avec le tag "Urgent".

---
*Projet réalisé à titre démonstratif pour un usage étudiant/académique.*
