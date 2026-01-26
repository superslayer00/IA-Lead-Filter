import json
import requests
import pandas as pd
import os
import time

# Configuration de l'API (À remplacer par votre vraie clé ou via variable d'environnement)
# Pour ce POC, on peut utiliser une variable d'environnement 'OPENAI_API_KEY'
API_KEY = os.getenv("OPENAI_API_KEY")
API_URL = "https://api.openai.com/v1/chat/completions"

def charger_donnees(chemin_fichier):
    """
    Charge les données depuis un fichier JSON.
    """
    try:
        with open(chemin_fichier, 'r', encoding='utf-8') as f:
            data = json.load(f)
        print(f"✅ {len(data)} messages chargés depuis {chemin_fichier}")
        return data
    except FileNotFoundError:
        print(f"❌ Erreur : Le fichier {chemin_fichier} est introuvable.")
        return []
    except json.JSONDecodeError:
        print(f"❌ Erreur : Le fichier {chemin_fichier} n'est pas un JSON valide.")
        return []

def analyser_message(message):
    """
    Envoie le message à l'API LLM pour analyse de sentiment et d'urgence.
    Retourne un dictionnaire avec le sentiment et l'urgence.
    """
    
    # Structure de la réponse par défaut en cas d'erreur ou si pas de clé API
    resultat_defaut = {"sentiment": "Inconnu", "urgence": "Inconnue", "raison": "Analyse non effectuée"}

    if not API_KEY:
        # Simulation pour le POC si pas de clé API configurée
        # Pour éviter de bloquer l'utilisateur sans clé, on renvoie une simulation basique ou un message
        print("⚠️ Pas de clé API détectée. Mode simulation (ou configurez OPENAI_API_KEY).")
        return resultat_defaut

    # Prompt système pour guider l'IA
    system_prompt = """
    Tu es un assistant support client expert. Analyse le message suivant et retourne UNIQUEMENT un JSON avec 3 clés :
    - "sentiment" : "Positif", "Neutre", ou "Négatif"
    - "urgence" : "Faible", "Moyenne", ou "Haute"
    - "raison" : Une courte phrase expliquant pourquoi.
    """

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": "gpt-3.5-turbo", # Ou gpt-4o-mini pour plus de rapidité/coût
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content message": message}
        ],
        "temperature": 0.3 # Faible température pour des réponses plus déterministes
    }

    try:
        response = requests.post(API_URL, headers=headers, json=payload, timeout=10)
        response.raise_for_status() # Lève une exception si code HTTP d'erreur
        
        data = response.json()
        content = data['choices'][0]['message']['content']
        
        # On essaie de parser la réponse de l'IA qui doit être du JSON
        analyse = json.loads(content)
        return analyse

    except requests.exceptions.RequestException as e:
        print(f"⚠️ Erreur de connexion API : {e}")
        return resultat_defaut
    except json.JSONDecodeError:
        print("⚠️ Erreur : La réponse de l'IA n'était pas un JSON valide.")
        return resultat_defaut

def sauvegarder_resultats(donnees, chemin_sortie):
    """
    Sauvegarde les données enrichies dans un fichier Excel.
    """
    df = pd.DataFrame(donnees)
    
    try:
        df.to_excel(chemin_sortie, index=False)
        print(f"✅ Analyse terminée ! Résultats sauvegardés dans '{chemin_sortie}'")
    except Exception as e:
        print(f"❌ Erreur lors de la sauvegarde : {e}")

def main():
    print("--- Démarrage de IA-Lead-Filter ---")
    
    # 1. Chargement des données
    fichier_entree = "donnees_test.json"
    messages = charger_donnees(fichier_entree)

    if not messages:
        return

    messages_analyses = []

    # 2. Traitement des messages
    print("⏳ Analyse des messages en cours...")
    for item in messages:
        print(f"   -> Traitement du message de {item['client']}...")
        
        # On analyse le texte du message
        analyse = analyser_message(item['message'])
        
        # On enrichit l'objet message avec les résultats
        item['sentiment'] = analyse.get('sentiment', 'Inconnu')
        item['urgence'] = analyse.get('urgence', 'Inconnue')
        item['raison_analyse'] = analyse.get('raison', '')
        
        messages_analyses.append(item)
        
        # Petite pause pour éviter de spammer l'API (rate limiting)
        time.sleep(0.5)

    # 3. Sauvegarde
    fichier_sortie = "resultats_lead_filter.xlsx"
    sauvegarder_resultats(messages_analyses, fichier_sortie)

if __name__ == "__main__":
    main()
