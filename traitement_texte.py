import os
from openai import OpenAI
import pdfplumber


def extract_text_from_pdf(pdf_path):
    """Extrait l'ensemble du texte d'un fichier PDF."""
    if not os.path.exists(pdf_path):
        print(f"[Erreur] Le fichier est introuvable : {pdf_path}")
        return None

    text_content = []
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text_content.append(page_text)

        full_text = "\n".join(text_content).strip()
        return full_text if full_text else None

    except Exception as e:
        print(f"[Erreur] Impossible de lire le PDF : {e}")
        return None


def filter_text_after_objet(text):
    """Conserve uniquement le texte situé après la ligne contenant 'objet'."""
    lines = text.split("\n")

    for index, line in enumerate(lines):
        if "objet" in line.lower():
            filtered_text = "\n".join(lines[index + 1 :]).strip()
            return filtered_text if filtered_text else None

    print("[Avertissement] Le mot 'objet' n'a pas été trouvé dans le texte.")
    return text


def summarize_with_lm_studio(text_to_summarize):
    """Envoie le texte au LLM local de LM Studio pour générer un résumé."""
    client = OpenAI(base_url="http://localhost:1234/v1", api_key="lm-studio")
#
    try:
        print("Génération du résumé en cours via LM Studio...")

        response = client.chat.completions.create(
            model="meta-llama-3.1-8b-instruct",
            messages=[
                {
                    "role": "system",
                    "content": "Tu es un assistant expert en synthèse de documents. Rédige un résumé clair, structuré et concis du texte fourni en maximum 3 phrases.",
                },
                {
                    "role": "user",
                    "content": f"Voici le texte à résumer :\n\n{text_to_summarize}",
                },
            ],
            temperature=0.3,
        )

        return response.choices[0].message.content

    except Exception as e:
        print(f"[Erreur] Échec de la communication avec LM Studio : {e}")
        return None


def generer_resume_pdf(pdf_path):
    """Fonction principale appelée par d'autres modules pour résumer un PDF."""
    texte_document = extract_text_from_pdf(pdf_path)
    if not texte_document:
        return None

    texte_filtre = filter_text_after_objet(texte_document)
    if not texte_filtre:
        return None

    return summarize_with_lm_studio(texte_filtre)
