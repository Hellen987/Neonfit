import streamlit as st
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="NeonFit | Academia", page_icon="⚡", layout="wide", initial_sidebar_state="collapsed")

VALOR_BASE = 120.00
PLANOS = {"Mensal": (1, 0.00), "Trimestral": (3, 0.10), "Anual": (12, 0.20)}

def aplicar_tema():
    st.markdown("""<style>
    .stApp { background: linear-gradient(135deg, #2E0854 0%, #1B0638 50%, #110324 100%) !important; color: #FFFFFF; }
    [data-testid="stSidebar"] { background-color: #170430 !important; border-right: 2px solid #B026FF; }
    h1 { color: #FFFFFF !important; text-shadow: 0 0 12px #FF007F, 0 0 25px #B026FF; }
    h2, h3 { color: #F3E5F5 !important; text-shadow: 0 0 8px #B026FF; }
    .stTabs [data-baseweb="tab-list"] { gap: 10px; background-color: #210742; padding: 10px; border-radius: 14px; border: 1px solid #B026FF; }
    .stTabs [data-baseweb="tab"] { background-color: #2D0B59; color: #E0B0FF; border-radius: 10px; padding: 10px 20px; font-weight: bold; }
    .stTabs [aria-selected="true"] { background: linear-gradient(90deg, #9D00FF, #FF007F) !important; color: #FFFFFF !important; box-shadow: 0 0 18px rgba(255, 0, 127, 0.8); }
    [data-testid="stMetric"] { background-color: #230847; border: 1px solid #B026FF; border-left: 5px solid #FF007F; padding: 15px; border-radius: 12px; }
    [data-testid="stMetricLabel"] { color: #E0B0FF !important; }
    [data-testid="stMetricValue"] { color: #FFFFFF !important; }
    .stButton > button { background: linear-gradient(90deg, #9D00FF, #FF007F); color: #FFFFFF !important; border: none; border-radius: 8px; font-weight: bold; width: 100%; }
    [data-testid="stForm"] { background-color: #210742; border: 1px solid #FF007F; border-radius: 15px; padding: 20px; }
    .card-neon { background-color: #230847; border: 1px solid #FF007F; border-radius: 12px; padding: 15px; margin: 10px 0; }
    </style>""", unsafe_allow_html=True)

def calcular_imc(peso: float, altura: float) -> tuple[float, str]:
    imc = peso / (altura ** 2)
    saude = "Abaixo do peso" if imc < 18.5 else "Peso normal" if imc < 25 else "Sobrepeso" if imc < 30 else "Obesidade"
    return round(imc, 2), saude

def calcular_plano(plano: str) -> tuple[int, float, float]:
    meses, desc = PLANOS[plano]
    mensal = round(VALOR_BASE * (1 - desc), 2)
    return int(desc * 100), mensal, round(mensal * meses, 2)

def novo_aluno(nome: str, idade: int, peso: float, altura: float, plano: str, status: str) -> dict:
    imc, saude = calcular_imc(peso, altura)
    desc, mensal, total = calcular_plano(plano)
    return {"Nome": nome.strip(), "Idade": idade, "Peso (kg)": peso, "Altura (m)": altura, "Plano": plano,
            "Status Financeiro": status, "IMC": imc, "Saúde": saude, "Desconto": f"{desc}%", "Mensalidade (R$)": mensal, "Total (R$)": total}

def iniciar_dados():
    if "alunos" not in st.session_state:
        st.session_state.alunos = [
            novo_aluno("Henrique Almeida", 28, 82.0, 1.78, "Anual", "Em dia"),
            novo_aluno("Mariana Costa Oliveira", 24, 60.5, 1.65, "Trimestral", "Em dia"),
            novo_aluno("Henrique Souza", 35, 98.0, 1.75, "Mensal", "Pendente"),
            novo_aluno("Fernanda Lima Souza", 31, 54.0, 1.68, "Anual", "Em dia"),
        ]
    if "checkins" not in st.session_state:
        st.session_state.checkins = [
            {"Aluno": "Henrique Almeida", "Plano": "Anual", "Horário": "07:15:22", "Status": "✅ Liberado"},
            {"Aluno": "Mariana Costa Oliveira", "Plano": "Trimestral", "Horário": "08:40:10", "Status": "✅ Liberado"},
        ]

