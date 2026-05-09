"""
utils/rag_builder.py
--------------------
Construit et gère la base vectorielle FAISS pour PlantGuard AI.
Utilise sentence-transformers pour les embeddings et LangChain pour le pipeline RAG.
"""

import os
import pickle
from pathlib import Path

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import TextLoader, PyPDFLoader
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings


# Chemin de sauvegarde de la base vectorielle
VECTORSTORE_PATH = Path(__file__).parent.parent / "data" / "vectorstore"
DATA_DIR = Path(__file__).parent.parent / "data"

# Modèle d'embedding multilingue (fonctionne en français et en arabe)
EMBEDDING_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


def get_embeddings():
    """Initialise le modèle d'embedding (téléchargé une seule fois)."""
    return HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
    )


def load_documents():
    """
    Charge tous les documents du dossier /data.
    Supporte les fichiers .txt et .pdf.
    """
    documents = []

    for file_path in DATA_DIR.iterdir():
        if file_path.suffix == ".txt" and file_path.name != ".gitkeep":
            print(f"  Chargement TXT : {file_path.name}")
            loader = TextLoader(str(file_path), encoding="utf-8")
            documents.extend(loader.load())

        elif file_path.suffix == ".pdf":
            print(f"  Chargement PDF : {file_path.name}")
            loader = PyPDFLoader(str(file_path))
            documents.extend(loader.load())

    print(f"  Total : {len(documents)} document(s) chargé(s)")
    return documents


def build_vectorstore(force_rebuild=False):
    """
    Construit la base vectorielle FAISS depuis les documents.
    Si la base existe déjà, la charge depuis le disque (sauf si force_rebuild=True).
    
    Returns:
        FAISS vectorstore prêt à l'emploi
    """
    # Vérifier si la base existe déjà
    if VECTORSTORE_PATH.exists() and not force_rebuild:
        print("Base vectorielle existante trouvée. Chargement...")
        embeddings = get_embeddings()
        vectorstore = FAISS.load_local(
            str(VECTORSTORE_PATH),
            embeddings,
            allow_dangerous_deserialization=True
        )
        print("Base vectorielle chargée avec succès.")
        return vectorstore

    # Construire depuis zéro
    print("Construction de la base vectorielle...")
    print("Chargement des documents...")
    documents = load_documents()

    if not documents:
        raise ValueError(
            "Aucun document trouvé dans le dossier /data. "
            "Ajoutez des fichiers .txt ou .pdf de fiches maladies."
        )

    # Découpage en chunks avec overlap pour garder le contexte
    print("Découpage en chunks...")
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,       # ~800 caractères par chunk
        chunk_overlap=150,    # 150 caractères de chevauchement
        separators=["\n\n", "\n", ".", " "],
    )
    chunks = splitter.split_documents(documents)
    print(f"  {len(chunks)} chunks créés")

    # Génération des embeddings et indexation FAISS
    print("Génération des embeddings (peut prendre 1-2 minutes la première fois)...")
    embeddings = get_embeddings()
    vectorstore = FAISS.from_documents(chunks, embeddings)

    # Sauvegarde sur disque
    VECTORSTORE_PATH.mkdir(parents=True, exist_ok=True)
    vectorstore.save_local(str(VECTORSTORE_PATH))
    print(f"Base vectorielle sauvegardée dans : {VECTORSTORE_PATH}")

    return vectorstore


def get_retriever(k=4):
    """
    Retourne un retriever configuré pour récupérer les k chunks les plus pertinents.
    
    Args:
        k: Nombre de documents à récupérer (défaut: 4)
    
    Returns:
        LangChain retriever
    """
    vectorstore = build_vectorstore()
    return vectorstore.as_retriever(
        search_type="similarity",
        search_kwargs={"k": k}
    )


def search_knowledge_base(query: str, k: int = 4) -> str:
    """
    Recherche dans la base vectorielle et retourne les résultats formatés.
    
    Args:
        query: Question ou terme de recherche
        k: Nombre de résultats à retourner
    
    Returns:
        Texte formaté avec les résultats trouvés
    """
    retriever = get_retriever(k=k)
    docs = retriever.invoke(query)

    if not docs:
        return "Aucune information trouvée dans la base de connaissances pour cette requête."

    results = []
    for i, doc in enumerate(docs, 1):
        source = doc.metadata.get("source", "Base de connaissances PlantGuard")
        source_name = Path(source).name if source else "Base PlantGuard"
        results.append(f"[Source {i} - {source_name}]\n{doc.page_content}")

    return "\n\n---\n\n".join(results)


if __name__ == "__main__":
    # Test rapide
    print("Test de la base vectorielle...")
    result = search_knowledge_base("taches brunes sur les feuilles de tomate")
    print("\nRésultat de recherche :")
    print(result[:500] + "...")
