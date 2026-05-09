"""
app.py
------
Interface utilisateur Gradio pour PlantGuard AI.
Design thème vert agricole avec chat, upload d'image et historique.
"""

import os
import sys
import time
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

import gradio as gr
from agent import create_plantguard_agent, run_agent

# ─── Initialisation de l'agent ───────────────────────────────────────────────

print("Initialisation de PlantGuard AI...")
agent_executor, memory = create_plantguard_agent()
print("Agent PlantGuard AI prêt !")

# ─── CSS personnalisé ─────────────────────────────────────────────────────────

CUSTOM_CSS = """
/* ── Variables de couleur ── */
:root {
    --green-dark:   #1a3d1f;
    --green-mid:    #2d6a37;
    --green-light:  #4caf50;
    --green-pale:   #e8f5e9;
    --green-accent: #81c784;
    --earth:        #5d4037;
    --cream:        #fafdf7;
    --text-dark:    #1b2e1d;
    --text-mid:     #4a6741;
    --border:       #c8e6c9;
    --shadow:       rgba(26, 61, 31, 0.12);
}

/* ── Corps général ── */
body, .gradio-container {
    background: var(--cream) !important;
    font-family: 'Georgia', 'Cambria', serif !important;
}

/* ── Header principal ── */
#plantguard-header {
    background: linear-gradient(135deg, var(--green-dark) 0%, var(--green-mid) 60%, #3d8b40 100%);
    border-radius: 16px;
    padding: 28px 32px;
    margin-bottom: 20px;
    position: relative;
    overflow: hidden;
    box-shadow: 0 4px 20px var(--shadow);
}

#plantguard-header::before {
    content: "🌿";
    position: absolute;
    font-size: 120px;
    right: -10px;
    top: -20px;
    opacity: 0.12;
}

#plantguard-header h1 {
    color: white !important;
    font-size: 2rem !important;
    font-weight: 700 !important;
    margin: 0 0 6px 0 !important;
    text-shadow: 0 2px 4px rgba(0,0,0,0.3);
}

#plantguard-header p {
    color: var(--green-accent) !important;
    font-size: 1rem !important;
    margin: 0 !important;
}

/* ── Chatbot ── */
#chatbot-box {
    border: 1.5px solid var(--border) !important;
    border-radius: 14px !important;
    background: white !important;
    box-shadow: 0 2px 12px var(--shadow) !important;
}

.message.bot {
    background: var(--green-pale) !important;
    border-left: 4px solid var(--green-light) !important;
    border-radius: 0 12px 12px 0 !important;
}

.message.user {
    background: var(--green-dark) !important;
    color: white !important;
    border-radius: 12px 0 0 12px !important;
}

/* ── Zone de saisie ── */
#input-row textarea {
    border: 1.5px solid var(--border) !important;
    border-radius: 10px !important;
    background: white !important;
    font-family: 'Georgia', serif !important;
    font-size: 0.95rem !important;
    color: var(--text-dark) !important;
    padding: 12px !important;
}

#input-row textarea:focus {
    border-color: var(--green-light) !important;
    box-shadow: 0 0 0 3px rgba(76, 175, 80, 0.15) !important;
    outline: none !important;
}

/* ── Boutons ── */
#send-btn {
    background: var(--green-mid) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    font-size: 1rem !important;
    padding: 12px 24px !important;
    cursor: pointer !important;
    transition: background 0.2s !important;
    box-shadow: 0 2px 8px rgba(45, 106, 55, 0.3) !important;
}

#send-btn:hover {
    background: var(--green-dark) !important;
}

#clear-btn {
    background: white !important;
    color: var(--earth) !important;
    border: 1.5px solid #d7ccc8 !important;
    border-radius: 10px !important;
    font-weight: 500 !important;
    padding: 10px 18px !important;
    cursor: pointer !important;
    transition: all 0.2s !important;
}

#clear-btn:hover {
    background: #efebe9 !important;
}

/* ── Upload image ── */
#image-upload {
    border: 2px dashed var(--green-accent) !important;
    border-radius: 12px !important;
    background: var(--green-pale) !important;
}

/* ── Exemples ── */
.example-btn {
    background: white !important;
    border: 1.5px solid var(--border) !important;
    border-radius: 8px !important;
    color: var(--text-mid) !important;
    font-size: 0.85rem !important;
    padding: 8px 14px !important;
    cursor: pointer !important;
    text-align: left !important;
    transition: all 0.2s !important;
}

.example-btn:hover {
    background: var(--green-pale) !important;
    border-color: var(--green-light) !important;
    color: var(--green-dark) !important;
}

/* ── Section status ── */
#status-box {
    background: var(--green-pale) !important;
    border: 1px solid var(--border) !important;
    border-radius: 8px !important;
    padding: 10px 14px !important;
    font-size: 0.85rem !important;
    color: var(--text-mid) !important;
}

/* ── Accordéon instructions ── */
.accordion-header {
    background: var(--green-pale) !important;
    border: 1px solid var(--border) !important;
    color: var(--text-dark) !important;
}

/* ── Responsive ── */
@media (max-width: 768px) {
    #plantguard-header h1 { font-size: 1.5rem !important; }
}
"""