def main():
    aplicar_tema()
    iniciar_dados()

    with st.sidebar:
        st.markdown("<h1 style='text-align:center;'>⚡ NEONFIT</h1>", unsafe_allow_html=True)
        st.info("Planos (Base R$ 120/mês):\n- Mensal: 0% OFF\n- Trimestral: 10% OFF\n- Anual: 20% OFF")

    st.title("⚡ NEONFIT — Painel de Acesso Diário")
    aba1, aba2, aba3, aba4 = st.tabs(["🚪 Catraca & Check-in", "📝 Cadastro & Simulador", "📊 Relatórios Gerenciais", "👥 Base de Alunos"])

    with aba1:
        df = pd.DataFrame(st.session_state.alunos)
        c1, c2, c3 = st.columns(3)
        c1.metric("Check-ins Hoje", f"{sum(1 for c in st.session_state.checkins if '✅' in c['Status'])} acessos")
        c2.metric("Alunos Em Dia", f"{len(df[df['Status Financeiro'] == 'Em dia'])} ativos")
        c3.metric("Bloqueados (Pendência)", f"{len(df[df['Status Financeiro'] == 'Pendente'])} alunos")
        st.divider()
        col1, col2 = st.columns([1, 1.3])
        with col1:
            st.subheader("📲 Registrar Check-in")
            sel = st.selectbox("Selecione o aluno:", [a["Nome"] for a in st.session_state.alunos])
            al = next(a for a in st.session_state.alunos if a["Nome"] == sel)
            st.markdown(f"<div class='card-neon'><b>Plano:</b> {al['Plano']} ({al['Desconto']} OFF)<br><b>IMC:</b> {al['IMC']} ({al['Saúde']})<br><b>Financeiro:</b> {al['Status Financeiro']}</div>", unsafe_allow_html=True)
            if st.button("⚡ VALIDAR ENTRADA"):
                hora = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
                if al["Status Financeiro"] == "Pendente":
                    st.error(f"🚫 BLOQUEADO! {sel} possui pendência financeira.")
                    st.session_state.checkins.insert(0, {"Aluno": sel, "Plano": al["Plano"], "Horário": hora, "Status": "🚫 Bloqueado"})
                else:
                    st.success(f"✅ LIBERADO! Bom treino, {sel}!")
                    st.balloons()
                    st.session_state.checkins.insert(0, {"Aluno": sel, "Plano": al["Plano"], "Horário": hora, "Status": "✅ Liberado"})
        with col2:
            st.subheader("🕒 Histórico de Acessos")
            st.dataframe(pd.DataFrame(st.session_state.checkins), use_container_width=True, hide_index=True)

    with aba2:
        col_f, col_s = st.columns([1.2, 1])
        with col_f:
            st.subheader("📝 Matrícula de Novo Aluno")
            with st.form("cadastro", clear_on_submit=True):
                nome = st.text_input("Nome Completo *")
                c1, c2, c3 = st.columns(3)
                idade, peso, altura = c1.number_input("Idade", 12, 100, 25), c2.number_input("Peso (kg)", 30.0, 250.0, 75.0), c3.number_input("Altura (m)", 1.20, 2.30, 1.75)
                c4, c5 = st.columns(2)
                plano, fin = c4.selectbox("Plano", list(PLANOS.keys())), c5.selectbox("Status Financeiro", ["Em dia", "Pendente"])
                if st.form_submit_button("💾 CADASTRAR ALUNO"):
                    if nome.strip():
                        st.session_state.alunos.append(novo_aluno(nome, idade, peso, altura, plano, fin))
                        st.success(f"Aluno {nome} cadastrado com sucesso!")
                    else:
                        st.warning("Digite o nome do aluno.")
        with col_s:
            st.subheader("🧮 Simulador Automático")
            sp, sa = st.slider("Peso (kg)", 40.0, 160.0, 75.0), st.slider("Altura (m)", 1.40, 2.10, 1.75)
            splano = st.radio("Plano", list(PLANOS.keys()), horizontal=True)
            imc_s, saude_s = calcular_imc(sp, sa)
            desc_s, mensal_s, total_s = calcular_plano(splano)
            st.metric("IMC Calculado", f"{imc_s}", saude_s)
            st.metric(f"Mensalidade ({desc_s}% OFF)", f"R$ {mensal_s:.2f}", f"Total: R$ {total_s:.2f}")

    with aba3:
        st.subheader("📊 Relatórios & Projeção Financeira")
        df = pd.DataFrame(st.session_state.alunos)
        ativos, pendentes = df[df["Status Financeiro"] == "Em dia"], df[df["Status Financeiro"] == "Pendente"]
        inadimp = (len(pendentes) / len(df) * 100) if len(df) > 0 else 0.0
        m1, m2, m3 = st.columns(3)
        m1.metric("Alunos Ativos", f"{len(ativos)} de {len(df)}")
        m2.metric("Índice de Inadimplência", f"{inadimp:.1f}%", f"{len(pendentes)} pendente(s)", delta_color="inverse")
        m3.metric("Receita Mensal Projetada", f"R$ {ativos['Mensalidade (R$)'].sum():,.2f}")
        st.divider()
        g1, g2 = st.columns(2)
        with g1:
            st.subheader("Alunos por Plano")
            st.bar_chart(df["Plano"].value_counts(), color="#FF007F")
        with g2:
            st.subheader("Classificação de Saúde (IMC)")
            st.bar_chart(df["Saúde"].value_counts(), color="#B026FF")

    with aba4:
        st.subheader("👥 Base Completa de Alunos")
        st.dataframe(pd.DataFrame(st.session_state.alunos), use_container_width=True, hide_index=True)
        st.divider()
        st.subheader("💳 Alterar Status Financeiro")
        c1, c2 = st.columns(2)
        edit_nome = c1.selectbox("Aluno:", [a["Nome"] for a in st.session_state.alunos])
        edit_status = c2.selectbox("Novo Status:", ["Em dia", "Pendente"])
        if st.button("Salvar Alteração"):
            for a in st.session_state.alunos:
                if a["Nome"] == edit_nome:
                    a["Status Financeiro"] = edit_status
            st.success("Status atualizado!")
            st.rerun()

if __name__ == "__main__":
    main() ,0
