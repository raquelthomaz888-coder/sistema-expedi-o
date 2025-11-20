import streamlit as st
import sqlite3
import pandas as pd
from io import BytesIO
import qrcode

# ---------------- CONFIGURAÇÃO GERAL ----------------
st.set_page_config(
    page_title="Sistema de Expedição - UNICA",
    page_icon="📦",
    layout="wide"
)

# ---------------- CONEXÃO BANCO DE DADOS ----------------
def conectar():
    return sqlite3.connect("expedicao.db", check_same_thread=False)

db = conectar()
cursor = db.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS produtos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT,
    peso TEXT,
    tipo TEXT,
    qr BLOB
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS pedidos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    cliente TEXT,
    produto TEXT,
    quantidade INT,
    status TEXT
)
""")

db.commit()

# ---------------- MENU LATERAL ----------------
st.sidebar.title("📦 Sistema de Expedição - UNICA")
menu = st.sidebar.radio("Navegação", [
    "Menu Principal",
    "Cadastrar Produto",
    "Cadastrar Pedido",
    "Conferência",
    "Relatórios"
])

# ---------------- MENU PRINCIPAL ----------------
if menu == "Menu Principal":
    st.title("📦 Sistema de Expedição - UNICA")
    st.markdown("""
        ### Bem-vinda, Raquel!  
        Esse é o sistema profissional de expedição desenvolvido especialmente para o seu projeto do SENAI.

        Use o menu lateral para acessar as funções.

        Sistema moderno, intuitivo e desenvolvido com Streamlit.
    """)

# ---------------- CADASTRO DE PRODUTO ----------------
elif menu == "Cadastrar Produto":
    st.title("📦 Cadastro de Produto")

    col1, col2 = st.columns(2)
    with col1:
        nome = st.text_input("Nome do produto")
        peso = st.text_input("Peso (kg)")
        tipo = st.text_input("Tipo do produto")

    if st.button("Salvar Produto", use_container_width=True):
        if nome:
            qr_data = nome.replace(" ", "_")
            img = qrcode.make(qr_data)
            buffer = BytesIO()
            img.save(buffer, format="PNG")
            qr_bytes = buffer.getvalue()

            cursor.execute(
                "INSERT INTO produtos (nome, peso, tipo, qr) VALUES (?, ?, ?, ?)",
                (nome, peso, tipo, qr_bytes)
            )
            db.commit()

            st.success("Produto cadastrado com sucesso!")
            st.image(img, width=200, caption="QR Code do produto")

        else:
            st.error("O nome do produto é obrigatório.")

# ---------------- CADASTRO DE PEDIDO ----------------
elif menu == "Cadastrar Pedido":
    st.title("📝 Cadastro de Pedido")

    col1, col2 = st.columns(2)

    with col1:
        cliente = st.text_input("Nome do cliente")
        produto = st.text_input("Produto")
        quantidade = st.number_input("Quantidade", min_value=1, step=1)

    if st.button("Salvar Pedido", use_container_width=True):
        if cliente and produto:
            cursor.execute("""
                INSERT INTO pedidos (cliente, produto, quantidade, status)
                VALUES (?, ?, ?, ?)
            """, (cliente, produto, quantidade, "Aguardando Conferência"))
            db.commit()

            st.success("Pedido cadastrado com sucesso!")
        else:
            st.error("Preencha todos os campos.")

# ---------------- CONFERÊNCIA ----------------
elif menu == "Conferência":
    st.title("🔍 Conferência por QR Code")

    st.markdown("""
        **Como funciona:**  
        - O leitor de QR code digita automaticamente o código no campo abaixo  
        - O sistema valida se o produto existe  
    """)

    codigo = st.text_input("Digite o código do QR (o leitor preenche isso automaticamente)")

    if st.button("Validar", use_container_width=True):
        cursor.execute("SELECT nome FROM produtos")
        produtos = cursor.fetchall()

        nomes_validos = [p[0].replace(" ", "_") for p in produtos]

        if codigo in nomes_validos:
            st.success("✔ Produto encontrado e conferido!")
        else:
            st.error("❌ Produto NÃO encontrado.")

# ---------------- RELATÓRIOS ----------------
elif menu == "Relatórios":
    st.title("📊 Relatórios do Sistema")

    st.subheader("📦 Produtos cadastrados")
    cursor.execute("SELECT nome, peso, tipo FROM produtos")
    dados_produtos = cursor.fetchall()
    df_produtos = pd.DataFrame(dados_produtos, columns=["Nome", "Peso", "Tipo"])
    st.dataframe(df_produtos, use_container_width=True)

    st.subheader("📝 Pedidos registrados")
    cursor.execute("SELECT cliente, produto, quantidade, status FROM pedidos")
    dados_pedidos = cursor.fetchall()
    df_pedidos = pd.DataFrame(dados_pedidos, columns=["Cliente", "Produto", "Quantidade", "Status"])
    st.dataframe(df_pedidos, use_container_width=True)
