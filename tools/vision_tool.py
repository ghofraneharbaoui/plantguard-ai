"""
tools/vision_tool.py
--------------------
Outil Vision Gemini pour diagnostic des maladies des plantes.
"""

from pathlib import Path
from dotenv import load_dotenv
import os

import google.generativeai as genai
from PIL import Image

from langchain.tools import Tool

# Charger .env
load_dotenv()

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel("gemini-2.0-flash")

# Prompt système
VISION_SYSTEM_PROMPT = """
Tu es un expert phytopathologiste avec 20 ans d'expérience en diagnostic de maladies des plantes.

Quand tu reçois une image ou description, tu dois :
1. Identifier la maladie la plus probable
2. Décrire les symptômes visibles
3. Donner un niveau de confiance
4. Donner les traitements recommandés
5. Proposer des actions immédiates

Réponds toujours en français.
"""


def analyze_plant_image(image_path: str = None, description: str = None) -> str:
    """
    Analyse une image ou une description avec Gemini Vision.
    """

    try:

        # Cas image
        if image_path and Path(image_path).exists():

            image = Image.open(image_path)

            prompt = VISION_SYSTEM_PROMPT

            if description:
                prompt += f"\n\nInformations supplémentaires : {description}"

            response = model.generate_content(
                [prompt, image]
            )

            return response.text

        # Cas texte seulement
        elif description:

            prompt = f"""
            {VISION_SYSTEM_PROMPT}

            Symptômes observés :
            {description}
            """

            response = model.generate_content(prompt)

            return response.text

        else:
            return "Erreur : Fournissez une image ou une description."

    except Exception as e:
        return f"Erreur Gemini Vision : {str(e)}"


def vision_tool_func(input_text: str) -> str:
    """
    Parse :
    image:/chemin/image.jpg description:texte
    """

    image_path = None
    description = input_text

    if "image:" in input_text:

        parts = input_text.split("description:", 1)

        image_part = parts[0].replace("image:", "").strip()

        description = parts[1].strip() if len(parts) > 1 else ""

        if Path(image_part).exists():
            image_path = image_part

    return analyze_plant_image(
        image_path=image_path,
        description=description
    )


# Tool LangChain
vision_tool = Tool(
    name="AnalyseVisuelleDesPlantes",
    func=vision_tool_func,
    description=(
        "Analyse des images de plantes ou descriptions de symptômes "
        "pour identifier les maladies végétales."
    ),
)


if __name__ == "__main__":

    test_description = (
        "Mes tomates ont des taches brunes "
        "avec duvet blanc sous les feuilles."
    )

    result = vision_tool_func(test_description)

    print(result)