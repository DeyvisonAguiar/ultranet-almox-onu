import streamlit as st
import pandas as pd
import requests
from datetime import date

# ===== CONFIGURAÇÕES SEGURAS (LÊ DOS SECRETS DO STREAMLIT CLOUD) =====
try:
    SENHA_ADMIN = st.secrets["SENHA_ADMIN"]
    URL_PLANILHA = st.secrets["URL_PLANILHA"]
except Exception:
    st.error("⚠️ Configure SENHA_ADMIN e URL_PLANILHA nos Secrets do Streamlit Cloud.")
    st.stop()
# ====================================================================

try:
    import cv2
    import numpy as np
    from pyzbar.pyzbar import decode
    TEM_LEITOR = True
except Exception:
    TEM_LEITOR = False

st.set_page_config(page_title="UltraNet • Gestão de ONU & Estoque", page_icon="🌐", layout="wide")

# ===== DESIGN SYSTEM CORPORATIVO (SAAS TELECOM • MOBILE-FIRST) =====
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@600;700;800&family=Inter:wght@400;500;600&display=swap');

  html, body, [class*="css"] {
      font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
  }

  h1, h2, h3, h4, .brand-name {
      font-family: 'Plus Jakarta Sans', sans-serif !important;
  }

  /* Oculta barra superior, menu e rodapé do Streamlit */
  #MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"], .viewerBadge_container__1QSob {
      display: none !important;
      visibility: hidden !important;
  }
  header[data-testid="stHeader"] {
      background-color: transparent !important;
      height: 0 !important;
  }

  /* Fundo principal */
  [data-testid="stAppViewContainer"], .main {
      background-color: #F1F5F9 !important;
      color: #0F172A !important;
  }

  .block-container {
      padding-top: 1rem !important;
      padding-bottom: 3rem !important;
      padding-left: 1rem !important;
      padding-right: 1rem !important;
      max-width: 1160px !important;
  }

  /* Cartões de superfície elevada */
  [data-testid="stVerticalBlockBorderWrapper"] {
      background-color: #FFFFFF !important;
      border: 1px solid #E2E8F0 !important;
      border-radius: 14px !important;
      box-shadow: 0 4px 16px -2px rgba(15, 23, 42, 0.05) !important;
      padding: 1.15rem !important;
  }

  /* HERO HEADER CORPORATIVO RESPONSIVO */
  .saas-hero {
      background: radial-gradient(circle at 90% 10%, #1E3A8A 0%, #0F2A44 58%, #091929 100%);
      padding: 20px 24px;
      border-radius: 16px;
      color: #FFFFFF;
      display: flex;
      align-items: center;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 14px;
      box-shadow: 0 10px 25px -5px rgba(15, 42, 68, 0.22);
      border: 1px solid rgba(255, 255, 255, 0.08);
      margin-bottom: 14px;
      position: relative;
      overflow: hidden;
  }

  .brand-lockup {
      display: flex;
      align-items: center;
      gap: 14px;
  }
  .brand-icon-wrap {
      width: 46px;
      height: 46px;
      min-width: 46px;
      border-radius: 12px;
      background: linear-gradient(135deg, rgba(56, 189, 248, 0.22) 0%, rgba(37, 99, 235, 0.28) 100%);
      border: 1px solid rgba(56, 189, 248, 0.35);
      display: flex;
      align-items: center;
      justify-content: center;
  }
  .brand-text-group {
      display: flex;
      flex-direction: column;
  }
  .brand-top-row {
      display: flex;
      align-items: center;
      flex-wrap: wrap;
      gap: 8px;
  }
  .brand-name {
      font-size: 24px;
      font-weight: 800;
      letter-spacing: -0.6px;
      color: #FFFFFF !important;
      margin: 0;
      line-height: 1.1;
      white-space: nowrap !important;
  }
  .brand-name span {
      color: #38BDF8 !important;
  }
  .module-tag {
      background: rgba(56, 189, 248, 0.16);
      color: #7DD3FC;
      border: 1px solid rgba(56, 189, 248, 0.3);
      font-size: 10.5px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.7px;
      padding: 3px 8px;
      border-radius: 6px;
      white-space: nowrap;
  }
  .brand-sub {
      margin: 5px 0 0 0;
      font-size: 12.5px;
      color: #CBD5E1;
      font-weight: 400;
      line-height: 1.35;
  }

  .status-cluster {
      display: flex;
      align-items: center;
      gap: 8px;
  }
  .status-pill {
      background: rgba(15, 23, 42, 0.55);
      border: 1px solid rgba(255, 255, 255, 0.12);
      padding: 6px 12px;
      border-radius: 999px;
      font-size: 12px;
      font-weight: 600;
      color: #E2E8F0;
      display: flex;
      align-items: center;
      gap: 7px;
      white-space: nowrap;
  }
  .live-dot {
      width: 8px;
      height: 8px;
      background-color: #10B981;
      border-radius: 50%;
      box-shadow: 0 0 8px #10B981;
  }

  /* Títulos de Seção internos */
  .section-head {
      border-bottom: 1px solid #F1F5F9;
      padding-bottom: 10px;
      margin-bottom: 14px;
  }
  .section-title {
      font-family: 'Plus Jakarta Sans', sans-serif;
      font-size: 17px;
      font-weight: 700;
      color: #0F2A44 !important;
      margin: 0;
  }
  .section-desc {
      font-size: 12.5px;
      color: #64748B !important;
      margin: 3px 0 0 0;
  }

  /* SELETOR DE PERFIL (SEGMENTED CONTROL COM ALTO CONTRASTE) */
  div[role="radiogroup"] {
      background-color: #E2E8F0 !important;
      padding: 4px !important;
      border-radius: 10px !important;
      display: flex !important;
      flex-direction: row !important;
      width: 100% !important;
      gap: 4px !important;
  }
  div[role="radiogroup"] label {
      flex: 1 !important;
      justify-content: center !important;
      text-align: center !important;
      background-color: transparent !important;
      padding: 8px 10px !important;
      border-radius: 8px !important;
      margin: 0 !important;
      cursor: pointer !important;
      transition: all 0.15s ease !important;
  }
  div[role="radiogroup"] label p {
      color: #475569 !important;
      font-weight: 600 !important;
      font-size: 13px !important;
      margin: 0 !important;
      white-space: nowrap !important;
  }
  div[role="radiogroup"] label[data-checked="true"],
  div[role="radiogroup"] label:has(input:checked) {
      background-color: #FFFFFF !important;
      box-shadow: 0 2px 5px rgba(15, 23, 42, 0.1) !important;
  }
  div[role="radiogroup"] label[data-checked="true"] p,
  div[role="radiogroup"] label:has(input:checked) p {
      color: #0F2A44 !important;
      font-weight: 700 !important;
  }
  div[role="radiogroup"] label > div:first-child {
      display: none !important;
      width: 0 !important;
      height: 0 !important;
  }

  /* KPI Cards Executivos */
  .kpi-box {
      background: #FFFFFF;
      border: 1px solid #E2E8F0;
      border-radius: 12px;
      padding: 14px 16px;
      box-shadow: 0 2px 8px rgba(15, 23, 42, 0.03);
      position: relative;
      overflow: hidden;
      margin-bottom: 8px;
  }
  .kpi-box::before {
      content: "";
      position: absolute;
      top: 0; left: 0; right: 0;
      height: 3px;
      background: #0F2A44;
  }
  .kpi-box.cyan::before { background: #0284C7; }
  .kpi-box.amber::before { background: #D97706; }
  .kpi-box.emerald::before { background: #059669; }
  .kpi-label {
      font-size: 10.5px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.6px;
      color: #64748B;
      margin: 0 0 5px 0;
  }
  .kpi-num {
      font-family: 'Plus Jakarta Sans', sans-serif;
      font-size: 26px;
      font-weight: 800;
      color: #0F172A;
      margin: 0;
      line-height: 1;
  }
  .kpi-sub {
      font-size: 11px;
      color: #64748B;
      margin: 5px 0 0 0;
  }

  /* Inputs e Selects com alto contraste */
  label[data-testid="stWidgetLabel"] p {
      color: #1E293B !important;
      font-weight: 600 !important;
      font-size: 13px !important;
  }
  .stTextInput input, .stSelectbox div[data-baseweb="select"] > div, .stMultiSelect div[data-baseweb="select"] > div, .stDateInput input, .stTextArea textarea {
      border-radius: 9px !important;
      border-color: #CBD5E1 !important;
      background-color: #F8FAFC !important;
      color: #0F172A !important;
      font-size: 14px !important;
  }
  .stTextInput input:focus, .stTextArea textarea:focus {
      border-color: #0284C7 !important;
      background-color: #FFFFFF !important;
      box-shadow: 0 0 0 3px rgba(2, 132, 199, 0.12) !important;
  }

  /* Botão Principal CTA */
  .stButton > button, .stFormSubmitButton > button {
      background: linear-gradient(135deg, #0F2A44 0%, #1E3A8A 100%) !important;
      color: #FFFFFF !important;
      border: none !important;
      border-radius: 10px !important;
      font-family: 'Plus Jakarta Sans', sans-serif !important;
      font-weight: 700 !important;
      font-size: 14px !important;
      height: 48px !important;
      box-shadow: 0 4px 12px rgba(15, 42, 68, 0.18) !important;
  }
  .stDownloadButton > button {
      background: linear-gradient(135deg, #059669 0%, #047857 100%) !important;
      color: #FFFFFF !important;
      border: none !important;
      border-radius: 10px !important;
      font-weight: 700 !important;
      height: 46px !important;
  }

  /* Spec Badge (Wi-Fi) */
  .spec-pill {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      background-color: #F0F9FF;
      color: #0369A1;
      border: 1px solid #BAE6FD;
      padding: 5px 12px;
      border-radius: 8px;
      font-size: 12px;
      font-weight: 700;
      margin-bottom: 12px;
  }

  /* Abas Estilo Navegação Moderna */
  .stTabs [data-baseweb="tab-list"] {
      gap: 6px;
      border-bottom: 1px solid #E2E8F0;
      flex-wrap: wrap;
  }
  .stTabs [data-baseweb="tab"] {
      background-color: transparent;
      border: none;
      border-bottom: 2px solid transparent;
      padding: 10px 14px;
      font-family: 'Plus Jakarta Sans', sans-serif;
      font-weight: 600;
      font-size: 13.5px;
      color: #64748B;
  }
  .stTabs [aria-selected="true"] {
      background-color: #FFFFFF !important;
      color: #0F2A44 !important;
      border-bottom: 3px solid #0284C7 !important;
  }

  @media (max-width: 640px) {
      .saas-hero { padding: 16px 18px; border-radius: 14px; }
      .brand-name { font-size: 22px; }
      .brand-sub { font-size: 12px; }
      .status-cluster { display: none; }
      div[role="radiogroup"] label p { font-size: 12px !important; }
  }
</style>
""", unsafe_allow_html=True)

MODELOS = {
    "ZTE": {"F6600P - Wi-Fi 6": "Wi-Fi 6", "F670L - Wi-Fi 5": "Wi-Fi 5", "F680 - Wi-Fi 5": "Wi-Fi 5"},
    "HUAWEI": {"EG8145X6 - Wi-Fi 6": "Wi-Fi 6", "EG8145V5 - Wi-Fi 5": "Wi-Fi 5", "HG6245D - Wi-Fi 5": "Wi-Fi 5"},
    "NOKIA": {"G-2426G-A - Wi-Fi 6": "Wi-Fi 6", "G-140W - Wi-Fi 5": "Wi-Fi 5", "G-1425G-A - Wi-Fi 6": "Wi-Fi 6"}
}

TIPOS_SERVICO = [
    "Ativação / ME",
    "Troca por upgrade",
    "Devolução / Retirada do cliente",
    "Defeito / Não liga",
    "Sem sinal / LOS vermelho",
    "Queimada / Raio",
    "Roubo / Furto",
    "Outro"
]

COLUNAS_ONU = ["Tecnologia", "Modelo", "Wi-Fi", "Data", "Serial", "Contrato", "ID Técnico", "Técnico", "Motivo da Glosa"]
COLUNAS_TEC = ["ID", "Nome Completo", "Status"]
COLUNAS_EST = ["Serial", "Fabricante", "Modelo", "Wi-Fi", "Status", "ID Técnico", "Técnico", "Contrato", "Última Movimentação"]

# --- FUNÇÕES DE COMUNICAÇÃO COM GOOGLE SHEETS ---
@st.cache_data(ttl=15)
def ler_aba(nome_aba, colunas_padrao):
    try:
        resp = requests.get(URL_PLANILHA, params={"aba": nome_aba}, timeout=12)
        dados = resp.json()
        if len(dados) <= 1:
            return pd.DataFrame(columns=colunas_padrao)
        df_temp = pd.DataFrame(dados[1:], columns=dados[0]).fillna("").astype(str)
        for c in colunas_padrao:
            if c not in df_temp.columns:
                df_temp[c] = ""
        df_temp = df_temp[df_temp[colunas_padrao[0]].str.strip() != ""]
        return df_temp[colunas_padrao]
    except Exception:
        return pd.DataFrame(columns=colunas_padrao)

def adicionar_linha(nome_aba, lista_valores):
    payload = {"aba": nome_aba, "acao": "adicionar", "linha": lista_valores}
    requests.post(URL_PLANILHA, json=payload, timeout=12)
    st.cache_data.clear()

def sobrescrever_aba(nome_aba, df_dados):
    linhas = [df_dados.columns.tolist()] + df_dados.values.tolist()
    payload = {"aba": nome_aba, "acao": "sobrescrever", "linhas": linhas}
    requests.post(URL_PLANILHA, json=payload, timeout=12)
    st.cache_data.clear()

def gerar_proximo_id(df_t):
    if df_t.empty:
        return "TEC-001"
    numeros = []
    for item in df_t["ID"]:
        partes = str(item).split("-")
        if len(partes) == 2 and partes[1].isdigit():
            numeros.append(int(partes[1]))
    proximo = max(numeros) + 1 if numeros else 1
    return f"TEC-{proximo:03d}"

def sincronizar_baixa_estoque(serial, fabricante, modelo, wifi, data_str, contrato, id_tec, nome_tec, tipo_servico):
    """Ativação/ME marca como Instalado; qualquer troca/retirada/defeito marca como Devolução Central."""
    df_e = ler_aba("Estoque", COLUNAS_EST)
    serial = serial.upper().strip()

    if tipo_servico == "Ativação / ME":
        novo_status = "Instalado"
    else:
        novo_status = "Devolução Central"

    if not df_e.empty and serial in df_e["Serial"].values:
        idx = df_e.index[df_e["Serial"] == serial][0]
        df_e.at[idx, "Fabricante"] = fabricante
        df_e.at[idx, "Modelo"] = modelo
        df_e.at[idx, "Wi-Fi"] = wifi
        df_e.at[idx, "Status"] = novo_status
        df_e.at[idx, "ID Técnico"] = id_tec
        df_e.at[idx, "Técnico"] = nome_tec
        df_e.at[idx, "Contrato"] = contrato
        df_e.at[idx, "Última Movimentação"] = data_str
        sobrescrever_aba("Estoque", df_e)
    else:
        nova_linha_est = [serial, fabricante, modelo, wifi, novo_status, id_tec, nome_tec, contrato, data_str]
        adicionar_linha("Estoque", nova_linha_est)

df = ler_aba("ONUs", COLUNAS_ONU)
df_tec = ler_aba("Tecnicos", COLUNAS_TEC)
df_est = ler_aba("Estoque", COLUNAS_EST)

# --- HERO HEADER COM LOGO VETORIAL EXCLUSIVA ULTRANET ---
st.markdown(f"""
<div class="saas-hero">
    <div class="brand-lockup">
        <div class="brand-icon-wrap">
            <svg width="26" height="26" viewBox="0 0 32 32" fill="none" xmlns="http://www.w3.org/2000/svg">
                <path d="M6 11C11.5 6.5 20.5 6.5 26 11" stroke="#38BDF8" stroke-width="2.6" stroke-linecap="round"/>
                <path d="M9.5 15.5C13.2 12.5 18.8 12.5 22.5 15.5" stroke="#7DD3FC" stroke-width="2.6" stroke-linecap="round"/>
                <path d="M10 19V22.5C10 25.5 12.6 27.5 16 27.5C19.4 27.5 22 25.5 22 22.5V19" stroke="#FFFFFF" stroke-width="2.8" stroke-linecap="round"/>
                <circle cx="16" cy="20.5" r="2.2" fill="#38BDF8"/>
            </svg>
        </div>
        <div class="brand-text-group">
            <div class="brand-top-row">
                <span class="brand-name">Ultra<span>Net</span></span>
                <span class="module-tag">Almoxarifado &amp; Campo</span>
            </div>
            <p class="brand-sub">Controle de Estoque por Serial, Ativações e Devoluções à Central</p>
        </div>
    </div>
    <div class="status-cluster">
        <div class="status-pill"><span class="live-dot"></span> Base Sincronizada</div>
        <div class="status-pill">{date.today().strftime('%d/%m/%Y')}</div>
    </div>
</div>
""", unsafe_allow_html=True)

# --- BARRA DE PERFIL (SEGMENTED CONTROL COM PERSISTÊNCIA NA URL) ---
if "admin_ok" not in st.session_state:
    st.session_state.admin_ok = (st.query_params.get("gestor") == "1")
if "meus_lancamentos" not in st.session_state:
    st.session_state.meus_lancamentos = 0

idx_padrao = 1 if st.session_state.admin_ok else 0

with st.container(border=True):
    col_modo, col_senha = st.columns([1.5, 2.1], vertical_alignment="center")
    with col_modo:
        modo = st.radio(
            "Perfil de Acesso",
            ["Operação / Técnico", "Gestão / Almoxarifado"],
            index=idx_padrao,
            horizontal=True,
            label_visibility="collapsed"
        )
        eh_admin = modo == "Gestão / Almoxarifado"

    with col_senha:
        if eh_admin and not st.session_state.admin_ok:
            c_in, c_btn = st.columns([2.1, 1])
            with c_in:
                senha = st.text_input("Senha", type="password", placeholder="Senha administrativa...", label_visibility="collapsed")
            with c_btn:
                if st.button("Entrar", use_container_width=True):
                    if senha == SENHA_ADMIN:
                        st.session_state.admin_ok = True
                        st.query_params["gestor"] = "1"
                        st.rerun()
                    else:
                        st.error("Senha incorreta.")
        elif eh_admin and st.session_state.admin_ok:
            c_ok, c_ref_top, c_out = st.columns([2.1, 1.1, 0.8])
            with c_ok:
                st.success("Acesso administrativo ativo")
            with c_ref_top:
                if st.button("Atualizar", use_container_width=True):
                    st.cache_data.clear()
                    st.rerun()
            with c_out:
                if st.button("Sair", use_container_width=True):
                    st.session_state.admin_ok = False
                    st.query_params.clear()
                    st.rerun()
        else:
            if st.query_params.get("gestor") == "1":
                st.query_params.clear()
            st.caption("Modo Operacional ativo • Lançamento rápido de equipamentos em campo.")

if eh_admin and not st.session_state.admin_ok:
    st.info("Insira a senha administrativa acima para acessar o controle de estoque, carga dos técnicos e relatórios.")
    st.stop()

# ===== FORMULÁRIO DE LANÇAMENTO EM CAMPO =====
def form_lancamento():
    ativos = df_tec[df_tec["Status"].str.strip().str.lower() == "ativo"]

    if ativos.empty:
        st.warning("Nenhum técnico ativo encontrado. Acesse Gestão / Almoxarifado e verifique a equipe.")
        return

    opcoes_tec = {"Selecione seu ID ou Nome...": ("", "")}
    for _, row in ativos.iterrows():
        label = f"{row['ID']} — {row['Nome Completo']}"
        opcoes_tec[label] = (row["ID"], row["Nome Completo"])

    with st.container(border=True):
        st.markdown("""
        <div class="section-head">
            <h3 class="section-title">Registro de Equipamento (ONU)</h3>
            <p class="section-desc">Selecione seu ID para carregar sua carga ou informe os dados do equipamento</p>
        </div>
        """, unsafe_allow_html=True)

        tec_escolhido = st.selectbox(
            "Técnico Responsável (ID — Nome Completo) *",
            options=list(opcoes_tec.keys()),
            help="Selecione seu ID para visualizar as ONUs disponíveis na sua carga"
        )
        id_tec_sel, nome_tec_sel = opcoes_tec[tec_escolhido]

        # Verifica se o técnico selecionado possui ONUs em carga no Estoque
        carga_tec = pd.DataFrame()
        if id_tec_sel and not df_est.empty:
            carga_tec = df_est[(df_est["ID Técnico"] == id_tec_sel) & (df_est["Status"] == "Em Carga")]

        serial_da_carga = ""
        fab_padrao = "ZTE"
        mod_padrao = None

        if not carga_tec.empty:
            st.info(f"📦 Você possui **{len(carga_tec)}** equipamento(s) em carga no momento.")
            opcoes_carga = ["Digitar / Ler outro Serial manualmente..."] + [
                f"{r['Serial']} ({r['Fabricante']} • {r['Modelo']})" for _, r in carga_tec.iterrows()
            ]
            escolha_carga = st.selectbox("Selecionar ONU da Minha Carga (Atalho)", opcoes_carga)
            if escolha_carga != "Digitar / Ler outro Serial manualmente...":
                serial_da_carga = escolha_carga.split(" (")[0]
                linha_eq = carga_tec[carga_tec["Serial"] == serial_da_carga].iloc[0]
                if linha_eq["Fabricante"] in MODELOS:
                    fab_padrao = linha_eq["Fabricante"]
                    if linha_eq["Modelo"] in MODELOS[fab_padrao]:
                        mod_padrao = linha_eq["Modelo"]

        c_top1, c_top2 = st.columns(2)
        with c_top1:
            lista_fabs = ["ZTE", "HUAWEI", "NOKIA"]
            idx_fab = lista_fabs.index(fab_padrao) if fab_padrao in lista_fabs else 0
            tecnologia = st.selectbox("Fabricante *", lista_fabs, index=idx_fab)
        with c_top2:
            lista_mods = list(MODELOS[tecnologia].keys())
            idx_mod = lista_mods.index(mod_padrao) if mod_padrao in lista_mods else 0
            modelo = st.selectbox("Modelo do Equipamento *", lista_mods, index=idx_mod)
        
        wifi = MODELOS[tecnologia][modelo]
        st.markdown(f'<div class="spec-pill">Padrão Identificado: {wifi}</div>', unsafe_allow_html=True)

        serial_lido = serial_da_carga
        with st.expander("Ler Serial (SN) pela Câmera do Celular", expanded=False):
            st.caption("Enquadre o código de barras (SN) na etiqueta traseira da ONU.")
            foto = st.camera_input("Câmera", label_visibility="collapsed")
            if foto is not None:
                if not TEM_LEITOR:
                    st.info("Leitura óptica indisponível neste navegador. Digite o Serial abaixo.")
                else:
                    img = cv2.imdecode(np.frombuffer(foto.getvalue(), np.uint8), cv2.IMREAD_COLOR)
                    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                    codigos = decode(gray) or decode(img)
                    if codigos:
                        serial_lido = codigos[0].data.decode("utf-8").strip().upper()
                        st.success(f"Serial capturado: {serial_lido}")
                    else:
                        st.warning("Código não identificado. Tente novamente ou digite manualmente.")

        with st.form("form_onu", clear_on_submit=True):
            c1, c2 = st.columns(2)
            with c1:
                tipo_servico = st.selectbox("Tipo de Serviço / Ocorrência *", TIPOS_SERVICO)
                data_lanc = st.date_input("Data do Registro", value=date.today(), format="DD/MM/YYYY")
            with c2:
                serial = st.text_input("Serial (SN) *", value=serial_lido, placeholder="Ex: ZTEGC1234567").upper().strip()
                contrato = st.text_input("Número do Contrato *", placeholder="Ex: 12345").upper().strip()
            
            st.markdown("")
            enviar = st.form_submit_button("Confirmar e Baixar no Estoque", use_container_width=True)
            
            if enviar:
                st.cache_data.clear()
                df_atual = ler_aba("ONUs", COLUNAS_ONU)

                if not id_tec_sel or not serial or not contrato:
                    st.error("Selecione o Técnico acima e preencha o Serial e o Contrato.")
                elif len(serial) < 8:
                    st.error("O Serial informado parece incompleto (mínimo 8 caracteres).")
                elif serial in df_atual["Serial"].values:
                    st.warning(f"O Serial {serial} já possui registro finalizado na aba ONUs.")
                else:
                    with st.spinner("Registrando e atualizando saldo de estoque..."):
                        data_fmt = data_lanc.strftime("%d/%m/%Y")
                        nova_linha = [
                            tecnologia,
                            modelo,
                            wifi,
                            data_fmt,
                            serial,
                            contrato,
                            id_tec_sel,
                            nome_tec_sel,
                            tipo_servico
                        ]
                        adicionar_linha("ONUs", nova_linha)
                        sincronizar_baixa_estoque(
                            serial, tecnologia, modelo, wifi, data_fmt,
                            contrato, id_tec_sel, nome_tec_sel, tipo_servico
                        )
                        st.session_state.meus_lancamentos += 1
                    st.toast(f"Baixa realizada: {tecnologia} • {serial}", icon="✅")
                    st.rerun()

# ===== VISÃO TÉCNICO =====
if not eh_admin:
    if st.session_state.meus_lancamentos > 0:
        st.success(f"Você registrou {st.session_state.meus_lancamentos} equipamento(s) nesta sessão.")
    form_lancamento()
    st.stop()

# ===== VISÃO ADMIN (KPIs DE ESTOQUE + OPERAÇÃO) =====
disp_almox = len(df_est[df_est["Status"] == "Disponível Almox."]) if not df_est.empty else 0
em_carga = len(df_est[df_est["Status"] == "Em Carga"]) if not df_est.empty else 0
instaladas = len(df_est[df_est["Status"] == "Instalado"]) if not df_est.empty else 0
dev_central = len(df_est[df_est["Status"] == "Devolução Central"]) if not df_est.empty else 0

k1, k2, k3, k4 = st.columns(4)
with k1:
    st.markdown(f'<div class="kpi-box emerald"><p class="kpi-label">Disponível Almoxarifado</p><p class="kpi-num">{disp_almox}</p><p class="kpi-sub">Pronto para entrega</p></div>', unsafe_allow_html=True)
with k2:
    st.markdown(f'<div class="kpi-box cyan"><p class="kpi-label">Em Carga (Técnicos)</p><p class="kpi-num">{em_carga}</p><p class="kpi-sub">Na rua com a equipe</p></div>', unsafe_allow_html=True)
with k3:
    st.markdown(f'<div class="kpi-box"><p class="kpi-label">Instaladas (Clientes)</p><p class="kpi-num">{instaladas}</p><p class="kpi-sub">Ativação / ME</p></div>', unsafe_allow_html=True)
with k4:
    st.markdown(f'<div class="kpi-box amber"><p class="kpi-label">Devolução p/ Central</p><p class="kpi-num">{dev_central}</p><p class="kpi-sub">Recolhidas / Upgrade / Queima</p></div>', unsafe_allow_html=True)

st.markdown("")

aba_est, aba_hist, aba_lanc, aba_tec = st.tabs([
    "📦 Estoque & Carga",
    "📊 Histórico & Gráficos",
    "📝 Lançar Campo",
    "👷 Equipe Técnica"
])

# ===== ABA 1: CONTROLE COMPLETO DE ESTOQUE E CARGA =====
with aba_est:
    col_e1, col_e2 = st.columns(2, gap="medium")

    # BLOCO A: ENTRADA DE REMESSA NO ALMOXARIFADO
    with col_e1:
        with st.container(border=True):
            st.markdown('<h3 class="section-title">1. Entrada no Almoxarifado</h3>', unsafe_allow_html=True)
            st.caption("Cadastre os seriais recebidos (bipe com leitor USB/Bluetooth ou cole um por linha).")

            c_ef1, c_ef2 = st.columns(2)
            with c_ef1:
                est_fab = st.selectbox("Fabricante (Entrada)", ["ZTE", "HUAWEI", "NOKIA"], key="est_fab")
            with c_ef2:
                est_mod = st.selectbox("Modelo (Entrada)", list(MODELOS[est_fab].keys()), key="est_mod")
            est_wifi = MODELOS[est_fab][est_mod]

            with st.form("form_entrada_estoque", clear_on_submit=True):
                seriais_in = st.text_area(
                    "Lista de Seriais (SN) *",
                    placeholder="ZTEGC1000001\nZTEGC1000002\nZTEGC1000003",
                    height=135
                )
                btn_ent = st.form_submit_button("Registrar Entrada no Estoque", use_container_width=True)

                if btn_ent:
                    lista_sn = [s.strip().upper() for s in seriais_in.splitlines() if s.strip()]
                    if not lista_sn:
                        st.error("Insira pelo menos um Serial.")
                    else:
                        st.cache_data.clear()
                        df_e_atual = ler_aba("Estoque", COLUNAS_EST)
                        existentes_est = set(df_e_atual["Serial"].tolist()) if not df_e_atual.empty else set()
                        novos_est = []
                        dups_est = []
                        hoje_fmt = date.today().strftime("%d/%m/%Y")

                        for sn in lista_sn:
                            if sn in existentes_est:
                                dups_est.append(sn)
                            else:
                                novos_est.append({
                                    "Serial": sn,
                                    "Fabricante": est_fab,
                                    "Modelo": est_mod,
                                    "Wi-Fi": est_wifi,
                                    "Status": "Disponível Almox.",
                                    "ID Técnico": "",
                                    "Técnico": "ALMOXARIFADO",
                                    "Contrato": "",
                                    "Última Movimentação": hoje_fmt
                                })
                                existentes_est.add(sn)

                        if novos_est:
                            with st.spinner("Gravando entrada no estoque..."):
                                df_e_atual = pd.concat([df_e_atual, pd.DataFrame(novos_est)], ignore_index=True)
                                sobrescrever_aba("Estoque", df_e_atual)
                            st.success(f"{len(novos_est)} ONU(s) adicionada(s) ao estoque!")
                        if dups_est:
                            st.warning(f"Seriais já cadastrados anteriormente (ignorados): {', '.join(dups_est[:10])}")
                        if novos_est:
                            st.rerun()

    # BLOCO B: ENTREGAR CARGA PARA TÉCNICO
    with col_e2:
        with st.container(border=True):
            st.markdown('<h3 class="section-title">2. Transferir Carga para Técnico</h3>', unsafe_allow_html=True)
            st.caption("Selecione o técnico e os seriais disponíveis no almoxarifado para liberar a carga.")

            ativos_est = df_tec[df_tec["Status"].str.strip().str.lower() == "ativo"]
            disp_df = df_est[df_est["Status"] == "Disponível Almox."] if not df_est.empty else pd.DataFrame()

            if ativos_est.empty:
                st.warning("Cadastre técnicos ativos na aba Equipe Técnica.")
            elif disp_df.empty:
                st.info("Nenhuma ONU disponível no almoxarifado no momento. Faça uma entrada ao lado.")
            else:
                op_tec_carga = {f"{r['ID']} — {r['Nome Completo']}": (r["ID"], r["Nome Completo"]) for _, r in ativos_est.iterrows()}
                op_sn_disp = [f"{r['Serial']} ({r['Fabricante']} • {r['Modelo']})" for _, r in disp_df.iterrows()]

                with st.form("form_carga_tec", clear_on_submit=True):
                    tec_destino = st.selectbox("Técnico que vai retirar *", list(op_tec_carga.keys()))
                    seriais_escolhidos = st.multiselect(
                        "Selecione os Seriais para Carga *",
                        options=op_sn_disp,
                        placeholder="Digite ou selecione os seriais..."
                    )
                    btn_carga = st.form_submit_button("Confirmar Saída para Técnico", use_container_width=True)

                    if btn_carga:
                        if not seriais_escolhidos:
                            st.error("Selecione pelo menos um Serial disponível.")
                        else:
                            st.cache_data.clear()
                            df_e_atual = ler_aba("Estoque", COLUNAS_EST)
                            id_dest, nome_dest = op_tec_carga[tec_destino]
                            sns_para_carga = [item.split(" (")[0] for item in seriais_escolhidos]
                            hoje_fmt = date.today().strftime("%d/%m/%Y")

                            df_e_atual.loc[df_e_atual["Serial"].isin(sns_para_carga), "Status"] = "Em Carga"
                            df_e_atual.loc[df_e_atual["Serial"].isin(sns_para_carga), "ID Técnico"] = id_dest
                            df_e_atual.loc[df_e_atual["Serial"].isin(sns_para_carga), "Técnico"] = nome_dest
                            df_e_atual.loc[df_e_atual["Serial"].isin(sns_para_carga), "Última Movimentação"] = hoje_fmt

                            with st.spinner("Transferindo carga..."):
                                sobrescrever_aba("Estoque", df_e_atual)
                            st.success(f"{len(sns_para_carga)} ONU(s) transferida(s) para {id_dest} — {nome_dest}!")
                            st.rerun()

    # BLOCO C: MATRIZ DE SALDO POR MODELO E STATUS + CONSULTA DETALHADA
    with st.container(border=True):
        st.markdown('<h3 class="section-title">3. Posição Consolidada do Estoque</h3>', unsafe_allow_html=True)

        if df_est.empty:
            st.info("Ainda não há equipamentos registrados na aba Estoque. Utilize o formulário acima para dar entrada.")
        else:
            resumo_est = pd.crosstab(
                index=[df_est["Fabricante"], df_est["Modelo"]],
                columns=df_est["Status"]
            ).reset_index()
            colunas_status = [c for c in resumo_est.columns if c not in ["Fabricante", "Modelo"]]
            resumo_est["Total Geral"] = resumo_est[colunas_status].sum(axis=1)
            st.dataframe(resumo_est, use_container_width=True, hide_index=True)

            st.markdown("---")
            st.markdown("**Rastreamento Individual por Serial**")
            fe1, fe2, fe3 = st.columns(3)
            with fe1:
                f_st_est = st.selectbox("Filtrar Status", ["Todos", "Disponível Almox.", "Em Carga", "Instalado", "Devolução Central"])
            with fe2:
                f_fab_est = st.selectbox("Filtrar Fabricante", ["Todos", "ZTE", "HUAWEI", "NOKIA"])
            with fe3:
                busca_est = st.text_input("Buscar Serial, Técnico ou Contrato", placeholder="Ex: ZTEGC ou TEC-001...")

            df_est_f = df_est.copy()
            if f_st_est != "Todos":
                df_est_f = df_est_f[df_est_f["Status"] == f_st_est]
            if f_fab_est != "Todos":
                df_est_f = df_est_f[df_est_f["Fabricante"] == f_fab_est]
            if busca_est:
                be = busca_est.upper().strip()
                df_est_f = df_est_f[
                    df_est_f["Serial"].str.upper().str.contains(be, na=False) |
                    df_est_f["ID Técnico"].str.upper().str.contains(be, na=False) |
                    df_est_f["Técnico"].str.upper().str.contains(be, na=False) |
                    df_est_f["Contrato"].str.upper().str.contains(be, na=False)
                ]

            st.caption(f"Exibindo {len(df_est_f)} de {len(df_est)} equipamentos cadastrados no inventário.")
            st.dataframe(df_est_f, use_container_width=True, hide_index=True)

            c_dl1, c_dl2 = st.columns(2)
            with c_dl1:
                csv_est = df_est.to_csv(index=False, sep=";").encode("utf-8-sig")
                st.download_button(
                    "Exportar Inventário Completo (.csv)",
                    csv_est,
                    f"UltraNet_Inventario_ONU_{date.today().strftime('%Y%m%d')}.csv",
                    "text/csv",
                    use_container_width=True
                )
            with c_dl2:
                df_dev = df_est[df_est["Status"] == "Devolução Central"]
                csv_dev = df_dev.to_csv(index=False, sep=";").encode("utf-8-sig")
                st.download_button(
                    f"Exportar Lista de Devolução Central ({len(df_dev)})",
                    csv_dev,
                    f"UltraNet_Devolucao_Central_{date.today().strftime('%Y%m%d')}.csv",
                    "text/csv",
                    use_container_width=True,
                    disabled=df_dev.empty
                )

            with st.expander("Reintegrar Serial de Carga para Disponível no Almoxarifado"):
                dev_opcoes = [""] + df_est[df_est["Status"] == "Em Carga"]["Serial"].tolist()
                sn_devolver = st.selectbox("Selecione o Serial devolvido sem uso pelo técnico", dev_opcoes)
                if sn_devolver and st.button(f"Voltar {sn_devolver} para Disponível Almox."):
                    with st.spinner("Atualizando status..."):
                        df_est.loc[df_est["Serial"] == sn_devolver, "Status"] = "Disponível Almox."
                        df_est.loc[df_est["Serial"] == sn_devolver, "ID Técnico"] = ""
                        df_est.loc[df_est["Serial"] == sn_devolver, "Técnico"] = "ALMOXARIFADO"
                        df_est.loc[df_est["Serial"] == sn_devolver, "Contrato"] = ""
                        df_est.loc[df_est["Serial"] == sn_devolver, "Última Movimentação"] = date.today().strftime("%d/%m/%Y")
                        sobrescrever_aba("Estoque", df_est)
                    st.success(f"{sn_devolver} retornou para Disponível Almox.")
                    st.rerun()

# ===== ABA 2: HISTÓRICO DE CAMPO & GRÁFICOS =====
with aba_hist:
    if not df.empty:
        g1, g2 = st.columns(2, gap="medium")
        with g1:
            with st.container(border=True):
                st.markdown('<p class="section-title" style="font-size:15px;margin-bottom:10px;">Distribuição por Tipo de Serviço</p>', unsafe_allow_html=True)
                cont_serv = df["Motivo da Glosa"].value_counts()
                st.bar_chart(cont_serv, color="#0F2A44", height=220)
        with g2:
            with st.container(border=True):
                st.markdown('<p class="section-title" style="font-size:15px;margin-bottom:10px;">Volume por Fabricante</p>', unsafe_allow_html=True)
                cont_fab = df["Tecnologia"].value_counts()
                st.bar_chart(cont_fab, color="#0284C7", height=220)

    with st.container(border=True):
        st.markdown('<h3 class="section-title">Histórico de Ativações e Devoluções (Campo)</h3>', unsafe_allow_html=True)

        f1, f2, f3 = st.columns(3)
        with f1:
            f_marca = st.selectbox("Fabricante", ["Todas", "ZTE", "HUAWEI", "NOKIA"], key="hist_fab")
        with f2:
            f_motivo = st.selectbox("Tipo de Serviço / Ocorrência", ["Todos"] + TIPOS_SERVICO, key="hist_mot")
        with f3:
            busca = st.text_input("Pesquisa Rápida", placeholder="Serial, Contrato, ID ou Técnico...", key="hist_busca")

        df_f = df.copy()
        if f_marca != "Todas":
            df_f = df_f[df_f["Tecnologia"] == f_marca]
        if f_motivo != "Todos":
            df_f = df_f[df_f["Motivo da Glosa"] == f_motivo]
        if busca:
            b = busca.upper().strip()
            df_f = df_f[
                df_f["Serial"].str.upper().str.contains(b, na=False) |
                df_f["Contrato"].str.upper().str.contains(b, na=False) |
                df_f["ID Técnico"].str.upper().str.contains(b, na=False) |
                df_f["Técnico"].str.upper().str.contains(b, na=False)
            ]

        st.caption(f"Exibindo {len(df_f)} de {len(df)} registros.")
        st.dataframe(df_f, use_container_width=True, hide_index=True)

        if not df.empty:
            st.markdown("")
            csv_excel = df.to_csv(index=False, sep=";").encode("utf-8-sig")
            st.download_button(
                "Exportar Histórico de Campo (.csv)",
                csv_excel,
                f"UltraNet_Historico_Campo_{date.today().strftime('%Y%m%d')}.csv",
                "text/csv",
                use_container_width=True
            )
            
            with st.expander("Excluir registro incorreto"):
                serial_excluir = st.selectbox("Selecione o Serial para remoção", [""] + df["Serial"].tolist())
                if serial_excluir and st.button(f"Confirmar Exclusão ({serial_excluir})"):
                    with st.spinner("Removendo registro..."):
                        df2 = df[df["Serial"] != serial_excluir]
                        sobrescrever_aba("ONUs", df2)
                    st.success(f"Serial {serial_excluir} removido.")
                    st.rerun()

# ===== ABA 3: LANÇAMENTO PELO GESTOR =====
with aba_lanc:
    form_lancamento()

# ===== ABA 4: EQUIPE TÉCNICA =====
with aba_tec:
    col_t1, col_t2 = st.columns([1, 1.35], gap="medium")
    
    with col_t1:
        with st.container(border=True):
            st.markdown('<h3 class="section-title">Cadastrar Técnicos</h3>', unsafe_allow_html=True)
            st.caption("Insira os nomes completos (um por linha). O sistema gera o ID único automaticamente.")
            
            with st.form("form_cad_tec", clear_on_submit=True):
                nomes_texto = st.text_area(
                    "Lista de Nomes Completos *",
                    placeholder="CARLOS EDUARDO DA SILVA\nJOÃO PEDRO OLIVEIRA",
                    height=180
                )
                btn_cad = st.form_submit_button("Gerar IDs e Salvar", use_container_width=True)
                
                if btn_cad:
                    linhas = [n.strip().upper() for n in nomes_texto.splitlines() if n.strip()]
                    if not linhas:
                        st.error("Insira pelo menos um nome completo.")
                    else:
                        st.cache_data.clear()
                        df_t_atual = ler_aba("Tecnicos", COLUNAS_TEC)
                        existentes = set(df_t_atual["Nome Completo"].str.upper().tolist())
                        novos_registros = []
                        duplicados = []

                        for nome in linhas:
                            if nome in existentes:
                                duplicados.append(nome)
                            else:
                                novo_id = gerar_proximo_id(df_t_atual)
                                reg = {"ID": novo_id, "Nome Completo": nome, "Status": "Ativo"}
                                df_t_atual = pd.concat([df_t_atual, pd.DataFrame([reg])], ignore_index=True)
                                existentes.add(nome)
                                novos_registros.append(f"{novo_id} - {nome}")

                        if novos_registros:
                            with st.spinner("Salvando na base..."):
                                sobrescrever_aba("Tecnicos", df_t_atual)
                            st.success(f"{len(novos_registros)} técnico(s) cadastrado(s).")
                        if duplicados:
                            st.warning(f"Nomes já existentes: {', '.join(duplicados)}")
                        if novos_registros:
                            st.rerun()

    with col_t2:
        with st.container(border=True):
            st.markdown('<h3 class="section-title">Equipe Registrada</h3>', unsafe_allow_html=True)
            
            if df_tec.empty:
                st.info("Nenhum técnico cadastrado.")
            else:
                st.dataframe(df_tec, use_container_width=True, hide_index=True)
                
                st.markdown("---")
                st.markdown("**Controle de Status (Ativar / Inativar)**")
                op_status = [""] + [f"{r['ID']} — {r['Nome Completo']} ({r['Status']})" for _, r in df_tec.iterrows()]
                sel_status = st.selectbox("Selecione o técnico", op_status, label_visibility="collapsed")
                
                if sel_status:
                    id_sel = sel_status.split(" — ")[0]
                    status_atual = df_tec.loc[df_tec["ID"] == id_sel, "Status"].values[0]
                    novo_status = "Inativo" if status_atual == "Ativo" else "Ativo"
                    
                    if st.button(f"Alterar {id_sel} para {novo_status}", use_container_width=True):
                        with st.spinner("Atualizando status..."):
                            df_tec.loc[df_tec["ID"] == id_sel, "Status"] = novo_status
                            sobrescrever_aba("Tecnicos", df_tec)
                        st.success(f"Status de {id_sel} alterado para {novo_status}.")
                        st.rerun()
