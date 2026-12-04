import streamlit as st
import pandas as pd
import requests
from datetime import date
import os
import base64

# ===== CONFIGURAÇÕES =====
URL_PADRAO = "https://script.google.com/macros/s/AKfycby5UJczDKfiHP5ogAt60Rm5G-z_pgJQ3Fnd4gqkMYqE1ydu4DtnSEBoCcS-GB84NzuN/exec"

try:
    SENHA_ADMIN = st.secrets["SENHA_ADMIN"]
except Exception:
    SENHA_ADMIN = "almox123"

try:
    URL_PLANILHA = st.secrets["URL_PLANILHA"]
except Exception:
    URL_PLANILHA = URL_PADRAO
# =========================

try:
    import cv2
    import numpy as np
    from pyzbar.pyzbar import decode
    TEM_LEITOR = True
except Exception:
    TEM_LEITOR = False

st.set_page_config(page_title="UltraNet • Controle de ONU", page_icon="📦", layout="wide")

# ===== ESTILO CORPORATIVO (LIGHT MODE / NAVY) =====
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

  html, body, [class*="css"] {
      font-family: 'Inter', sans-serif;
  }

  /* Oculta elementos padrão do Streamlit */
  #MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"] {
      visibility: hidden !important;
      height: 0 !important;
  }
  header[data-testid="stHeader"] {
      background-color: transparent !important;
      height: 0 !important;
  }

  /* Fundo geral off-white limpo */
  [data-testid="stAppViewContainer"], .main {
      background-color: #F8FAFC !important;
      color: #0F172A !important;
  }

  .block-container {
      padding-top: 1.2rem !important;
      padding-bottom: 2.5rem !important;
      max-width: 1160px !important;
  }

  /* Cartões brancos com borda sutil */
  [data-testid="stVerticalBlockBorderWrapper"] {
      background-color: #FFFFFF !important;
      border: 1px solid #E2E8F0 !important;
      border-radius: 12px !important;
      box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04) !important;
      padding: 1.15rem !important;
  }

  /* Cabeçalho Executivo Navy Integrado com Logo */
  .exec-header {
      background: linear-gradient(135deg, #0F2A44 0%, #173B61 100%);
      padding: 16px 24px;
      border-radius: 14px;
      color: #FFFFFF;
      display: flex;
      align-items: center;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 14px;
      box-shadow: 0 4px 14px rgba(15, 42, 68, 0.14);
      margin-bottom: 16px;
  }
  .exec-left {
      display: flex;
      align-items: center;
      gap: 18px;
  }
  .exec-logo-box {
      background-color: #1A1829;
      padding: 6px 12px;
      border-radius: 10px;
      border: 1px solid rgba(255, 255, 255, 0.12);
      display: flex;
      align-items: center;
      justify-content: center;
  }
  .exec-logo-box img {
      height: 46px;
      width: auto;
      display: block;
  }
  .exec-title {
      margin: 0;
      font-size: 22px;
      font-weight: 800;
      letter-spacing: -0.4px;
      color: #FFFFFF !important;
      line-height: 1.2;
  }
  .exec-sub {
      margin: 3px 0 0 0;
      font-size: 13px;
      color: #CBD5E1 !important;
      font-weight: 500;
  }
  .exec-pill {
      background: rgba(255, 255, 255, 0.12);
      border: 1px solid rgba(255, 255, 255, 0.22);
      padding: 6px 14px;
      border-radius: 999px;
      font-size: 12px;
      font-weight: 600;
      color: #F8FAFC;
      white-space: nowrap;
  }

  /* KPI Cards */
  .kpi-card {
      background: #FFFFFF;
      border: 1px solid #E2E8F0;
      border-left: 4px solid #0F2A44;
      border-radius: 10px;
      padding: 14px 18px;
      box-shadow: 0 1px 2px rgba(15, 23, 42, 0.03);
      margin-bottom: 8px;
  }
  .kpi-card.accent { border-left-color: #0284C7; }
  .kpi-card.success { border-left-color: #059669; }
  .kpi-card.warning { border-left-color: #D97706; }
  .kpi-title {
      font-size: 11px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.6px;
      color: #64748B;
      margin: 0 0 4px 0;
  }
  .kpi-value {
      font-size: 28px;
      font-weight: 800;
      color: #0F2A44;
      margin: 0;
      line-height: 1.1;
  }

  /* Botões */
  .stButton > button, .stFormSubmitButton > button {
      background-color: #0F2A44 !important;
      color: #FFFFFF !important;
      border: none !important;
      border-radius: 8px !important;
      font-weight: 600 !important;
      height: 46px !important;
      transition: all 0.2s ease;
  }
  .stButton > button:hover, .stFormSubmitButton > button:hover {
      background-color: #1E3A8A !important;
      box-shadow: 0 4px 10px rgba(30, 58, 138, 0.2) !important;
  }
  .stDownloadButton > button {
      background-color: #059669 !important;
      color: #FFFFFF !important;
      border: none !important;
      border-radius: 8px !important;
      font-weight: 600 !important;
      height: 46px !important;
  }

  /* Badge Wi-Fi */
  .wifi-badge {
      display: inline-block;
      background-color: #EFF6FF;
      color: #1D4ED8;
      border: 1px solid #BFDBFE;
      padding: 4px 12px;
      border-radius: 6px;
      font-size: 12px;
      font-weight: 700;
      margin-bottom: 10px;
  }

  /* Abas */
  .stTabs [data-baseweb="tab-list"] {
      gap: 6px;
      background-color: transparent;
  }
  .stTabs [data-baseweb="tab"] {
      background-color: #FFFFFF;
      border: 1px solid #E2E8F0;
      border-radius: 8px 8px 0 0;
      padding: 10px 18px;
      font-weight: 600;
      color: #475569;
  }
  .stTabs [aria-selected="true"] {
      background-color: #0F2A44 !important;
      color: #FFFFFF !important;
      border-color: #0F2A44 !important;
  }

  /* Ajustes responsivos para celular */
  @media (max-width: 640px) {
      .exec-header { padding: 14px 16px; }
      .exec-title { font-size: 18px; }
      .exec-logo-box img { height: 38px; }
      .exec-pill { display: none; }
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
    "Defeito / Não liga",
    "Sem sinal / LOS vermelho",
    "Troca por upgrade",
    "Devolução / Retirada do cliente",
    "Queimada / Raio",
    "Roubo / Furto",
    "Outro"
]

COLUNAS_ONU = ["Tecnologia", "Modelo", "Wi-Fi", "Data", "Serial", "Contrato", "ID Técnico", "Técnico", "Motivo da Glosa"]
COLUNAS_TEC = ["ID", "Nome Completo", "Status"]

def carregar_logo_base64():
    for nome in ["logo.png", "logo.png.png"]:
        if os.path.exists(nome):
            with open(nome, "rb") as f:
                return base64.b64encode(f.read()).decode("utf-8")
    return None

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

df = ler_aba("ONUs", COLUNAS_ONU)
df_tec = ler_aba("Tecnicos", COLUNAS_TEC)

# --- CABEÇALHO EXECUTIVO UNIFICADO ---
logo_b64 = carregar_logo_base64()
logo_html = f'<div class="exec-logo-box"><img src="data:image/png;base64,{logo_b64}" alt="UltraNet"></div>' if logo_b64 else ""

st.markdown(f"""
<div class="exec-header">
    <div class="exec-left">
        {logo_html}
        <div>
            <h1 class="exec-title">UltraNet • Controle de ONU</h1>
            <p class="exec-sub">Gestão de Ativações, Glosas e Rastreabilidade de Equipamentos</p>
        </div>
    </div>
    <div class="exec-pill">📅 {date.today().strftime('%d/%m/%Y')}</div>
</div>
""", unsafe_allow_html=True)

# --- BARRA DE PERFIL E AUTENTICAÇÃO ---
if "admin_ok" not in st.session_state:
    st.session_state.admin_ok = False
if "meus_lancamentos" not in st.session_state:
    st.session_state.meus_lancamentos = 0

with st.container(border=True):
    col_modo, col_senha = st.columns([1.4, 2.2], vertical_alignment="center")
    with col_modo:
        modo = st.radio("Perfil de Acesso:", ["👷 Operação / Técnico", "🔐 Gestão / Almoxarifado"], horizontal=True)
        eh_admin = modo.startswith("🔐")

    with col_senha:
        if eh_admin and not st.session_state.admin_ok:
            c_in, c_btn = st.columns([2.2, 1])
            with c_in:
                senha = st.text_input("Senha", type="password", placeholder="Senha administrativa...", label_visibility="collapsed")
            with c_btn:
                if st.button("Acessar Painel", use_container_width=True):
                    if senha == SENHA_ADMIN:
                        st.session_state.admin_ok = True
                        st.rerun()
                    else:
                        st.error("Senha incorreta.")
        elif eh_admin and st.session_state.admin_ok:
            c_ok, c_out = st.columns([2.5, 1])
            with c_ok:
                st.success("Sessão administrativa ativa • Acesso total liberado")
            with c_out:
                if st.button("Encerrar Sessão", use_container_width=True):
                    st.session_state.admin_ok = False
                    st.rerun()
        else:
            st.caption("🔒 **Modo Operacional:** Registro rápido de campo. Estoque e relatórios restritos à gestão.")

if eh_admin and not st.session_state.admin_ok:
    st.info("Insira a senha administrativa acima para visualizar os indicadores, estoque e cadastro de equipe.")
    st.stop()

# ===== FORMULÁRIO DE LANÇAMENTO (OTIMIZADO PARA MOBILE E DESKTOP) =====
def form_lancamento():
    ativos = df_tec[df_tec["Status"].str.strip().str.lower() == "ativo"]

    if ativos.empty:
        st.warning("⚠️ Nenhum técnico ativo encontrado. Acesse o perfil **Gestão / Almoxarifado** e verifique a coluna Status na aba **Cadastro de Técnicos**.")
        return

    opcoes_tec = {"Selecione seu ID ou Nome...": ("", "")}
    for _, row in ativos.iterrows():
        label = f"{row['ID']} — {row['Nome Completo']}"
        opcoes_tec[label] = (row["ID"], row["Nome Completo"])

    with st.container(border=True):
        st.markdown("#### 📝 Registro de Equipamento (ONU)")
        
        # Fabricante e Modelo dinâmicos
        c_top1, c_top2 = st.columns(2)
        with c_top1:
            tecnologia = st.selectbox("Fabricante *", ["ZTE", "HUAWEI", "NOKIA"])
        with c_top2:
            modelo = st.selectbox("Modelo *", list(MODELOS[tecnologia].keys()))
        
        wifi = MODELOS[tecnologia][modelo]
        st.markdown(f'<span class="wifi-badge">📶 Tecnologia: {wifi}</span>', unsafe_allow_html=True)

        # Leitor de câmera recolhível (não polui a tela do celular)
        serial_lido = ""
        with st.expander("📷 Ler Serial (SN) pela Câmera do Celular", expanded=False):
            st.caption("Aponte a câmera para o código de barras da etiqueta traseira da ONU.")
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
                        st.success(f"Serial capturado: **{serial_lido}**")
                    else:
                        st.warning("Não foi possível ler o código. Tente novamente ou digite manualmente.")

        with st.form("form_onu", clear_on_submit=True):
            tec_escolhido = st.selectbox(
                "Técnico Responsável (ID — Nome) *",
                options=list(opcoes_tec.keys()),
                help="Digite seu nome ou número de ID para filtrar"
            )
            
            c1, c2 = st.columns(2)
            with c1:
                tipo_servico = st.selectbox("Tipo de Serviço / Ocorrência *", TIPOS_SERVICO)
                data_lanc = st.date_input("Data", value=date.today(), format="DD/MM/YYYY")
            with c2:
                serial = st.text_input("Serial (SN) *", value=serial_lido, placeholder="Ex: ZTEGC1234567").upper().strip()
                contrato = st.text_input("Nº do Contrato *", placeholder="Ex: 12345").upper().strip()
            
            st.markdown("")
            enviar = st.form_submit_button("✅ SALVAR REGISTRO", use_container_width=True)
            
            if enviar:
                st.cache_data.clear()
                df_atual = ler_aba("ONUs", COLUNAS_ONU)
                id_tec, nome_tec = opcoes_tec[tec_escolhido]

                if not id_tec or not serial or not contrato:
                    st.error("Selecione o Técnico e preencha o Serial e o Contrato.")
                elif len(serial) < 8:
                    st.error("O Serial informado parece incompleto (mínimo 8 caracteres).")
                elif serial in df_atual["Serial"].values:
                    st.warning(f"O Serial **{serial}** já foi registrado anteriormente.")
                else:
                    with st.spinner("Salvando registro na base..."):
                        nova_linha = [
                            tecnologia,
                            modelo,
                            wifi,
                            data_lanc.strftime("%d/%m/%Y"),
                            serial,
                            contrato,
                            id_tec,
                            nome_tec,
                            tipo_servico
                        ]
                        adicionar_linha("ONUs", nova_linha)
                        st.session_state.meus_lancamentos += 1
                    st.toast(f"Registrado: {tecnologia} • {serial}", icon="✅")
                    st.rerun()

# ===== VISÃO TÉCNICO =====
if not eh_admin:
    if st.session_state.meus_lancamentos > 0:
        st.success(f"✅ Você já registrou **{st.session_state.meus_lancamentos}** equipamento(s) nesta sessão.")
    form_lancamento()
    st.stop()

# ===== VISÃO ADMIN (KPIs + GRÁFICOS + ABAS) =====
total = len(df)
w6 = len(df[df['Wi-Fi'] == 'Wi-Fi 6']) if total else 0
w5 = len(df[df['Wi-Fi'] == 'Wi-Fi 5']) if total else 0
hoje_str = date.today().strftime("%d/%m/%Y")
hoje_qtd = len(df[df['Data'] == hoje_str]) if total else 0

k1, k2, k3, k4 = st.columns(4)
with k1:
    st.markdown(f'<div class="kpi-card"><p class="kpi-title">Total de Registros</p><p class="kpi-value">{total}</p></div>', unsafe_allow_html=True)
with k2:
    st.markdown(f'<div class="kpi-card accent"><p class="kpi-title">Tecnologia Wi-Fi 6</p><p class="kpi-value">{w6}</p></div>', unsafe_allow_html=True)
with k3:
    st.markdown(f'<div class="kpi-card warning"><p class="kpi-title">Tecnologia Wi-Fi 5</p><p class="kpi-value">{w5}</p></div>', unsafe_allow_html=True)
with k4:
    st.markdown(f'<div class="kpi-card success"><p class="kpi-title">Lançados Hoje</p><p class="kpi-value">{hoje_qtd}</p></div>', unsafe_allow_html=True)

st.markdown("")

aba1, aba2, aba3 = st.tabs(["📝 Novo Lançamento", "📊 Base & Indicadores", "👷 Cadastro de Técnicos"])

with aba1:
    form_lancamento()

with aba2:
    if not df.empty:
        g1, g2 = st.columns(2, gap="medium")
        with g1:
            with st.container(border=True):
                st.markdown("##### 📦 Volume por Tipo de Serviço / Ocorrência")
                cont_serv = df["Motivo da Glosa"].value_counts()
                st.bar_chart(cont_serv, color="#0F2A44", height=220)
        with g2:
            with st.container(border=True):
                st.markdown("##### 📡 Volume por Fabricante")
                cont_fab = df["Tecnologia"].value_counts()
                st.bar_chart(cont_fab, color="#0284C7", height=220)

    with st.container(border=True):
        c_head, c_ref = st.columns([4, 1], vertical_alignment="center")
        with c_head:
            st.markdown("#### 🔍 Consulta e Filtros")
        with c_ref:
            if st.button("🔄 Atualizar Dados", use_container_width=True):
                st.cache_data.clear()
                st.rerun()

        f1, f2, f3 = st.columns(3)
        with f1:
            f_marca = st.selectbox("Fabricante", ["Todas", "ZTE", "HUAWEI", "NOKIA"])
        with f2:
            f_motivo = st.selectbox("Tipo de Serviço / Motivo", ["Todos"] + TIPOS_SERVICO)
        with f3:
            busca = st.text_input("Busca Rápida", placeholder="Serial, Contrato, ID ou Técnico...")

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

        st.caption(f"Exibindo **{len(df_f)}** de **{len(df)}** registros totais.")
        st.dataframe(df_f, use_container_width=True, hide_index=True)

        if not df.empty:
            st.markdown("")
            csv_excel = df.to_csv(index=False, sep=";").encode('utf-8-sig')
            st.download_button(
                "📥 Exportar Base Completa para Excel (.csv)",
                csv_excel,
                f"UltraNet_Almox_ONU_{date.today().strftime('%Y%m%d')}.csv",
                "text/csv",
                use_container_width=True
            )
            
            with st.expander("🗑️ Remover registro incorreto"):
                serial_excluir = st.selectbox("Selecione o Serial para exclusão", [""] + df["Serial"].tolist())
                if serial_excluir and st.button(f"Confirmar Exclusão ({serial_excluir})"):
                    with st.spinner("Removendo registro..."):
                        df2 = df[df["Serial"] != serial_excluir]
                        sobrescrever_aba("ONUs", df2)
                    st.success(f"Serial {serial_excluir} removido da planilha.")
                    st.rerun()

with aba3:
    col_t1, col_t2 = st.columns([1, 1.35], gap="medium")
    
    with col_t1:
        with st.container(border=True):
            st.markdown("#### ➕ Importar / Cadastrar Equipe")
            st.caption("Insira os nomes completos (um por linha). O sistema gera o ID sequencial único (`TEC-001`, `TEC-002`...) e bloqueia duplicidades.")
            
            with st.form("form_cad_tec", clear_on_submit=True):
                nomes_texto = st.text_area(
                    "Lista de Nomes Completos *",
                    placeholder="CARLOS EDUARDO DA SILVA\nJOÃO PEDRO OLIVEIRA\nMARCOS ANTÔNIO SOUZA",
                    height=180
                )
                btn_cad = st.form_submit_button("Gerar IDs e Salvar Equipe", use_container_width=True)
                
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
                            with st.spinner("Salvando técnicos na planilha..."):
                                sobrescrever_aba("Tecnicos", df_t_atual)
                            st.success(f"{len(novos_registros)} técnico(s) cadastrado(s) com sucesso!")
                        if duplicados:
                            st.warning(f"Nomes já existentes (ignorados): {', '.join(duplicados)}")
                        if novos_registros:
                            st.rerun()

    with col_t2:
        with st.container(border=True):
            st.markdown("#### 📋 Técnicos Registrados")
            
            if df_tec.empty:
                st.info("Nenhum técnico cadastrado. Utilize o formulário ao lado para subir a lista da equipe.")
            else:
                st.dataframe(df_tec, use_container_width=True, hide_index=True)
                
                st.markdown("---")
                st.markdown("**Controle de Acesso (Ativar / Inativar Técnico)**")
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
