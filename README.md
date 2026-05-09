# 🌿 PlantGuard AI

**Agent Intelligent de Détection et Traitement des Maladies des Plantes**

> Projet universitaire – Option 3 : Agent IA (/20) | Année 2025-2026

---

## 📋 Description

PlantGuard AI est un agent IA autonome qui assiste les agriculteurs, agronomes et étudiants en agronomie dans le diagnostic et traitement des maladies des plantes.

L'utilisateur décrit les symptômes ou uploade une photo → l'agent raisonne en plusieurs étapes → produit un diagnostic et une fiche de traitement complète.

---

## 🏗️ Architecture

```
plantguard/
├── app.py                    # Interface Gradio (UI)
├── agent.py                  # Agent ReAct LangChain (orchestrateur)
├── build_rag.py              # Script de construction de la base vectorielle
├── requirements.txt          # Dépendances Python
├── .env.example              # Template variables d'environnement
├── tools/
│   ├── vision_tool.py        # Outil 1 : Analyse visuelle GPT-4o
│   ├── rag_tool.py           # Outil 2 : Recherche RAG FAISS
│   └── report_tool.py        # Outil 3 : Générateur de fiche
├── utils/
│   └── rag_builder.py        # Pipeline RAG (embeddings + FAISS)
└── data/
    ├── maladies_plantes.txt  # Base de connaissances initiale
    └── vectorstore/          # Base FAISS (généré automatiquement)
```

### Flux de traitement

```
Utilisateur (symptômes / image)
         ↓
   [Agent ReAct]  ← GPT-4o + LangChain
         ↓
   ┌─────────────────────────────┐
   │ Tool 1: Vision AI           │ → Diagnostic + confiance
   │ Tool 2: RAG Search          │ → Documents pertinents
   │ Tool 3: Report Generator    │ → Fiche de traitement
   └─────────────────────────────┘
         ↓
   Réponse finale à l'utilisateur
```

---

## 🚀 Installation et Lancement

### 1. Prérequis

- Python 3.10 ou 3.11
- Compte OpenAI avec clé API
- Git

### 2. Cloner le projet

```bash
git clone https://github.com/votre-username/plantguard-ai.git
cd plantguard-ai
```

### 3. Créer l'environnement virtuel

```bash
python -m venv venv
# Sur Windows :
venv\Scripts\activate
# Sur Mac/Linux :
source venv/bin/activate
```

### 4. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 5. Configurer la clé API

```bash
cp .env.example .env
# Ouvrir .env et remplacer sk-xxx par votre vraie clé OpenAI
```

### 6. Construire la base vectorielle (UNE SEULE FOIS)

```bash
python build_rag.py --test
```

### 7. Lancer l'application

```bash
python app.py
```

Ouvrir dans le navigateur : **http://localhost:7860**

---

## 🛠️ Technologies Utilisées

| Composant | Technologie | Justification |
|-----------|------------|---------------|
| LLM | GPT-4o (OpenAI) | Meilleure compréhension + Vision |
| Framework Agent | LangChain ReAct | Gestion native outils + mémoire |
| Base vectorielle | FAISS | Rapide, open-source, local |
| Embeddings | sentence-transformers (multilingual) | Haute qualité, fonctionne en FR |
| Chunking | RecursiveCharacterTextSplitter | Overlap intelligent |
| Interface | Gradio 4.x | Rapide, compatible HuggingFace |

---

## 🔧 Les 3 Outils de l'Agent

### Outil 1 – Analyse Visuelle (`vision_tool.py`)
- Accepte image ou description textuelle
- Appelle GPT-4o Vision pour identifier la maladie
- Retourne : nom maladie, symptômes, niveau de confiance, diagnostics différentiels

### Outil 2 – Recherche RAG (`rag_tool.py`)
- Recherche dans FAISS par similarité cosinus
- Récupère les K documents les plus pertinents
- Retourne : fiches techniques avec traitements et dosages

### Outil 3 – Générateur de Fiche (`report_tool.py`)
- Synthétise diagnostic + documents RAG
- Génère un rapport structuré en Markdown
- Contient : produits, dosages, calendrier, précautions, sources

---

## 📊 Évaluation – Critères couverts

| Critère | /20 | Comment |
|---------|-----|---------|
| Implémentation technique | 4 | 3 outils, ReAct, FAISS, GPT-4o |
| Architecture | 4 | 4 couches, séparation claire |
| Qualité des réponses | 3.5 | Fiches structurées, sources citées |
| Analyse critique | 3.5 | Gestion erreurs, limites documentées |
| Interface Gradio | 2 | Chat, upload, exemples, thème |
| Documentation | 2 | README, commentaires, architecture |
| Présentation | 0.5 | — |
| Innovation | 0.5 | Diagnostic visuel + RAG agricole |

---

## ⚠️ Limites et Améliorations Possibles

**Limites actuelles :**
- Dépendance à une clé API OpenAI payante
- La base de connaissances initiale est limitée (5 maladies)
- Pas de génération de PDF (bonus non implémenté)

**Améliorations futures :**
- Enrichir la base avec l'intégralité de la base EPPO
- Ajouter un modèle CNN local (PlantVillage) pour réduire les coûts API
- Intégrer Tavily Search pour les données météo en temps réel
- Génération de fiches PDF téléchargeables
- Support arabe pour les agriculteurs maghrébins

---

## 👥 Équipe

- Chorfi Wiem
- Harbaoui Ghofrane
- Said Khadija

---

## 📚 Sources et Bibliographie

- LangChain Documentation : https://docs.langchain.com
- FAISS Documentation : https://github.com/facebookresearch/faiss
- Gradio Documentation : https://gradio.app/docs
- OpenAI GPT-4o Vision : https://platform.openai.com/docs/guides/vision
- INRAE – Phytopathologie : https://www.inrae.fr
- EPPO Global Database : https://gd.eppo.int
- PlantVillage Dataset : https://plantvillage.psu.edu

---

*PlantGuard AI – Projet IA Générative 2025-2026*
