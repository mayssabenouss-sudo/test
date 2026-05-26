import pdfplumber
import re
import io
from collections import defaultdict


def get_position_a(pdf_file_to_open):
    """
    Cherche un 'A' isolé (seul sur sa ligne) dans le PDF
    et retourne sa position (gauche / milieu / droite)
    basée sur les coordonnées réelles dans la page.
    """
    with pdfplumber.open(pdf_file_to_open) as pdf:
        for page in pdf.pages:
            largeur_page = page.width

            # Regrouper les caractères par ligne (tolérance de 2pt)
            lignes = defaultdict(list)
            for char in page.chars:
                y_arrondi = round(char["y0"] / 2) * 2
                lignes[y_arrondi].append(char)

            # Chercher une ligne avec un seul caractère "A"
            for y, chars in sorted(lignes.items(), reverse=True):
                # Ignorer les espaces et caractères invisibles
                chars_visibles = [c for c in chars if c["text"].strip()]

                if len(chars_visibles) == 1 and chars_visibles[0]["text"] == "A":
                    c = chars_visibles[0]
                    x_centre = (c["x0"] + c["x1"]) / 2
                    ratio = x_centre / largeur_page

                    if ratio < 0.33:
                        return "à gauche"
                    elif ratio <= 0.66:
                        return "au milieu"
                    else:
                        return "à droite"

    return "Non trouvé"


def process_pdf(file, label):
    try:
        paragraphs = []

        if isinstance(file, (bytes, bytearray)):
            file_to_open = io.BytesIO(file)
        else:
            file_to_open = file

        # --- POSITION DU "A" via coordonnées réelles ---
        if isinstance(file_to_open, io.BytesIO):
            pos_a = get_position_a(io.BytesIO(file_to_open.getvalue()))
        else:
            pos_a = get_position_a(file_to_open)

        with pdfplumber.open(file_to_open) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    paragraphs.extend(text.split('\n'))

        full_text = "\n".join(paragraphs)

        doc_type = "nul"

        if pos_a == "au milieu":
            doc_type = "n"
        elif pos_a == "à droite":
            doc_type = "F"

        # --- 1. EXTRACTION DU NUMÉRO & DATE ---
        num_match = re.search(r"N.*?(\d[^\s]*)", full_text)
        numero = num_match.group(1) if num_match else "Non trouvé"

        date_match = re.search(r"(\d{2}\.\d{2}\.\d{4})", full_text)
        date_doc = date_match.group(1) if date_match else "Non trouvée"

        # --- 3. EXTRACTION DU TYPE via "objet" ---
        full_text_lower = full_text.lower()

        objet_index = -1
        ligne_objet = ""
        for i, ligne in enumerate(paragraphs):
            if "objet" in ligne.lower():
                objet_index = i
                ligne_objet = ligne.lower()
                break

        if objet_index != -1:
            pos_objet = full_text_lower.find("objet")

            pos_rr = full_text_lower.find("rr")
            pos_ni = full_text_lower.find("ni")

            rr_before_objet = pos_rr != -1 and pos_rr < pos_objet
            ni_before_objet = pos_ni != -1 and pos_ni < pos_objet

            if rr_before_objet:
                doc_type = "rr"
            elif ni_before_objet:
                doc_type = "ni"
            else:
                if "physique" in ligne_objet:
                    doc_type = "physique"
                elif "hebd" in ligne_objet:
                    doc_type = "hebd"
                elif "bq" in ligne_objet:
                    doc_type = "BQ"
                elif "bh" in ligne_objet:
                    doc_type = "BH"

        # --- NOUVEAU : DETECTION DE "Ref" ET "N\E" OU "V\E" SUR LA MÊME LIGNE ---
        for ligne in paragraphs:
            ligne_lower = ligne.lower()
            if "ref" in ligne_lower:
                if "n\\e" in ligne_lower or "n/e" in ligne_lower:
                    doc_type = "add"
                    break
                elif "v\\e" in ligne_lower or "v/e" in ligne_lower:
                    doc_type = "rep"
                    break

        file_name = getattr(file, 'name', 'Fichier_PDF') if not isinstance(file, bytes) else "Flux_Binaire"

        return {
            "status": "Succès",
            "label": label,
            "numero": numero,
            "date": date_doc,
            "type": doc_type,
            "position_A": pos_a,
            "fichier": file_name
        }

    except Exception as e:
        return {"status": "Erreur", "message": str(e)}
