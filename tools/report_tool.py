"""
tools/report_tool.py
--------------------
Outil 3 : Générateur de fiche de traitement structurée.
Synthétise le diagnostic et les données RAG en un rapport complet et actionnable.
"""

import os
from groq import Groq
from langchain.tools import Tool


client = Groq(api_key=os.getenv("GROQ_API_KEY"))


REPORT_SYSTEM_PROMPT = """Tu es un expert agronome spécialisé en phytopathologie et protection des cultures.
Ta mission est de générer des fiches de traitement professionnelles, complètes et immédiatement utilisables par les agriculteurs.

La fiche doit être :
- Claire et structurée avec des sections bien définies
- Précise sur les dosages et les produits (noms commerciaux + matières actives)
- Pratique avec un calendrier d'application concret
- Sécurisée en mentionnant toutes les précautions
- Sourcer toutes les recommandations

Format de sortie OBLIGATOIRE (utilise exactement ces sections) :

## 🌿 FICHE DE TRAITEMENT PLANTGUARD

### 📋 DIAGNOSTIC
- **Maladie identifiée** : [nom commun] (*nom scientifique*)
- **Agent pathogène** : [champignon / bactérie / virus / oomycète]
- **Niveau de gravité** : [Faible / Moyen / Élevé / Critique]
- **Stade de progression** : [Débutant / Avancé / Sévère]
- **Confiance du diagnostic** : [X%]

### 🔬 SYMPTÔMES OBSERVÉS
[Description des symptômes correspondant au diagnostic]

### 💊 TRAITEMENTS RECOMMANDÉS

**Option 1 – Traitement chimique (efficacité maximale)**
| Produit | Matière active | Dose | Fréquence |
|---------|---------------|------|-----------|
| [nom] | [matière active] | [dose/ha ou /L] | [fréquence] |

**Option 2 – Traitement biologique (agriculture raisonnée)**
| Produit | Type | Dose | Fréquence |
|---------|------|------|-----------|
| [nom] | [type] | [dose] | [fréquence] |

### 📅 CALENDRIER D'APPLICATION
1. **Immédiatement** : [action urgente]
2. **J+7** : [action suivante]
3. **J+14** : [action suivante]

### ⚠️ PRÉCAUTIONS DE SÉCURITÉ
- 🧤 EPI requis : [gants / lunettes / masque / combinaison]
- ⏱️ Délai avant récolte (DAR) : [X jours]
- 🌡️ Conditions d'application : [températures, vent, heure]
- 🚫 Restrictions : [à ne pas faire]

### 📊 IMPACT ESTIMÉ SUR LE RENDEMENT
- Sans traitement : [perte estimée %]
- Avec traitement précoce : [perte estimée %]

### 💡 CONSEILS PRÉVENTIFS POUR LA PROCHAINE SAISON
[2-3 conseils concrets pour éviter la récidive]

### 📚 SOURCES
[Liste des sources utilisées]

---
*Fiche générée par PlantGuard AI – Toujours consulter un technicien agricole agréé avant application.*
"""


def generate_treatment_report(diagnosis: str, rag_context: str = "", plant_info: str = "") -> str:

    user_content = f"""Génère une fiche de traitement complète basée sur ces informations :

=== DIAGNOSTIC ===
{diagnosis}

=== INFORMATIONS DE LA BASE DE CONNAISSANCES ===
{rag_context if rag_context else "Utilise tes connaissances générales en phytopathologie."}

=== INFORMATIONS COMPLÉMENTAIRES ===
{plant_info if plant_info else "Aucune information complémentaire fournie."}

Génère une fiche de traitement professionnelle et complète en suivant exactement le format demandé.
Inclus des dosages précis, un calendrier concret et toutes les précautions de sécurité.
"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": REPORT_SYSTEM_PROMPT},
            {"role": "user", "content": user_content},
        ],
        temperature=0.3,
        max_tokens=2000,
    )

    return response.choices[0].message.content


def report_tool_func(input_text: str) -> str:

    return generate_treatment_report(
        diagnosis=input_text,
        rag_context="",
        plant_info=""
    )


report_tool = Tool(
    name="GenerateurFicheTraitement",
    func=report_tool_func,
    description=(
        "Utilise cet outil EN DERNIER pour générer une fiche de traitement complète et structurée "
        "après avoir obtenu le diagnostic et les informations de traitement. "
        "Output : fiche de traitement professionnelle avec produits, dosages, calendrier et précautions."
    ),
)


if __name__ == "__main__":
    print("Test Report Tool...")
    test_diagnosis = "Mildiou de la tomate (Phytophthora infestans)"
    result = generate_treatment_report(test_diagnosis)
    print(result[:1000])