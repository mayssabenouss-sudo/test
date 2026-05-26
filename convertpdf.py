import os
import tempfile
from docx2pdf import convert
import pythoncom  # Nécessaire pour initialiser l'interface COM sous Windows

# Importations de vos modules
import classification
import traitement_texte  # <--- IMPORT DU NOUVEAU MODULE
import treat


def docx_to_pdf(uploaded_file, label):
    """Convertit DOCX en PDF en initialisant COM pour éviter les erreurs de threading,

    l'enregistre localement, génère son résumé et l'envoie aux classifications.
    """

    # 1. Création des chemins pour les fichiers temporaires
    with tempfile.NamedTemporaryFile(delete=False, suffix=".docx") as temp_docx:
        temp_docx.write(uploaded_file.getbuffer())
        temp_docx_path = temp_docx.name

    temp_pdf_path = temp_docx_path.replace(".docx", ".pdf")

    # Dossier de destination final
    save_directory = "fichiers_enregistres"
    if not os.path.exists(save_directory):
        os.makedirs(save_directory)

    final_pdf_path = os.path.join(save_directory, f"{label}.pdf")

    try:
        # --- Initialisation de l'interface COM ---
        pythoncom.CoInitialize()

        # 2. Conversion en PDF (Nécessite Microsoft Word installé)
        convert(temp_docx_path, temp_pdf_path)

        # 3. Sauvegarde physique du fichier sur le disque
        with open(temp_pdf_path, "rb") as pdf_file:
            pdf_bytes = pdf_file.read()

        with open(final_pdf_path, "wb") as f:
            f.write(pdf_bytes)

        # 4. Appel du module de résumé indépendant
        print(f"\n--- Analyse du texte pour {label}.pdf ---")
        resume = traitement_texte.generer_resume_pdf(final_pdf_path)

        if resume:
            print("\n" + "=" * 50)
            print(f" RÉSUMÉ DU DOCUMENT ({label}) :")
            print("=" * 50)
            print(resume)
            print("=" * 50 + "\n")
        else:
            print("[Avertissement] Impossible de générer le résumé.")

        # 5. Envoi aux modules de classification
        classification.process_pdf(final_pdf_path, label)
        treat.extract_info(final_pdf_path, label)

        return pdf_bytes

    except Exception as e:
        print(f"Erreur lors de la conversion ou de la classification : {e}")
        raise e

    finally:
        # Nettoyage des fichiers temporaires uniquement
        if os.path.exists(temp_docx_path):
            try:
                os.remove(temp_docx_path)
            except:
                pass
        if os.path.exists(temp_pdf_path):
            try:
                os.remove(temp_pdf_path)
            except:
                pass
