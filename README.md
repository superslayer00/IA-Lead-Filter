# IA-Lead-Filter

Script Python qui lit des messages clients, repère leur sentiment et leur niveau d'urgence avec l'API OpenAI, puis range le résultat dans un fichier Excel. Pensé pour alimenter un workflow n8n ou Make.

## Fonctionnement

1. Le script lit une liste de messages dans un fichier JSON.
2. Pour chaque message, il demande à l'API OpenAI (`gpt-4o-mini`) une réponse JSON avec trois informations : le sentiment (Positif, Neutre ou Négatif), l'urgence (Faible, Moyenne ou Haute) et une courte raison en français.
3. Les lignes sont triées par urgence : Haute, Moyenne, Faible, puis les analyses impossibles.
4. Le résultat est écrit dans un fichier Excel : en-tête en gras, premiere ligne figée, filtres actifs, colonnes ajustées et couleur de fond selon l'urgence (rouge clair pour Haute, jaune clair pour Moyenne, vert clair pour Faible).

Si l'appel à l'API échoue pour un message, le script continue : la ligne est marquée « Inconnu » avec la raison « Analyse impossible ».

## Installation

Python 3.9 ou plus récent est nécessaire.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Clé API

La clé n'est jamais écrite dans le code. Elle se lit dans la variable d'environnement `OPENAI_API_KEY` :

```bash
export OPENAI_API_KEY=sk-votre-cle
```

Sans clé, le script affiche un message clair et s'arrête.

## Utilisation

```bash
python main.py
```

Par défaut, le script lit `donnees_test.json` et écrit `resultats_lead_filter.xlsx`. On peut passer d'autres chemins en argument :

```bash
python main.py mes_messages.json resultats.xlsx
```

## Format du fichier d'entrée

Une liste d'objets JSON :

```json
[
  {
    "id": 1,
    "client": "Jean Dupont",
    "email": "jean.dupont@email.com",
    "message": "Je n'arrive pas à me connecter, c'est urgent.",
    "date": "2026-10-25T09:00:00"
  }
]
```

## Colonnes du fichier Excel

`id`, `client`, `email`, `date`, `message`, `sentiment`, `urgence`, `raison`.

## Utilisation dans n8n ou Make

Le script se lance comme une commande dans un nœud « Execute Command » (n8n) ou un module « Run script » (Make). Il suffit d'écrire le fichier JSON d'entrée, de lancer `python main.py entree.json sortie.xlsx`, puis de lire le fichier Excel produit.

## Tests

```bash
python3 -m unittest -v
```

Les tests remplacent l'appel réseau par une réponse simulée : aucune clé API n'est nécessaire.

## Limites

- Chaque message envoyé à l'API est facturé. Avec `gpt-4o-mini`, le coût reste faible.
- Les réponses de l'IA restent des propositions : elles sont à relire avant d'être utilisées.
- Le tri par urgence se fait sur le texte, sans tenir compte de l'ancienneté du message.
