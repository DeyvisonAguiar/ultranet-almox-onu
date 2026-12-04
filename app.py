import streamlit as st
import pandas as pd
import requests
from datetime import date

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

st.set_page_config(page_title="UltraNet • Gestão de ONU", page_icon="🌐", layout="wide")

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
      max-width: 1120px !important;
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
      white-