# ─── Questions d'exemple ─────────────────────────────────────────────────────

EXAMPLE_QUESTIONS = [
    "🍅 Mes tomates ont des taches brunes avec un duvet blanc dessous les feuilles",
    "🍇 Les feuilles de ma vigne sont couvertes d'une poudre blanche",
    "🌾 Mon blé présente des épis blanchis avec des sporodoches oranges",
    "🥔 Mes pommes de terre ont des taches avec des anneaux concentriques",
    "🍓 Mes fraises pourrissent avec un duvet gris, que faire ?",
    "🌿 Quelles précautions prendre pour appliquer un traitement cuivre ?",
    "💊 Quel est le traitement biologique contre le mildiou ?",
]

# ─── Logique du chatbot ───────────────────────────────────────────────────────

def chat_with_agent(message: str, history: list, image):
    """
    Fonction principale qui gère les interactions avec l'agent.
    
    Args:
        message: Message texte de l'utilisateur
        history: Historique de conversation Gradio [[user, bot], ...]
        image: Image uploadée (ou None)
    
    Returns:
        Réponse de l'agent
    """
    if not message.strip() and image is None:
        return "Veuillez décrire les symptômes observés ou uploader une photo de votre plante."

    # Sauvegarder l'image temporairement si fournie
    image_path = None
    if image is not None:
        import tempfile
        from PIL import Image as PILImage

        # Gradio retourne un numpy array ou PIL Image
        if hasattr(image, 'save'):
            tmp = tempfile.NamedTemporaryFile(suffix=".jpg", delete=False)
            image.save(tmp.name)
            image_path = tmp.name
        else:
            # numpy array
            import numpy as np
            pil_img = PILImage.fromarray(image.astype('uint8'))
            tmp = tempfile.NamedTemporaryFile(suffix=".jpg", delete=False)
            pil_img.save(tmp.name)
            image_path = tmp.name

    # Construire le contexte de l'image dans le message
    if image_path:
        full_message = f"image:{image_path} description:{message}" if message.strip() else f"image:{image_path} description:Analysez cette plante et identifiez la maladie"
    else:
        full_message = message

    # Appel à l'agent
    response = run_agent(agent_executor, full_message)

    # Nettoyage du fichier temporaire
    if image_path:
        try:
            os.unlink(image_path)
        except Exception:
            pass

    return response


def clear_conversation():
    """Réinitialise la conversation et la mémoire de l'agent."""
    memory.clear()
    return [], None, ""


def fill_example(example: str):
    """Remplit la zone de saisie avec un exemple."""
    # Enlever l'emoji du début
    clean = example.split(" ", 1)[1] if " " in example else example
    return clean


# ─── Interface Gradio ─────────────────────────────────────────────────────────

