"""
tools/rag_tool.py
-----------------
Outil 2 : Recherche RAG dans la base de connaissances phytosanitaires.
Récupère les documents les plus pertinents pour une maladie ou requête donnée.
"""

import sys
from pathlib import Path

# Ajouter le répertoire parent au path pour les imports
sys.path.append(str(Path(__file__).parent.parent))

from langchain.tools import Tool
from utils.rag_builder import search_knowledge_base


def rag_search_func(query: str) -> str:
    """
    Recherche dans la base de connaissances phytosanitaires.
    
    Args:
        query: Terme de recherche (nom de maladie, symptôme, traitement...)
    
    Returns:
        Documents pertinents avec informations sur traitements, dosages, sources
    """
    if not query or len(query.strip()) < 3:
        return "Veuillez fournir un terme de recherche plus précis (ex: 'mildiou tomate traitement')."

    print(f"[RAG] Recherche dans la base de connaissances : '{query}'")
    results = search_knowledge_base(query, k=4)

    if not results:
        return (
            "Aucune information trouvée dans la base de connaissances pour cette requête. "
            "Essayez avec des termes différents ou vérifiez que des documents ont été indexés."
        )

    return f"Informations trouvées dans la base de connaissances phytosanitaires :\n\n{results}"


# Création du LangChain Tool
rag_tool = Tool(
    name="RecherchePhytosanitaire",
    func=rag_search_func,
    description=(
        "Utilise cet outil pour rechercher des informations dans la base de connaissances "
        "phytosanitaires sur les maladies des plantes, traitements, dosages et conseils. "
        "Input : nom de la maladie, symptôme ou sujet de recherche "
        "(ex: 'mildiou tomate', 'traitement oïdium vigne', 'fusariose blé'). "
        "Output : fiches techniques avec traitements recommandés, dosages, calendriers et sources."
    ),
)


if __name__ == "__main__":
    print("Test RAG Tool...")
    result = rag_search_func("mildiou tomate traitement")
    print(result[:800])
    print("...")
