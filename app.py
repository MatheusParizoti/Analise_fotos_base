import streamlit as st
def app():
    import streamlit as st
    import numpy as np
    from pymongo import MongoClient
    import gridfs
    from PIL import Image
    import io
    import time

    st.set_page_config(page_title="FaceFinder", layout="wide")
    st.title("🔍 Comparador de Imagens • MongoDB + Streamlit")

    # Conexão com MongoDB
    uri = "mongodb+srv://matheusparizoti00_db_user:ug0YwKJDFJRo4fiW@cluster0.klsoew0.mongodb.net/"
    client = MongoClient(uri)
    db = client["midias"]
    fs = gridfs.GridFS(db)

    # Carrega todas as imagens do GridFS
    arquivos = list(fs.find())
    if not arquivos:
        st.error("Nenhuma imagem encontrada no banco!")
        return

    st.info(f"📦 Total de imagens no banco: **{len(arquivos)}**")

    # ======== ESCOLHA DO MÉTODO DE ENVIO =========
    st.subheader("📸 Escolha como enviar sua foto")
    tab1, tab2 = st.tabs(["📷 Tirar foto com a câmera", "📁 Enviar arquivo"])

    img_user = None

    # --- Câmera ---
    with tab1:
        st.write("Tire uma foto usando a câmera do seu dispositivo.")
        cam = st.camera_input("Clique abaixo para tirar a foto")
        if cam is not None:
            img_user = Image.open(cam).convert("L")

    # --- Upload ---
    with tab2:
        st.write("Envie uma foto já salva no dispositivo.")
        up = st.file_uploader("Selecione uma imagem", type=['jpg', 'jpeg', 'png'])
        if up is not None:
            img_user = Image.open(up).convert("L")

    # Se nenhuma imagem selecionada → parar
    if img_user is None:
        st.stop()

    # Mostra a imagem enviada
    st.subheader("📸 Sua imagem:")
    st.image(img_user, width=300)
    arr_user = np.array(img_user)

    # ======== COMPARAÇÃO =========
    st.subheader("🔎 Comparando com a base...")

    diffs = []

    for arquivo in arquivos:
        dados = arquivo.read()
        img_db = Image.open(io.BytesIO(dados)).convert("L")
        img_db = img_db.resize(img_user.size)   # garante dimensões iguais
        arr_db = np.array(img_db)

        diff = np.sum(np.abs(arr_db - arr_user))
        diffs.append((arquivo.filename, img_db, diff))

    # Ordena por similaridade
    diffs.sort(key=lambda x: x[2])

    mais_parecida = diffs[0]
    menos_parecida = diffs[-1]

    # Exibe resultados lado a lado
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("🟢 Pessoa mais parecida:")
        st.image(mais_parecida[1], caption=mais_parecida[0])
        st.write(f"Distância: **{mais_parecida[2]:,.0f}**")

    with col2:
        st.subheader("🔴 Pessoa menos parecida:")
        st.image(menos_parecida[1], caption=menos_parecida[0])
        st.write(f"Distância: **{menos_parecida[2]:,.0f}**")

    # ======== BOTÃO PARA SALVAR NO BANCO =========
    st.subheader("📥 Deseja adicionar esta imagem ao banco de dados?")
    if st.button("Adicionar ao banco permanentemente"):
        # Obter binário da imagem dependendo de onde veio
        img_bytes = None
        if cam is not None:
            cam.seek(0)
            img_bytes = cam.read()
        elif up is not None:
            up.seek(0)
            img_bytes = up.read()

        if img_bytes:
            filename = f"uploaded_{int(time.time())}.jpg"
            fs.put(img_bytes, filename=filename)
            st.success(f"Imagem adicionada ao banco com sucesso como '{filename}'!")

app()