def build_interface():
    with gr.Blocks(
        css=CUSTOM_CSS,
        title="PlantGuard AI – Diagnostic des Maladies des Plantes",
        theme=gr.themes.Soft(
            primary_hue="green",
            secondary_hue="emerald",
            neutral_hue="slate",
        ),
    ) as demo:

        # ── Header ──
        gr.HTML("""
        <div id="plantguard-header">
            <h1>🌿 PlantGuard AI</h1>
            <p>Agent Intelligent de Détection et Traitement des Maladies des Plantes</p>
        </div>
        """)

        with gr.Row():
            # ── Colonne principale : Chat ──
            with gr.Column(scale=3):
                # Chatbot
                chatbot = gr.Chatbot(
                    value=[],
                    elem_id="chatbot-box",
                    label="Conversation",
                    height=480,
                    show_copy_button=True,
                    bubble_full_width=False,
                    render_markdown=True,
                    avatar_images=(
                        None,  # user
                        "https://em-content.zobj.net/source/twitter/376/seedling_1f331.png",  # bot
                    ),
                )

                # Zone de saisie + boutons
                with gr.Row(elem_id="input-row"):
                    msg_input = gr.Textbox(
                        placeholder="Décrivez les symptômes observés sur votre plante... (ex: feuilles jaunes avec taches brunes)",
                        label="",
                        lines=2,
                        max_lines=4,
                        scale=5,
                        show_label=False,
                    )

                with gr.Row():
                    send_btn = gr.Button(
                        "🔍 Analyser",
                        variant="primary",
                        elem_id="send-btn",
                        scale=2,
                    )
                    clear_btn = gr.Button(
                        "🗑️ Nouvelle conversation",
                        elem_id="clear-btn",
                        scale=1,
                    )

            # ── Colonne latérale : Options ──
            with gr.Column(scale=1):
                # Upload image
                image_input = gr.Image(
                    label="📷 Photo de la plante (optionnel)",
                    type="pil",
                    elem_id="image-upload",
                    height=180,
                    sources=["upload", "clipboard"],
                )

                # Exemples de questions
                gr.Markdown("### 💬 Exemples de questions")
                for example in EXAMPLE_QUESTIONS:
                    ex_btn = gr.Button(example, size="sm", elem_classes=["example-btn"])
                    ex_btn.click(
                        fn=fill_example,
                        inputs=[gr.State(example)],
                        outputs=[msg_input],
                    )

        # ── Instructions ──
        with gr.Accordion("ℹ️ Comment utiliser PlantGuard AI ?", open=False):
            gr.Markdown("""
**PlantGuard AI** est un agent intelligent qui analyse vos plantes en 3 étapes automatiques :

1. **🔍 Diagnostic** : Identifie la maladie à partir de vos descriptions ou photos
2. **📚 Recherche** : Consulte notre base de connaissances phytosanitaires
3. **📋 Rapport** : Génère une fiche de traitement complète avec produits, dosages et calendrier

**Conseils pour un meilleur diagnostic :**
- Décrivez précisément : couleur des taches, texture, localisation (feuilles/tige/fruit)
- Mentionnez la plante concernée (tomate, vigne, blé...)
- Indiquez les conditions météo récentes (pluie, humidité, chaleur)
- Uploadez une photo nette pour un diagnostic visuel

**⚠️ Disclaimer** : PlantGuard AI est un outil d'aide à la décision. Consultez toujours un technicien agricole agréé avant d'appliquer des traitements phytosanitaires.
            """)

        # ── Logique des événements ──

        def respond(message, history, image):
            if not message.strip() and image is None:
                return history, ""

            # Ajouter le message utilisateur à l'historique
            history = history + [[message, None]]
            yield history, ""

            # Obtenir la réponse de l'agent
            bot_response = chat_with_agent(message, history, image)

            # Ajouter la réponse au dernier élement
            history[-1][1] = bot_response
            yield history, ""

        # Envoi avec le bouton
        send_btn.click(
            fn=respond,
            inputs=[msg_input, chatbot, image_input],
            outputs=[chatbot, msg_input],
        )

        # Envoi avec Entrée
        msg_input.submit(
            fn=respond,
            inputs=[msg_input, chatbot, image_input],
            outputs=[chatbot, msg_input],
        )

        # Bouton clear
        clear_btn.click(
            fn=clear_conversation,
            outputs=[chatbot, image_input, msg_input],
        )

    return demo


# ─── Point d'entrée ───────────────────────────────────────────────────────────

if __name__ == "__main__":
    demo = build_interface()
    demo.launch(
        server_name="127.0.0.1",
        server_port=7860,
        share=True,   # Mettre True pour un lien public temporaire
        
    )
