import os
import re
import pdfplumber


def extract_info(final_pdf_path, label=None):
    """Extrait les métadonnées d'un fichier PDF et segmente les mots-clés

    spécifiques. Renvoie "nul" pour les champs manquants.
    """
    if not os.path.exists(final_pdf_path):
        print(f"[Erreur] Le fichier est introuvable : {final_pdf_path}")
        return None

    try:
        with pdfplumber.open(final_pdf_path) as pdf:
            meta = pdf.metadata

            print("\n" + "=" * 50)
            print(f" MÉTADONNÉES DU PDF : {os.path.basename(final_pdf_path)}")

            raw_keywords = meta.get("Keywords", "")
            cleaned_keywords = ""

            if raw_keywords:
                cleaned_keywords = (
                    str(raw_keywords)
                    .replace("\r", "")
                    .replace("\n", "")
                    .strip()
                )

            print("-" * 50)

            # Initialisation des variables avec la valeur par défaut "nul"
            nom = role = sujet = dossier = support = "nul"

            if cleaned_keywords:
                print(" MOTS-CLÉS TROUVÉS :")
                safe_display = cleaned_keywords.encode(
                    "utf-8", errors="ignore"
                ).decode("utf-8")
                print(f" -> {safe_display}")
# a corriger
                def get_field(field_name):
                    pattern = rf"{field_name}\s*[:=]\s*([^,;\s]+|\"[^\"]+\")"
                    match = re.search(pattern, cleaned_keywords, re.IGNORECASE)
                    if match:
                        val = match.group(1).strip('"').strip()
                        # Si la valeur trouvée est vide, on garde "nul"
                        return val if val else "nul"
                    return "nul"

                # Extraction individuelle
                nom = get_field("nom")
                role = get_field("role")
                sujet = get_field("sujet")
                dossier = get_field("dossier")
                support = get_field("support")


                print(nom, role, sujet, dossier, support)

            else:
                print(" [Attention] Aucun mot-clé trouvé dans ce PDF.")
            print("=" * 50 + "\n")

            return {
                "nom": nom,
                "role": role,
                "sujet": sujet,
                "dossier": dossier,
                "support": support,
                "pages": len(pdf.pages),
            }

    except Exception as e:
        print(
            f"Une erreur est survenue lors de l'extraction sur {final_pdf_path} : {e}"
        )
        return None
