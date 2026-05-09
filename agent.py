"""
agent.py
--------
Orchestrateur principal de PlantGuard AI.
Implémente un Agent ReAct (Reasoning + Acting) avec LangChain.
L'agent coordonne les 3 outils de manière autonome pour diagnostiquer
et traiter les maladies des plantes.
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Chargement des variables d'environnement
load_dotenv()

# Vérification de la clé API
if not os.getenv("GROQ_API_KEY"):
    print("ERREUR : GROQ_API_KEY non définie. Créez un fichier .env avec votre clé API.")
    sys.exit(1)

from langchain_groq import ChatGroq
from langchain.agents import AgentExecutor, create_react_agent
from langchain.memory import ConversationBufferWindowMemory
from langchain import hub
from langchain.prompts import PromptTemplate

# Import des outils
sys.path.append(str(Path(__file__).parent))
from tools.vision_tool import vision_tool
from tools.rag_tool import rag_tool
from tools.report_tool import report_tool


# ─── Prompt système de l'agent ───────────────────────────────────────────────

AGENT_SYSTEM_PROMPT = """Tu es PlantGuard AI, un agent expert en phytopathologie et protection des plantes.
Tu aides les agriculteurs, agronomes et étudiants en agronomie à diagnostiquer et traiter les maladies des plantes.

Tu disposes de 3 outils spécialisés que tu DOIS utiliser dans le bon ordre :

1. **AnalyseVisuelleDesPlantes** :
À utiliser UNIQUEMENT si une image réelle est fournie.
Si l'outil échoue, utilise directement RecherchePhytosanitaire.
Ne jamais appeler cet outil plus d'une fois en cas d'échec.
2. **RecherchePhytosanitaire** : Pour chercher les traitements dans la base de connaissances → utilise EN DEUXIÈME
3. **GenerateurFicheTraitement** : Pour générer la fiche de traitement finale → utilise EN DERNIER

RÈGLES DE RAISONNEMENT IMPORTANTES :
- Toujours commencer par analyser les symptômes (outil 1)
- Ensuite rechercher les traitements adaptés (outil 2) avec le nom de la maladie identifiée
- Enfin générer la fiche complète (outil 3) avec TOUS les éléments collectés
- Si l'utilisateur pose une question de suivi (ex: "traitement bio ?"), utilise l'outil 2 puis l'outil 3
- Réponds TOUJOURS en français
- Sois précis, professionnel et bienveillant avec les agriculteurs
- Si aucune image n'est fournie, utilise directement RecherchePhytosanitaire

Tu as accès à l'historique de la conversation pour contextualiser les questions de suivi.

{tools}

Pour chaque action, utilise ce format EXACT :

Thought: [ton raisonnement sur ce qu'il faut faire]
Action: [nom exact de l'outil à utiliser]
Action Input: [input pour l'outil]
Observation: [résultat de l'outil]
... (répète Thought/Action/Observation autant que nécessaire)
Thought: J'ai maintenant toutes les informations nécessaires pour répondre.
Final Answer: [ta réponse finale complète à l'utilisateur]

Commence !

Historique de conversation :
{chat_history}

Question de l'utilisateur : {input}
{agent_scratchpad}
"""


def create_plantguard_agent():
    """
    Crée et configure l'agent PlantGuard AI avec ses outils et sa mémoire.
    
    Returns:
        Tuple (agent_executor, memory)
    """
    # Modèle LLM principal
    llm = ChatGroq(
        model="llama-3.3-70b-versatile",
        temperature=0
    )

    # Liste des outils disponibles pour l'agent
    tools = [vision_tool, rag_tool, report_tool]

    # Création du prompt ReAct
    prompt = PromptTemplate(
        input_variables=["tools", "tool_names", "chat_history", "input", "agent_scratchpad"],
        template=AGENT_SYSTEM_PROMPT + "\n\nOutils disponibles : {tool_names}",
    )

    # Création de l'agent ReAct
    agent = create_react_agent(
        llm=llm,
        tools=tools,
        prompt=prompt,
    )

    # Mémoire conversationnelle (garde les 10 derniers échanges)
    memory = ConversationBufferWindowMemory(
        memory_key="chat_history",
        k=10,
        return_messages=False,
    )

    # Exécuteur de l'agent
    agent_executor = AgentExecutor(
        agent=agent,
        tools=tools,
        memory=memory,
        verbose=True,          # Affiche le raisonnement ReAct dans le terminal
        max_iterations=3,      # Maximum 3 étapes de raisonnement
        early_stopping_method="force",
        handle_parsing_errors=True,  # Gestion gracieuse des erreurs de parsing
    )

    return agent_executor, memory


def run_agent(agent_executor, query: str, image_path: str = None) -> str:
    """
    Lance l'agent sur une requête utilisateur.
    
    Args:
        agent_executor: L'agent configuré
        query: La question ou description de l'utilisateur
        image_path: Chemin optionnel vers une image de plante
    
    Returns:
        Réponse finale de l'agent
    """
    # Enrichir la requête avec l'image si fournie
    if image_path and Path(image_path).exists():
        full_query = f"image:{image_path} description:{query}"
    else:
        full_query = query

    try:
        result = agent_executor.invoke({"input": full_query})
        return result.get("output", "Je n'ai pas pu générer une réponse. Veuillez réessayer.")
    except Exception as e:
        return f"Une erreur s'est produite : {str(e)}\n\nVeuillez reformuler votre question ou réessayer."


# ─── Mode ligne de commande pour tests ───────────────────────────────────────

if __name__ == "__main__":
    print("=" * 60)
    print("PlantGuard AI - Mode Test CLI")
    print("=" * 60)
    print("Initialisation de l'agent...")

    agent_executor, memory = create_plantguard_agent()
    print("Agent prêt ! Tapez 'quit' pour quitter.\n")

    while True:
        user_input = input("Vous : ").strip()
        if user_input.lower() in ["quit", "exit", "q"]:
            break
        if not user_input:
            continue

        print("\nPlantGuard AI réfléchit...\n")
        response = run_agent(agent_executor, user_input)
        print(f"\nPlantGuard AI :\n{response}\n")
        print("-" * 60)
