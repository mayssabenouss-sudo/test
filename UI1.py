import streamlit as st
# Importation des modules de traitement
import convertpdf  
import classification

st.set_page_config(page_title="Gestionnaire de Documents", layout="wide")

st.title("📂 Gestionnaire de Documents")
st.write("Déposez vos fichiers .docx pour classification automatique.")

# Configuration des 3 colonnes (volets)
col1, col2, col3 = st.columns(3)

zones = [
    {"label": " Reçu", "key": "recu", "col": col1},
    {"label": " Re", "key": "depense", "col": col2},
    {"label": " Ex", "key": "investi", "col": col3}
]

for zone in zones:
    with zone["col"]:
        st.subheader(zone["label"])
        file = st.file_uploader("Fichier .docx", type=["docx"], key=zone["key"], label_visibility="collapsed")

        if file:
            st.info(f"📍 Destination : {zone['label']}")

            with st.spinner("Traitement de votre document..."):
                try:
                    # Étape 1 : Envoi du .docx et du label au module convertpdf
                    # Ce module doit retourner le fichier PDF converti (en octets ou chemin)
                    st.text("⏳ Conversion du DOCX en PDF...")
                    pdf_file = convertpdf.docx_to_pdf(file, zone["label"])

                    # Étape 2 : Envoi du PDF généré vers le module classification
                    st.text("⏳ Classification du PDF...")
                    resultat = classification.process_pdf(pdf_file, zone["label"])

                    # Étape 3 : Affichage du résultat final
                    if resultat.get("status") == "Succès":
                        st.success(f"✅ Document {resultat['label']} traité")

                        st.markdown(f"""
                        **Résultats de l'extraction :**
                        - **Numéro :** `{resultat.get('numero', 'N/A')}`
                        - **Date :** `{resultat.get('date', 'N/A')}`
                        - **Label :** `{resultat.get('label', 'N/A')}`
                        - **Type :** `{resultat.get('type', 'N/A')}`
                        
                        """)
                    else:
                        st.error(f"❌ Erreur Classification : {resultat.get('message', 'Erreur inconnue')}")

                except Exception as e:
                    st.error(f"💥 Une erreur est survenue : {str(e)}")