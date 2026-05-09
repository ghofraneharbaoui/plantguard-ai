"""
build_rag.py
------------
Script à exécuter UNE SEULE FOIS pour construire la base vectorielle FAISS.
Lance ce script avant de démarrer l'application.

Usage :
    python build_rag.py
    python build_rag.py --rebuild    (force la reconstruction)
"""

import sys
import argparse
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Ajouter le répertoire courant au path
sys.path.append(str(Path(__file__).parent))

from utils.rag_builder import build_vectorstore, search_knowledge_base


def main():
    parser = argparse.ArgumentParser(description="Construire la base vectorielle PlantGuard")
    parser.add_argument(
        "--rebuild",
        action="store_true",
        help="Force la reconstruction même si la base existe déjà",
    )
    parser.add_argument(
        "--test",
        action="store_true",
        help="Effectue un test de recherche après la construction",
    )
    args = parser.parse_args()

    print("=" * 60)
    print("PlantGuard AI – Construction de la base vectorielle")
    print("=" * 60)

    # Construction
    try:
        vectorstore = build_vectorstore(force_rebuild=args.rebuild)
        print("\n✅ Base vectorielle construite avec succès !")
    except Exception as e:
        print(f"\n❌ Erreur lors de la construction : {e}")
        sys.exit(1)

    # Test optionnel
    if args.test:
        print("\n" + "=" * 60)
        print("Test de la base vectorielle")
        print("=" * 60)

        test_queries = [
            "taches brunes feuilles tomate",
            "poudre blanche vigne oïdium traitement",
            "fusariose blé épis blancs",
            "bouillie bordelaise dosage",
        ]

        for query in test_queries:
            print(f"\n🔍 Requête : '{query}'")
            results = search_knowledge_base(query, k=2)
            # Afficher seulement les 200 premiers caractères
            preview = results[:300] + "..." if len(results) > 300 else results
            print(f"   Résultat : {preview}")

    print("\n" + "=" * 60)
    print("Vous pouvez maintenant lancer l'application avec : python app.py")
    print("=" * 60)


if __name__ == "__main__":
    main()
