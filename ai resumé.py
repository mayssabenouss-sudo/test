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

        # Jointure du texte de toutes les pages
        full_text = "\n".join(text_content).strip()
        return full_text if full_text else None

    except Exception as e:
        print(f"[Erreur] Impossible de lire le PDF : {e}")
        return None


def filter_text_after_objet(text):
    """Conserve uniquement le texte situé après la ligne contenant 'objet'."""
    lines = text.split("\n")

    for index, line in enumerate(lines):
        # Vérifie si le mot 'objet' est présent dans la ligne (insensible à la casse)
        if "objet" in line.lower():
            # Rejoint toutes les lignes situées STRICTEMENT après cette ligne
            filtered_text = "\n".join(lines[index + 1 :]).strip()
            return filtered_text if filtered_text else None

    print("[Avertissement] Le mot 'objet' n'a pas été trouvé dans le texte.")
    return text  # Retourne le texte entier si 'objet' est introuvable


def summarize_with_lm_studio(text_to_summarize):
    """Envoie le texte au LLM local de LM Studio pour générer un résumé."""
    # Configuration du client pour pointer vers le serveur local de LM Studio
    client = OpenAI(base_url="http://localhost:1234/v1", api_key="lm-studio")

    try:
        print("Génération du résumé en cours via LM Studio...")

        response = client.chat.completions.create(
            model="local-model",
            messages=[
                {
                    "role": "system",
                    "content": "Tu es un assistant expert en synthèse de documents. Rédige un résumé clair, structuré et concis du texte fourni.",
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


# ==========================================
# EXEMPLE D'UTILISATION
# ==========================================
if __name__ == "__main__":
    chemin_pdf = "mon_document.pdf"

    # 1. Extraction du texte
    texte_document = extract_text_from_pdf(chemin_pdf)

    if texte_document:
        print(
            f"Texte extrait avec succès ({len(texte_document)} caractères)."
        )

        # 2. Filtrage du texte (conserve uniquement l'après-"objet")
        texte_a_resumer = filter_text_after_objet(texte_document)

        if texte_a_resumer:
            # 3. Génération du résumé
            resume = summarize_with_lm_studio(texte_a_resumer)

            if resume:
                print("\n" + "=" * 50)
                print(" RÉSUMÉ DU DOCUMENT :")
                print("=" * 50)
                print(resume)
                print("=" * 50)
        else:
            print("Le texte après 'objet' est vide.")
    else:
        print("Impossible de procéder au résumé : aucun texte extrait.")
