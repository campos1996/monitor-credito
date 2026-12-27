"""
Monitor de Crédito

Lê a planilha Monitor_Credito_base_fundos.xlsx do repositório (ou uma planilha enviada pela barra lateral)
e mostra as carteiras dos fundos: volumes, taxas praticadas, concentração por devedor,
comparação entre fundos e a carteira completa para exportar.

Colunas obrigatórias: Fundo, Ativo, Valor.
Colunas usadas quando existirem: Codigo_Ativo, Indexador, Cupom, Segmento, Vencimento, Duration, Rating, Mes.
"""
from __future__ import annotations

import io
import re
import unicodedata

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Monitor de Crédito", page_icon="📊", layout="wide")

# Planilha de dados na raiz do repositório (aceita os dois nomes)
from pathlib import Path as _P
ARQUIVO = next((n for n in ["monitor_credito.xlsx", "Monitor_Credito_base_fundos.xlsx"] if (_P(__file__).resolve().parent / n).exists()), "monitor_credito.xlsx")
ARQUIVO = str(_P(__file__).resolve().parent / ARQUIVO)


def _eh_celular() -> bool:
    try:
        ua = st.context.headers.get("User-Agent", "") or ""
    except Exception:
        ua = ""
    return any(k in ua for k in ("iPhone", "Android", "Mobile", "iPad"))


COMPACTO = _eh_celular()

# Paleta: azul-petróleo escuro, verde-limão de destaque, creme e fundos claros; vermelho só para evento crítico
TEAL, LIME, CREME, MIST, PALE_LIME, GOLD_R = "#00313F", "#C4D82E", "#F4EFC8", "#EEF2F5", "#F3F6DA", "#E4A11B"
NAVY, BLUE, SKY, PALE = TEAL, "#2B6A79", "#8FB3BD", MIST
GREEN, MID, GOLD, INK, MUTED, LINE, RED = TEAL, "#8A9AA1", "#2B6A79", "#0B2E3D", "#5B6B73", "#D8E0E5", "#A32020"
PALETA = [TEAL, "#2B6A79", "#8FB3BD", "#A9BC28", "#5E8C97", "#C9D6DB", "#174B59", "#7A8F2A", "#B6C8CE"]
# Foto opcional no topo: envie ao repositório um arquivo capa.jpg (lavoura, armazém, paisagem agro) para ilustrar o cabeçalho.
FOTO_CAPA = ["capa.jpg", "capa.jpeg", "capa.png", "capa.webp"]

# Cores fixas: a mesma coisa tem sempre a mesma cor, em todos os gráficos
CORES_INDEXADOR = {"CDI+": TEAL, "IPCA+": "#A9BC28", "%CDI": "#8FB3BD", "Pré": "#5E8C97", "USD": "#7A8F2A", "Sem indexador": "#C9D6DB"}
CORES_INSTRUMENTO = {"CRA": TEAL, "CPR-F": "#2B6A79", "CRI": "#5E8C97", "Debênture": "#8A9AA1", "Nota comercial": "#A9BC28",
                     "CDCA": "#174B59", "Cotas de Fiagro": "#8FB3BD", "Cotas de FIDC": "#C9D6DB", "Outros": "#E1E7EA"}
PALETA_FUNDOS = [TEAL, "#A9BC28", "#2B6A79", "#8FB3BD", "#174B59", "#7A8F2A", "#5E8C97", "#C9D6DB", "#3E5F2A", "#B6C8CE"]

# Ícones de traço fino (estilo apresentação institucional)
_ICO = {
    "volume": '<path d="M3 7h18v12H3z"/><path d="M3 10h18"/><circle cx="16.5" cy="14.5" r="1.6"/>',
    "ativos": '<path d="M12 3 3 7.5 12 12l9-4.5L12 3z"/><path d="m3 12 9 4.5 9-4.5"/><path d="m3 16.5 9 4.5 9-4.5"/>',
    "taxa": '<circle cx="12" cy="12" r="9"/><path d="m8.5 15.5 7-7"/><circle cx="9" cy="9" r="1"/><circle cx="15" cy="15" r="1"/>',
    "ipca": '<path d="M3 20h18"/><path d="m4 16 5-5 4 3 7-8"/><path d="M15 6h5v5"/>',
    "concentracao": '<path d="M12 3a9 9 0 1 0 9 9h-9V3z"/><path d="M15 3.5A9 9 0 0 1 20.5 9H15V3.5z"/>',
    "rede": '<circle cx="6" cy="6" r="2.2"/><circle cx="18" cy="6" r="2.2"/><circle cx="12" cy="18" r="2.2"/><path d="M7.8 7.2 10.6 16M16.2 7.2 13.4 16M8.2 6h7.6"/>',
    "alerta": '<path d="M12 3 2 20h20L12 3z"/><path d="M12 10v4"/><circle cx="12" cy="17" r=".6"/>',
    "documento": '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4"/><path d="M9 12h6M9 16h6"/>',
}


def icone(nome, tam=30, cor=None):
    return (f'<svg width="{tam}" height="{tam}" viewBox="0 0 24 24" fill="none" stroke="{cor or TEAL}" stroke-width="1.6" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{_ICO[nome]}</svg>')


st.markdown(
    f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,600;0,8..60,700;1,8..60,400&family=Source+Sans+3:wght@400;500;600;700&display=swap');
html, body, .stApp, button, input, select, textarea {{ font-family: 'Source Sans 3', 'Segoe UI', system-ui, sans-serif; }}
.stApp {{ background: #FFFFFF; color: {INK}; }}
.block-container {{ padding-top: 3.2rem; max-width: 1240px; }}
.serif {{ font-family: 'Source Serif 4', Georgia, serif; }}
/* barra superior: nome em serifa forte, linha fina embaixo */
.barra {{ display: flex; justify-content: space-between; align-items: flex-end; gap: 16px; flex-wrap: wrap; padding: 0 0 16px; }}
.marca {{ font-family: 'Source Serif 4', Georgia, serif; font-size: 30px; font-weight: 700; color: {TEAL}; line-height: 1; letter-spacing: -0.01em; }}
.marca small {{ display: block; font-size: 12.5px; font-weight: 400; letter-spacing: 0.01em; margin-top: 4px; }}
.barra .info {{ font-size: 13px; font-weight: 600; color: {TEAL}; text-transform: uppercase; letter-spacing: 0.1em; }}
/* abertura: bloco azul-petróleo com canto arredondado, título creme em serifa */
.hero {{ display: grid; grid-template-columns: minmax(0, 1fr) 360px; background: {TEAL}; border-top-right-radius: 220px; margin: 4px 0 0; overflow: hidden; }}
.hero.sem-foto {{ grid-template-columns: minmax(0, 1fr); }}
.hero .txt {{ padding: 58px 56px 52px; }}
.hero .regua {{ height: 4px; width: 120px; background: {GOLD_R}; margin: 0 0 26px; }}
.hero h1 {{ font-family: 'Source Serif 4', Georgia, serif; font-size: 54px; font-weight: 700; line-height: 1.08; letter-spacing: -0.015em; color: {CREME}; margin: 0 0 22px; padding: 0; max-width: 820px; }}
.hero .deck {{ font-family: 'Source Serif 4', Georgia, serif; font-size: 21px; line-height: 1.5; color: #FFFFFF; max-width: 720px; margin-bottom: 30px; }}
.hero .foto {{ background-size: cover; background-position: center; min-height: 320px; }}
.pill {{ display: inline-block; font-size: 15px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.08em; text-decoration: none !important;
         padding: 14px 34px; border-radius: 999px; border: 2px solid {TEAL}; color: {TEAL} !important; background: transparent; }}
.pill.lime {{ background: {LIME}; border-color: {LIME}; color: {TEAL} !important; }}
.pill.cheia {{ background: {TEAL}; color: #FFFFFF !important; }}
/* faixa de números: cartões brancos sobre fundo claro */
.faixa {{ background: {MIST}; padding: 34px 34px 30px; margin: 0 0 40px; }}
.stats {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 18px; }}
.stat {{ background: #FFFFFF; border: 1px solid {LINE}; padding: 24px 26px 22px; min-width: 0; }}
.stat .top {{ display: flex; align-items: center; gap: 10px; }}
.stat .l {{ font-size: 13.5px; font-weight: 700; color: {TEAL}; text-transform: uppercase; letter-spacing: 0.1em; line-height: 1.3; }}
.stat .v {{ font-size: 40px; font-weight: 600; color: {TEAL}; line-height: 1.1; margin: 18px 0 10px; letter-spacing: -0.01em; white-space: nowrap; font-variant-numeric: lining-nums; }}
.stat .n {{ font-size: 15px; color: {MUTED}; padding-top: 10px; border-top: 1px solid {LINE}; }}
@media (max-width: 1000px) {{ .stats {{ grid-template-columns: 1fr; }} }}
/* leitura em serifa grande + bloco verde-limão */
.leitura {{ display: grid; grid-template-columns: minmax(0, 1fr) 380px; gap: 44px; margin: 0 0 34px; align-items: start; }}
.lead {{ font-family: 'Source Serif 4', Georgia, serif; font-size: 24px; line-height: 1.55; color: {TEAL}; margin: 0; }}
.painel {{ background: {LIME}; color: {TEAL}; padding: 32px 32px 26px; }}
.painel .t {{ font-family: 'Source Serif 4', Georgia, serif; font-size: 28px; font-weight: 700; margin-bottom: 14px; line-height: 1.15; }}
.painel .i {{ font-family: 'Source Serif 4', Georgia, serif; font-size: 18px; line-height: 1.5; padding: 12px 0; border-top: 1px solid rgba(0,49,63,0.25); }}
.painel .i b {{ font-weight: 700; }}
.painel a {{ color: {TEAL}; }}
@media (max-width: 900px) {{ .leitura, .hero {{ grid-template-columns: 1fr; }} .hero {{ border-top-right-radius: 120px; }} .hero .foto {{ min-height: 180px; }} }}
/* títulos e figuras */
.h2 {{ font-family: 'Source Serif 4', Georgia, serif; font-size: 36px; font-weight: 700; color: {TEAL}; letter-spacing: -0.01em; line-height: 1.15; margin: 52px 0 10px; padding: 0; }}
.fig {{ font-size: 13px; font-weight: 700; color: {TEAL}; text-transform: uppercase; letter-spacing: 0.12em; margin-top: 30px; }}
.figt {{ font-family: 'Source Serif 4', Georgia, serif; font-size: 24px; font-weight: 700; color: {TEAL}; line-height: 1.25; margin-top: 6px; }}
.figs {{ font-size: 15.5px; color: {MUTED}; margin: 4px 0 8px; }}
.src {{ font-size: 12px; color: {MUTED}; margin: -2px 0 20px; }}
.note {{ font-family: 'Source Serif 4', Georgia, serif; font-size: 18px; color: {TEAL}; line-height: 1.6; max-width: 860px; }}
.sumline {{ font-size: 14px; color: {MUTED}; margin: 6px 0 12px; }}
/* abas: caixa alta com espaçamento, sublinhado grosso */
div[data-testid="stTabs"] [data-baseweb="tab-list"] {{ gap: 34px; border-bottom: 1px solid {LINE}; }}
div[data-testid="stTabs"] [role="tab"] p, div[data-testid="stTabs"] [role="tab"] div {{ font-size: 14.5px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.1em; color: {MUTED}; }}
div[data-testid="stTabs"] [role="tab"][aria-selected="true"] p, div[data-testid="stTabs"] [role="tab"][aria-selected="true"] div {{ color: {TEAL}; }}
div[data-testid="stTabs"] [data-baseweb="tab-highlight"] {{ background-color: {TEAL}; height: 4px; }}
/* botões em pílula */
div[data-testid="stDownloadButton"] button, div.stButton > button {{ border-radius: 999px; border: 2px solid {TEAL}; color: {TEAL}; background: #FFFFFF;
    font-size: 12.5px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.08em; padding: 4px 20px; min-height: 34px; }}
div[data-testid="stDownloadButton"] button:hover, div.stButton > button:hover {{ background: {TEAL}; color: #FFFFFF; border-color: {TEAL}; }}
div[data-testid="stDataFrame"] {{ border-top: 2px solid {TEAL}; }}
/* cartões, selos e alertas */
.sc-id {{ font-size: 13px; font-weight: 700; color: {TEAL}; text-transform: uppercase; letter-spacing: 0.1em; }}
.sc-d {{ font-family: 'Source Serif 4', Georgia, serif; font-size: 26px; font-weight: 700; color: {TEAL}; margin: 4px 0 2px; }}
.sc-alias {{ font-size: 14.5px; color: {MUTED}; }}
.sc-meta {{ display: flex; flex-wrap: wrap; gap: 6px; margin: 10px 0 4px; }}
.bdg {{ display: inline-block; font-size: 12px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em; padding: 3px 12px; border: 1.5px solid {TEAL}; border-radius: 999px; color: {TEAL}; background: #FFFFFF; }}
.bdg.hi {{ border-color: {RED}; color: {RED}; }}
.bdg.md {{ background: {PALE_LIME}; }}
.bdg.lo {{ border-color: {LINE}; color: {MUTED}; }}
.alerta {{ display: flex; gap: 14px; align-items: flex-start; background: #FFFFFF; border: 1px solid {LINE}; border-left: 4px solid {RED}; padding: 16px 20px; margin: 22px 0 26px; font-size: 16px; line-height: 1.5; color: {INK}; }}
.alerta a {{ color: {TEAL}; font-weight: 700; }}
.alerta svg {{ flex: 0 0 auto; margin-top: 2px; }}
.trilha {{ font-size: 15px; color: {TEAL}; margin: 22px 0 14px; letter-spacing: 0.06em; }}
.trilha a {{ color: {TEAL}; text-decoration: none; border-bottom: 3px solid {TEAL}; padding-bottom: 2px; }}
.campos {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 0 32px; }}
.campo {{ padding: 14px 0; border-bottom: 1px solid {LINE}; }}
.campo .l {{ font-size: 12.5px; font-weight: 700; color: {TEAL}; text-transform: uppercase; letter-spacing: 0.1em; }}
.campo .v {{ font-size: 16.5px; color: {INK}; margin-top: 4px; }}
@media (max-width: 900px) {{ .campos {{ grid-template-columns: 1fr; }} }}
.kpis {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 16px; background: {MIST}; padding: 22px; margin: 22px 0 32px; }}
.kpi {{ background: #FFFFFF; border: 1px solid {LINE}; padding: 18px 20px; min-width: 0; display: flex; flex-direction: column; }}
.kpi .l {{ font-size: 12.5px; font-weight: 700; color: {TEAL}; text-transform: uppercase; letter-spacing: 0.1em; order: 1; }}
.kpi .v {{ font-size: 30px; font-weight: 600; color: {TEAL}; line-height: 1.15; margin: 10px 0 6px; order: 2; }}
.kpi .n {{ font-size: 13.5px; color: {MUTED}; order: 3; }}
@media (max-width: 1000px) {{ .kpis {{ grid-template-columns: 1fr; }} }}
.rodape {{ margin-top: 56px; padding-top: 16px; border-top: 1px solid {TEAL}; font-size: 13px; color: {MUTED}; }}
@media (max-width: 640px) {{
  .block-container {{ padding: 2.6rem 0.9rem 2rem; }}
  .marca {{ font-size: 24px; }}
  .hero .txt {{ padding: 36px 24px 32px; }}
  .hero h1 {{ font-size: 34px; }}
  .hero .deck {{ font-size: 18px; }}
  .faixa {{ padding: 18px; }}
  .stat .v {{ font-size: 32px; }}
  .lead {{ font-size: 19px; }}
  .h2 {{ font-size: 28px; margin-top: 36px; }}
  .figt {{ font-size: 20px; }}
  div[data-testid="stTabs"] [data-baseweb="tab-list"] {{ gap: 16px; }}
}}
</style>
""",
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------
def norm(s) -> str:
    s = unicodedata.normalize("NFD", "" if s is None else str(s))
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]", "", s.lower())


def num_br(v, dec=0) -> str:
    try:
        if v is None or pd.isna(v):
            return "—"
    except (TypeError, ValueError):
        return "—"
    return f"{float(v):,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def brl(v) -> str:
    if v is None or pd.isna(v):
        return "—"
    # textos e indicadores: escala automática (tabelas usam R$ mil)
    a = abs(v)
    if a >= 1e9:
        return f"R$ {num_br(v / 1e9, 2)} bi"
    if a >= 1e6:
        return f"R$ {num_br(v / 1e6, 1)} mi"
    if a >= 1e3:
        return f"R$ {num_br(v / 1e3, 0)} mil"
    return f"R$ {num_br(v, 0)}"


def taxa_txt(v, idx="CDI+") -> str:
    if v is None or pd.isna(v):
        return "—"
    return {"CDI+": f"CDI + {num_br(v, 2)}%", "IPCA+": f"IPCA + {num_br(v, 2)}%", "%CDI": f"{num_br(v, 1)}% do CDI",
            "Pré": f"{num_br(v, 2)}% a.a."}.get(idx, f"{num_br(v, 2)}%")


def para_numero(v) -> float:
    """Aceita 99055355.7, '99.055.355,70', 'R$ 1.234,56', '3,80%'."""
    if v is None or (isinstance(v, float) and np.isnan(v)):
        return np.nan
    if isinstance(v, (int, float, np.number)):
        return float(v)
    s = re.sub(r"[^\d,.\-]", "", str(v))
    if not s:
        return np.nan
    if "," in s and "." in s:
        s = s.replace(".", "").replace(",", ".") if s.rfind(",") > s.rfind(".") else s.replace(",", "")
    elif "," in s:
        s = s.replace(",", ".")
    elif s.count(".") > 1:
        s = s.replace(".", "")
    try:
        return float(s)
    except ValueError:
        return np.nan


def indexador_de(txt) -> str:
    n = norm(txt)
    if not n or n in ("na", "nan"):
        return "Sem indexador"
    if "ipca" in n:
        return "IPCA+"
    if "pct" in n or "%" in str(txt) and "cdi" in n:
        return "%CDI"
    if "cdi" in n or n == "di":
        return "CDI+"
    if "pre" in n:
        return "Pré"
    return str(txt).strip()


PREFIXOS = [("cprf", "CPR-F"), ("cpr", "CPR-F"), ("cra", "CRA"), ("cri", "CRI"), ("debenture", "Debênture"), ("fidc", "Cotas de FIDC"),
            ("fiagro", "Cotas de Fiagro"), ("cdca", "CDCA"), ("nc", "Nota comercial"), ("notacomercial", "Nota comercial")]


def instrumento_de(ativo) -> str:
    primeira = norm(str(ativo).split(" ")[0])
    for pre, nome in PREFIXOS:
        if primeira == pre:
            return nome
    return "Outros"


def devedor_de(ativo) -> str:
    """'CRA Languiru II 2S' -> 'Languiru'; 'FIDC Agroforte - Sênior' -> 'Agroforte'."""
    d = re.sub(r"^(CRA|CRI|CPR-F|CPRF|CPR|Debênture|Debenture|FIDC|FIAGRO|CDCA|NC)\s+", "", str(ativo).strip(), flags=re.I)
    d = re.split(r"\s+-\s+", d)[0]
    d = re.sub(r"(\s+(I{1,3}|IV|V|VI{0,3}|IX|X|\d+[ªa]?\s*S(érie)?|\d+S|S[eê]nior|Mezanino|Sub(ordinada)?))+$", "", d, flags=re.I)
    return d.strip() or str(ativo)


COLUNAS = {
    "fundo": ["fundo", "carteira", "veiculo", "ticker"],
    "ativo": ["ativo", "nomedoativo", "papel", "operacao"],
    "codigo": ["codigoativo", "codigo", "cetip", "codigob3", "isin"],
    "valor": ["valor", "valorrs", "posicao", "saldo", "financeiro"],
    "instrumento": ["tipoativo", "instrumento", "tipo"],
    "devedor": ["devedor"],
    "ltv": ["ltv"],
    "indexador": ["indexador", "index", "remuneracao"],
    "taxa": ["cupom", "coupon", "taxa", "taxaaa", "spread"],
    "segmento": ["segmento", "setor"],
    "vencimento": ["vencimento", "datadevencimento"],
    "duration": ["duration", "durationanos", "prazo"],
    "rating": ["rating"],
    "mes": ["mes", "mesref", "mesreferencia", "data", "database", "referencia"],
    "gestora": ["gestora", "gestor"],
    "pct_pl": ["pl", "dopl", "pctpl", "percentualpl", "percentualdopl"],
}


def mapear_colunas(cols) -> dict:
    out = {}
    for campo, chaves in COLUNAS.items():
        for c in cols:
            if norm(c) in chaves and c not in out.values():
                out[campo] = c
                break
    return out


@st.cache_data(show_spinner=False)
def ler_planilha(conteudo: bytes | None) -> pd.DataFrame:
    fonte_ = io.BytesIO(conteudo) if conteudo else ARQUIVO
    try:
        return pd.read_excel(fonte_, sheet_name="Carteira", dtype={"Codigo": str, "Vencimento": str, "Mes_Ref": str})
    except ValueError:
        return pd.read_excel(io.BytesIO(conteudo) if conteudo else ARQUIVO)


COL_FUNDOS = {
    "fundo": ["fundo", "ticker", "codigo"], "nome": ["nome", "nomefundo", "nomedofundo", "razaosocial"], "gestora": ["gestora", "gestor"],
    "base": ["mesref", "database", "datadebase", "base", "mes", "referencia"], "pl": ["plrs", "pl", "plrmilhoes", "plrsmilhoes", "patrimonioliquido", "patrimonioliquidors", "patrimonio"],
    "caixa": ["caixa", "caixadopl", "caixapl", "caixa%"],
}


@st.cache_data(show_spinner=False)
def ler_fundos(conteudo: bytes | None) -> pd.DataFrame:
    """Dados de cada fundo (PL, gestora, data-base, caixa), só da aba "Fundos" da própria planilha. Sem a aba, os campos ficam em branco."""
    bruto = None
    try:
        bruto = pd.read_excel(io.BytesIO(conteudo) if conteudo else ARQUIVO, sheet_name="Fundos")
    except Exception:
        bruto = None
    if bruto is None or bruto.empty:
        return pd.DataFrame()
    mp = {}
    for campo, chaves in COL_FUNDOS.items():
        for c in bruto.columns:
            if norm(c) in chaves and c not in mp.values():
                mp[campo] = c
                break
    if "fundo" not in mp or "pl" not in mp:
        return pd.DataFrame()
    f = pd.DataFrame({"Fundo": bruto[mp["fundo"]].astype(str).str.strip()})
    f["Nome"] = bruto[mp["nome"]].astype(str).replace({"nan": ""}) if "nome" in mp else ""
    f["Gestora"] = bruto[mp["gestora"]].astype(str).replace({"nan": ""}) if "gestora" in mp else ""
    f["Base"] = bruto[mp["base"]].astype(str).replace({"nan": ""}) if "base" in mp else ""
    pl = bruto[mp["pl"]].map(para_numero)
    # PL informado em R$ milhões (ex.: 2.164,5) ou em reais: abaixo de 1 milhão, considera milhões
    f["PL"] = np.where(pl < 1e6, pl * 1e6, pl)
    cx = bruto[mp["caixa"]].map(para_numero) if "caixa" in mp else pd.Series(np.nan, index=bruto.index)
    if cx.notna().any() and cx.dropna().abs().median() < 1:
        cx = cx * 100
    f["Caixa"] = cx
    return f[f["Fundo"].str.len() > 0].drop_duplicates("Fundo").reset_index(drop=True)


def preparar(bruto: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    mp = mapear_colunas(bruto.columns)
    faltam = [c for c in ["fundo", "ativo", "valor"] if c not in mp]
    if faltam:
        raise ValueError("A planilha precisa das colunas Fundo, Ativo e Valor. Não encontrei: " + ", ".join(faltam) + ".")
    df = pd.DataFrame({
        "Fundo": bruto[mp["fundo"]].astype(str).str.strip(),
        "Ativo": bruto[mp["ativo"]].astype(str).str.strip(),
        "Codigo": bruto[mp["codigo"]].astype(str).str.strip().replace({"nan": "", "-": "", "None": ""}) if "codigo" in mp else "",
        "Valor": bruto[mp["valor"]].map(para_numero),
    })
    df["Indexador"] = bruto[mp["indexador"]].map(indexador_de) if "indexador" in mp else "Sem indexador"
    if "taxa" in mp:
        t = bruto[mp["taxa"]].map(para_numero)
        # Excel guarda 3,80% como 0,038: se a mediana estiver abaixo de 1, a coluna está em fração
        if t.dropna().abs().median() < 1:
            t = t * 100
        df["Taxa"] = t
    else:
        df["Taxa"] = np.nan
    df.loc[df["Indexador"] == "Sem indexador", "Taxa"] = np.nan
    # "CDI" com taxa acima de 30 é percentual do CDI (ex.: 104% do CDI), não spread
    df.loc[(df["Indexador"] == "CDI+") & (df["Taxa"] > 30), "Indexador"] = "%CDI"
    if "instrumento" in mp:
        ti = bruto[mp["instrumento"]].astype(str).str.strip().replace({"Cota de Fiagro": "Cotas de Fiagro", "Cota de FIDC": "Cotas de FIDC", "nan": ""})
        df["Instrumento"] = np.where(ti != "", ti, df["Ativo"].map(instrumento_de))
    else:
        df["Instrumento"] = df["Ativo"].map(instrumento_de)
    dv = bruto[mp["devedor"]].astype(str).str.strip().replace({"nan": "", "None": ""}) if "devedor" in mp else pd.Series("", index=bruto.index)
    df["Devedor"] = np.where(dv != "", dv, df["Ativo"].map(devedor_de))
    df["LTV"] = bruto[mp["ltv"]].map(para_numero) * (100 if bruto[mp["ltv"]].map(para_numero).dropna().median() < 1.5 else 1) if "ltv" in mp else np.nan
    df["Segmento"] = bruto[mp["segmento"]].fillna("").astype(str).str.strip().replace({"nan": "", "None": ""}) if "segmento" in mp else ""
    df["Vencimento"] = pd.to_datetime(bruto[mp["vencimento"]].astype(str).str[:10], errors="coerce") if "vencimento" in mp else pd.NaT
    df["Duration"] = bruto[mp["duration"]].map(para_numero) if "duration" in mp else np.nan
    df["Rating"] = bruto[mp["rating"]].astype(str).replace({"nan": ""}) if "rating" in mp else ""
    df["Mes"] = bruto[mp["mes"]].astype(str).str[:7] if "mes" in mp else ""
    df["Gestora"] = bruto[mp["gestora"]].astype(str).str.strip().replace({"nan": ""}) if "gestora" in mp else ""
    pp = bruto[mp["pct_pl"]].map(para_numero) if "pct_pl" in mp else pd.Series(np.nan, index=bruto.index)
    if pp.notna().any() and pp.dropna().abs().median() < 0.5:
        pp = pp * 100
    df["PctPL"] = pp
    df = df[(df["Ativo"] != "") & (df["Ativo"].str.lower() != "nan") & df["Valor"].notna() & (df["Valor"] > 0)]
    df = df[~df["Ativo"].map(norm).str.startswith(("total", "caixa", "patrimonio", "rendimentos")) & (df["Instrumento"] != "Caixa")]
    return df.reset_index(drop=True), mp


def media_pond(d: pd.DataFrame, col="Taxa"):
    x = d[d[col].notna()]
    return float((x[col] * x["Valor"]).sum() / x["Valor"].sum()) if len(x) and x["Valor"].sum() > 0 else None


def dispersao(d: pd.DataFrame, por: str) -> pd.DataFrame:
    out = []
    for g, x in d[d["Taxa"].notna()].groupby(por):
        out.append({por: g, "Ativos": len(x), "Volume": x["Valor"].sum(), "Mínimo": x["Taxa"].min(), "Média ponderada": media_pond(x),
                    "Mediana": x["Taxa"].median(), "Máximo": x["Taxa"].max()})
    return pd.DataFrame(out).sort_values("Volume", ascending=False) if out else pd.DataFrame()


def operacoes(d: pd.DataFrame) -> pd.DataFrame:
    """Agrupa o mesmo ativo em todos os fundos: pelo código; sem código, pelo nome normalizado."""
    x = d.copy()
    x["Chave"] = np.where(x["Codigo"].astype(str).str.len() > 3, x["Codigo"].astype(str).str.upper(), x["Ativo"].map(norm))
    linhas = []
    for k, g in x.groupby("Chave"):
        idx = g.groupby("Indexador")["Valor"].sum().idxmax()
        gi = g[g["Indexador"] == idx]
        linhas.append({"Chave": k, "Ativo": g.loc[g["Valor"].idxmax(), "Ativo"], "Devedor": g["Devedor"].iloc[0], "Codigo": g["Codigo"].iloc[0],
                       "Instrumento": g["Instrumento"].iloc[0], "Indexador": idx, "Taxa": media_pond(gi),
                       "Volume": g["Valor"].sum(), "Nº fundos": g["Fundo"].nunique(), "Fundos": ", ".join(sorted(g["Fundo"].unique()))})
    return pd.DataFrame(linhas)


def rank_view(r: pd.DataFrame, total: float, curto=False, com_fundo=False) -> pd.DataFrame:
    cod = r["Codigo"].astype(str).str.strip().replace({"": "—", "nan": "—", "None": "—"})
    v = pd.DataFrame({"#": r["#"], "Operação": r["Ativo"], "Código": cod, "Instrumento": r["Instrumento"],
                      "Taxa": [taxa_txt(t, i) for t, i in zip(r["Taxa"], r["Indexador"])],
                      "Volume": (r["Volume"] / 1e3).round(0), "% do total": (r["Volume"] / total * 100).round(2), "Fundos": r["Fundos"]})
    if curto:
        v = v.drop(columns=["Instrumento", "% do total", "Fundos"])
        v["Operação"] = v["Operação"].str.replace(r"^(CRA|CRI|CPR-F|CPR|Debênture|FIDC|FIAGRO|CDCA|NC)\s+", "", regex=True)
    if com_fundo:
        # rankings de taxa: o fundo que detém a operação no lugar da numeração
        v = v.drop(columns=[c for c in ["#", "Fundos"] if c in v.columns])
        v.insert(2, "Fundo", r["Fundos"].values)
    return v


def RANK_CFG(total, vmax, idx=None):
    return {
        "#": st.column_config.NumberColumn("#", width=32 if COMPACTO else 40),
        "Operação": st.column_config.TextColumn("Operação", width=135 if COMPACTO else "medium"),
        "Taxa": st.column_config.TextColumn("Taxa", width=95 if COMPACTO else None),
        "Volume": st.column_config.NumberColumn("R$ mil" if COMPACTO else "Volume (R$ mil)", format="localized", width=75 if COMPACTO else None),
        "% do total": st.column_config.NumberColumn("% do total", format="%.2f%%"),
        "Fundos": st.column_config.TextColumn("Fundos", width="medium"),
        "Fundo": st.column_config.TextColumn("Fundo", width=80 if COMPACTO else "small"),
        "Código": st.column_config.TextColumn("Código", width=105 if COMPACTO else "small"),
    }


def hhi(valores: pd.Series) -> float:
    s = valores / valores.sum()
    return float((s ** 2).sum() * 10000)


def estilo(fig, altura=380, legenda=True):
    if COMPACTO:
        altura = max(260, int(altura * 0.75))
    fig.update_layout(
        template="simple_white", height=altura, separators=",.", margin=dict(l=4, r=8, t=10, b=4) if COMPACTO else dict(l=8, r=16, t=10, b=8),
        font=dict(family="Source Sans 3, Segoe UI, sans-serif", size=11 if COMPACTO else 13, color=TEAL), dragmode=False,
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", showlegend=legenda,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, title=None),
        hoverlabel=dict(bgcolor="white", font_size=13),
    )
    fig.update_xaxes(showgrid=False, linecolor=LINE, tickfont=dict(color=MUTED), fixedrange=True)
    fig.update_yaxes(showgrid=True, gridcolor="#EDF1F5", linecolor=LINE, tickfont=dict(color=MUTED), fixedrange=True)
    fig.update_traces(selector=dict(type="bar"), marker_line_width=0)
    return fig


def mostrar(fig, dados: pd.DataFrame | None = None, nome: str = "grafico"):
    """Mostra o gráfico com o botão de baixar imagem (canto superior direito) e, se houver, os dados em Excel."""
    cfg = {"displaylogo": False, "modeBarButtons": [["toImage"]],
           "toImageButtonOptions": {"format": "png", "filename": f"monitor_{nome}", "scale": 2}}
    try:
        st.plotly_chart(fig, width="stretch", config=cfg, key=f"g_{nome}")
    except TypeError:
        st.plotly_chart(fig, use_container_width=True, config=cfg, key=f"g_{nome}")
    if dados is not None and len(dados):
        buf = io.BytesIO()
        dados.to_excel(buf, index=False, sheet_name="dados")
        st.download_button("Baixar dados (Excel)", buf.getvalue(), file_name=f"monitor_{nome}.xlsx", key=f"dl_{nome}",
                           mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")


def legenda_fig(n, titulo, sub=""):
    st.markdown(f'<div class="fig">Figura {n}</div><div class="figt">{titulo}</div>' + (f'<div class="figs">{sub}</div>' if sub else ""), unsafe_allow_html=True)


def fonte(txt="carteiras informadas nos relatórios de gestão dos fundos."):
    st.markdown(f'<div class="src">Fonte: {txt}</div>', unsafe_allow_html=True)


def tabela(df, **kw):
    try:
        st.dataframe(df, hide_index=True, width="stretch", **kw)
    except TypeError:
        st.dataframe(df, hide_index=True, use_container_width=True, **kw)


# ---------------------------------------------------------------------------
# Dados
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### Base de dados")
    origem = st.radio("Origem", ["Planilha do repositório", "Enviar outra planilha"], label_visibility="collapsed")
    conteudo = None
    if origem == "Enviar outra planilha":
        up = st.file_uploader("Planilha (.xlsx)", type=["xlsx", "xls"])
        if up is None:
            st.info("Envie uma planilha com as colunas Fundo, Ativo e Valor.")
            st.stop()
        conteudo = up.getvalue()

try:
    df_all, mapa = preparar(ler_planilha(conteudo))
    fundos_info = ler_fundos(conteudo)
except FileNotFoundError:
    st.error(f"Não encontrei o arquivo {ARQUIVO} no repositório. Confira o nome do arquivo ou envie a planilha pela barra lateral.")
    st.stop()
except Exception as e:
    st.error(f"Não foi possível ler a planilha: {e}")
    st.stop()

if df_all.empty:
    st.warning("A planilha não tem linhas com Fundo, Ativo e Valor preenchidos.")
    st.stop()

# ---------------------------------------------------------------------------
# Filtros
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### Filtros")
    fundos_disp = sorted(df_all["Fundo"].unique())
    fundos = st.multiselect("Fundos", fundos_disp, default=fundos_disp)
    idx_disp = [i for i in ["CDI+", "IPCA+", "%CDI", "Pré"] if i in set(df_all["Indexador"])] + sorted(set(df_all["Indexador"]) - {"CDI+", "IPCA+", "%CDI", "Pré"})
    idxs = st.multiselect("Indexador", idx_disp, default=idx_disp)
    inst_disp = sorted(df_all["Instrumento"].unique())
    insts = st.multiselect("Instrumento", inst_disp, default=inst_disp)
    segs = []
    if (df_all["Segmento"] != "").any():
        seg_disp = sorted(s for s in df_all["Segmento"].unique() if s)
        segs = st.multiselect("Segmento", seg_disp, default=seg_disp)
    busca = st.text_input("Buscar ativo, devedor ou código")
    COMPACTO = st.toggle("Modo celular (tabelas e gráficos enxutos)", value=COMPACTO, help="Ligado automaticamente quando o app é aberto no celular.")
    st.markdown("---")
    with st.expander("Como enriquecer a planilha"):
        st.markdown(
            "**Fundos:** patrimônio líquido, gestora e data-base vêm da aba **Fundos** da planilha. "
            "As fichas de cada CRA usam as abas **CRA, Fluxo, Partes, Garantias, Imoveis e Despesas**.\n\n"
            "Além de **Fundo, Ativo, Codigo_Ativo, Valor, Indexador e Cupom**, o painel usa, se existirem, as colunas "
            "**Segmento** (produtor, cooperativa, distribuidora…), **Vencimento**, **Duration**, **Rating** e **Mes** "
            "(mês de referência da carteira, AAAA-MM). Com elas aparecem as análises por setor, por prazo e a evolução mensal."
        )

df = df_all[df_all["Fundo"].isin(fundos) & df_all["Indexador"].isin(idxs) & df_all["Instrumento"].isin(insts)]
if segs:
    df = df[df["Segmento"].isin(segs) | (df["Segmento"] == "")]
if busca:
    nb = norm(busca)
    df = df[df["Ativo"].map(norm).str.contains(nb) | df["Devedor"].map(norm).str.contains(nb) | df["Codigo"].map(norm).str.contains(nb)]

tem_seg = (df["Segmento"] != "").any()
tem_venc = df["Vencimento"].notna().any() or df["Duration"].notna().any()
_todos_fundos = sorted(df_all["Fundo"].unique())
CORES_FUNDO = {f: PALETA_FUNDOS[i % len(PALETA_FUNDOS)] for i, f in enumerate(_todos_fundos)}
GESTORA = dict(zip(fundos_info["Fundo"], fundos_info["Gestora"])) if len(fundos_info) else {}
for _f, _g in df_all[df_all["Gestora"] != ""].groupby("Fundo")["Gestora"].first().items():
    GESTORA.setdefault(_f, _g)
BASE = dict(zip(fundos_info["Fundo"], fundos_info["Base"])) if len(fundos_info) else {}
PL_FUNDO = dict(zip(fundos_info["Fundo"], fundos_info["PL"])) if len(fundos_info) else {}

# ---------------------------------------------------------------------------
# Documentos das emissões e fichas em camadas (CRA e devedor)
# ---------------------------------------------------------------------------
from urllib.parse import urlencode


@st.cache_data(show_spinner=False)
def ler_docs(conteudo: bytes | None) -> dict:
    texto = {c: str for c in ["Matricula", "Codigo_IF", "CPF_CNPJ", "CNPJ_CPF_Devedor"]}
    try:
        abas = pd.read_excel(io.BytesIO(conteudo) if conteudo else ARQUIVO, sheet_name=None, dtype=texto)
    except Exception:
        abas = {}
    out = {}
    for nome in ["CRA", "Fluxo", "Partes", "Garantias", "Imoveis", "Despesas"]:
        out[nome] = abas.get(nome, pd.DataFrame()).dropna(how="all").reset_index(drop=True)
    for c in ["Data_Emissao", "Data_Vencimento"]:
        if c in out["CRA"]:
            out["CRA"][c] = pd.to_datetime(out["CRA"][c], errors="coerce")
    if "Data_Pagamento" in out["Fluxo"]:
        out["Fluxo"]["Data_Pagamento"] = pd.to_datetime(out["Fluxo"]["Data_Pagamento"], errors="coerce")
    for nome, cols in {"Fluxo": ["Pct_Amortizacao"], "Despesas": ["Valor_RS"], "CRA": ["Taxa_aa", "Valor_Total_RS", "Quantidade", "Valor_Unitario_RS", "Sacas_60kg"]}.items():
        for c in cols:
            if c in out[nome]:
                out[nome][c] = pd.to_numeric(out[nome][c], errors="coerce")
    return out


DOCS = ler_docs(conteudo)
CRA_DOC = DOCS["CRA"].set_index("Codigo_IF") if len(DOCS["CRA"]) else pd.DataFrame()
MOSTRAR_CPF_COMPLETO = False


def vazio(v) -> bool:
    if v is None or v is pd.NaT:
        return True
    if isinstance(v, float) and np.isnan(v):
        return True
    return isinstance(v, str) and v.strip() in ("", "nan", "None", "NaT")


def link(**p) -> str:
    return "?" + urlencode({k: str(v) for k, v in p.items() if v is not None})


def ir(**p):
    st.query_params.clear()
    for k, v in p.items():
        st.query_params[k] = v
    st.rerun()


def situacao(cod) -> str:
    if cod in CRA_DOC.index and not vazio(CRA_DOC.loc[cod].get("Situacao")):
        return str(CRA_DOC.loc[cod, "Situacao"])
    return ""


def mascara(doc) -> str:
    if vazio(doc):
        return "—"
    d = str(doc)
    m = re.match(r"^(\d{3})\.(\d{3})\.(\d{3})-(\d{2})$", d)
    return d if (MOSTRAR_CPF_COMPLETO or not m) else f"***.{m.group(2)}.{m.group(3)}-**"


def data_br(v) -> str:
    return "—" if vazio(v) else pd.Timestamp(v).strftime("%d/%m/%Y")


def tabela_nav(dfv, destinos, chave, **kw):
    """Tabela nativa em que marcar uma linha abre a ficha correspondente."""
    try:
        ev = st.dataframe(dfv, hide_index=True, width="stretch", on_select="rerun", selection_mode="single-row", key=f"nav_{chave}", **kw)
        rows = ev.selection.rows if ev and ev.selection else []
        if rows and destinos[rows[0]]:
            ir(**destinos[rows[0]])
    except TypeError:
        tabela(dfv, **kw)


def kpis_html(itens):
    st.markdown('<div class="kpis">' + "".join(f'<div class="kpi"><div class="l">{l}</div><div class="v">{v}</div><div class="n">{n}</div></div>'
                                               for l, v, n in itens) + "</div>", unsafe_allow_html=True)


def campos_html(pares):
    st.markdown('<div class="campos">' + "".join(f'<div class="campo"><div class="l">{l}</div><div class="v">{"—" if vazio(v) else v}</div></div>'
                                                for l, v in pares) + "</div>", unsafe_allow_html=True)


def trilha(*itens):
    st.markdown('<div class="trilha">' + "  ›  ".join(f'<a href="{h}" target="_self">{r}</a>' if h else r for r, h in itens) + "</div>",
                unsafe_allow_html=True)


def ficha_cra(cod):
    pos = df_all[df_all["Codigo"] == cod]
    tem = cod in CRA_DOC.index
    if pos.empty and not tem:
        st.warning("Ativo não encontrado.")
        return
    nome = CRA_DOC.loc[cod, "Nome_Ativo"] if tem else pos.iloc[0]["Ativo"]
    trilha(("Monitor", link()), (str(nome), None))
    if not tem:
        a = pos.iloc[0]
        st.markdown(f'<div class="figt" style="font-size:26px">{nome}</div><div class="figs">{cod} · documentos da emissão ainda não carregados</div>', unsafe_allow_html=True)
        campos_html([("Instrumento", a["Instrumento"]), ("Taxa informada", taxa_txt(a["Taxa"], a["Indexador"])), ("Devedor", a["Devedor"]),
                     ("Setor", a["Segmento"] or "—"), ("Vencimento", data_br(a["Vencimento"]) if not vazio(a["Vencimento"]) else "—"), ("Fundos", ", ".join(sorted(pos["Fundo"].unique())))])
    else:
        c = CRA_DOC.loc[cod]
        dev = c["Devedor"]
        st.markdown(f'<div class="sc-id">CRA · {cod} · {c["Securitizadora"]}</div><div class="figt" style="font-size:28px">{nome}</div>'
                    f'<div class="figs">Devedor: <a href="{link(v="devedor", d=dev)}" target="_self"><b>{dev}</b></a>'
                    + (f' · {c["Grupo_Economico"]}' if not vazio(c.get("Grupo_Economico")) else "") + "</div>", unsafe_allow_html=True)
        if "vencido" in norm(situacao(cod)):
            dias = (pd.Timestamp.today().normalize() - pd.Timestamp(c["Data_Vencimento"])).days
            st.markdown(f'<div class="alerta">{icone("alerta", 22, RED)}<div><b>{c["Situacao"]}.</b> Vencimento em {data_br(c["Data_Vencimento"])}, há {dias} dias. '
                        f'Fonte: {c.get("Fonte_Situacao")}.</div></div>',
                        unsafe_allow_html=True)
        prazo = (pd.Timestamp(c["Data_Vencimento"]) - pd.Timestamp(c["Data_Emissao"])).days / 365.25
        kpis_html([("Valor da emissão", brl(c["Valor_Total_RS"]), f"{num_br(c.get('Quantidade'))} CRA de {brl(c.get('Valor_Unitario_RS'))}"),
                   ("Remuneração", taxa_txt(c["Taxa_aa"] * 100, indexador_de(c["Indexador"])), "na emissão"),
                   ("Emissão", data_br(c["Data_Emissao"]), f"prazo de {num_br(prazo, 1)} anos"), ("Vencimento", data_br(c["Data_Vencimento"]), situacao(cod) or ""),
                   ("Nos fundos da base", brl(pos["Valor"].sum()), f"{pos['Fundo'].nunique()} fundo(s)"), ("Classe", c.get("Classe") or "—", f"série {c.get('Serie')}")])
        st.markdown('<div class="h2">Características</div>', unsafe_allow_html=True)
        campos_html([("Securitizadora", c["Securitizadora"]), ("Emissão", f"{c.get('Numero_Emissao')} emissão, série {c.get('Serie')}"),
                     ("Lastro", c.get("Lastro_Identificacao") or c.get("Tipo_Lastro")),
                     ("Produto", f"{c.get('Produto')}, {num_br(c.get('Sacas_60kg'))} sacas" if not vazio(c.get("Produto")) else "—"), ("Safras", c.get("Safras")),
                     ("Remuneração", c.get("Remuneracao_Texto")), ("Agente fiduciário", c.get("Agente_Fiduciario")), ("Coordenador líder", c.get("Coordenador_Lider")),
                     ("Custodiante", c.get("Custodiante")), ("Escriturador", c.get("Escriturador")), ("Auditor", c.get("Auditor")), ("Fonte", c.get("Fonte"))])
        f = DOCS["Fluxo"][DOCS["Fluxo"]["Codigo_IF"] == cod].sort_values("Parcela") if len(DOCS["Fluxo"]) else pd.DataFrame()
        if len(f):
            saldo, am, sal = 1.0, [], []
            for p in f["Pct_Amortizacao"].fillna(0):
                a_ = saldo * float(p)
                saldo -= a_
                am.append(a_ * 100)
                sal.append(saldo * 100)
            f = f.assign(Amort=am, Saldo=sal)
            fa = f[f["Amort"] > 0]
            legenda_fig(1, f"{num_br(fa['Amort'].iloc[-1], 0)}% do valor ficou para o último pagamento",
                        "Cronograma: amortizações em % do valor original e saldo devedor previsto. Tracejado: hoje")
            fig = go.Figure()
            fig.add_bar(x=fa["Data_Pagamento"], y=fa["Amort"], name="Amortização", marker_color=GOLD, width=1000 * 3600 * 24 * 40,
                        text=[f"{num_br(v, 1)}%" for v in fa["Amort"]], textposition="outside", cliponaxis=False)
            fig.add_scatter(x=f["Data_Pagamento"], y=f["Saldo"], name="Saldo devedor previsto", mode="lines", line=dict(color=INK, width=2, shape="hv"))
            fig.add_vline(x=pd.Timestamp.today().normalize().timestamp() * 1000, line=dict(color=MUTED, dash="dash", width=1))
            fig.update_yaxes(ticksuffix="%", range=[0, 112], title=None)
            mostrar(estilo(fig, 340), f[["Parcela", "Data_Pagamento", "Amort", "Saldo"]].rename(columns={"Amort": "Amortizado (% do original)", "Saldo": "Saldo (% do original)"}),
                    f"cronograma_{cod}")
            fonte(f"{f['Fonte'].iloc[0]}.")
        g = DOCS["Garantias"][DOCS["Garantias"]["Codigo_IF"] == cod] if len(DOCS["Garantias"]) else pd.DataFrame()
        im = DOCS["Imoveis"][DOCS["Imoveis"]["Codigo_IF"] == cod] if len(DOCS["Imoveis"]) else pd.DataFrame()
        if len(g) or len(im):
            st.markdown('<div class="h2">Garantias e imóveis</div>', unsafe_allow_html=True)
        if len(g):
            tabela(g[["Tipo_Garantia", "Descricao", "Garantidores"]].rename(columns={"Tipo_Garantia": "Garantia", "Descricao": "Descrição"}))
        if len(im):
            st.markdown(f'<p class="note">{len(im)} matrículas: {(im["Lavoura"] == "S").sum()} com lavoura, {(im["Alienado_Fiduciariamente"] == "S").sum()} em alienação '
                        f'fiduciária, {((im["Lavoura"] == "S") & (im["Alienado_Fiduciariamente"] == "S")).sum()} nas duas condições.</p>', unsafe_allow_html=True)
            tabela(pd.DataFrame({"Matrícula": im["Matricula"], "Cartório": im["Cartorio"], "Comarca": im["Municipio_Comarca"] + "/" + im["UF"],
                                 "Lavoura": im["Lavoura"].map({"S": "Sim", "N": "Não"}), "Alienação fiduciária": im["Alienado_Fiduciariamente"].map({"S": "Sim", "N": "Não"})}))
        p = DOCS["Partes"][DOCS["Partes"]["Codigo_IF"] == cod] if len(DOCS["Partes"]) else pd.DataFrame()
        if len(p):
            st.markdown('<div class="h2">Partes</div>', unsafe_allow_html=True)
            tabela_nav(pd.DataFrame({"Papel": p["Papel"], "Nome": p["Nome"], "CPF/CNPJ": p["CPF_CNPJ"].map(mascara),
                                     "Local": [f"{m}/{u}" if not vazio(m) else "—" for m, u in zip(p["Municipio"], p["UF"])]}),
                       [{"v": "devedor", "d": dev} if pp in ("Devedora", "Avalista", "Garantidor") else None for pp in p["Papel"]], f"prt_{cod}")
            fonte("termo de securitização. Marque devedora, avalista ou garantidor para abrir a ficha do devedor.")
        d = DOCS["Despesas"][DOCS["Despesas"]["Codigo_IF"] == cod] if len(DOCS["Despesas"]) else pd.DataFrame()
        if len(d):
            anual, flat = d.loc[d["Tipo"] == "Anual", "Valor_RS"].sum(), d.loc[d["Tipo"] == "Flat", "Valor_RS"].sum()
            st.markdown(f'<p class="note"><b>Custo da estrutura:</b> {brl(anual)} por ano ({num_br(anual / c["Valor_Total_RS"] * 100, 2)}% da emissão) e {brl(flat)} na emissão.</p>',
                        unsafe_allow_html=True)
    if len(pos):
        st.markdown('<div class="h2">Posição nos fundos</div>', unsafe_allow_html=True)
        tabela(pd.DataFrame({"Fundo": pos["Fundo"], "Valor": (pos["Valor"] / 1e3).round(0), "% do PL": pos["PctPL"].round(2),
                             "Taxa informada": [taxa_txt(t, i) for t, i in zip(pos["Taxa"], pos["Indexador"])]}),
               column_config={"Valor": st.column_config.NumberColumn("Valor (R$ mil)", format="localized"), "% do PL": st.column_config.NumberColumn(format="%.2f%%")})
        fonte()


def ficha_devedor(dev):
    cods = list(DOCS["CRA"].loc[DOCS["CRA"]["Devedor"] == dev, "Codigo_IF"]) if len(DOCS["CRA"]) else []
    ops = df_all[(df_all["Devedor"] == dev) | df_all["Codigo"].isin(cods)].sort_values("Valor", ascending=False)
    if ops.empty:
        st.warning("Devedor não encontrado.")
        return
    trilha(("Monitor", link()), (dev, None))
    grupo = DOCS["CRA"].loc[DOCS["CRA"]["Devedor"] == dev, "Grupo_Economico"].dropna() if cods else pd.Series(dtype=str)
    st.markdown(f'<div class="sc-id">Devedor</div><div class="figt" style="font-size:28px">{dev}</div>'
                + (f'<div class="figs">{grupo.iloc[0]} (agrupamento a confirmar)</div>' if len(grupo) else ""), unsafe_allow_html=True)
    kpis_html([("Nos fundos da base", brl(ops["Valor"].sum()), f"{ops['Fundo'].nunique()} fundo(s)"), ("Operações", str(ops["Codigo"].nunique()), "ativos distintos"),
               ("Taxa média", taxa_txt(media_pond(ops), ops["Indexador"].mode().iloc[0]), "ponderada pelo valor"), ("Emissões com documentos", str(len(cods)), "")])
    st.markdown('<div class="h2">Onde este devedor toma crédito</div>', unsafe_allow_html=True)
    lin = []
    for _, r in ops.iterrows():
        c = CRA_DOC.loc[r["Codigo"]] if r["Codigo"] in CRA_DOC.index else None
        lin.append({"Operação": r["Ativo"], "Código": r["Codigo"], "Fundo": r["Fundo"], "Emissão": data_br(c["Data_Emissao"]) if c is not None else "—",
                    "Volume emitido": round(c["Valor_Total_RS"] / 1e3) if c is not None else None, "Posição": round(r["Valor"] / 1e3),
                    "Taxa": taxa_txt(r["Taxa"], r["Indexador"]), "Vencimento": data_br(c["Data_Vencimento"]) if c is not None else "—", "Situação": situacao(r["Codigo"])})
    tabela_nav(pd.DataFrame(lin), [{"v": "cra", "id": c} for c in ops["Codigo"]], f"ops_{norm(dev)}",
               column_config={"Volume emitido": st.column_config.NumberColumn("Volume emitido (R$ mil)", format="localized"),
                              "Posição": st.column_config.NumberColumn("Posição (R$ mil)", format="localized")})
    fonte("carteiras dos fundos e documentos das emissões. Marque uma linha para abrir a ficha do ativo.")
    p = DOCS["Partes"][DOCS["Partes"]["Codigo_IF"].isin(cods) & DOCS["Partes"]["Papel"].isin(["Devedora", "Avalista", "Garantidor"])].drop_duplicates("Nome") \
        if len(DOCS["Partes"]) and cods else pd.DataFrame()
    if len(p):
        st.markdown('<div class="h2">Pessoas e empresas ligadas</div>', unsafe_allow_html=True)
        tabela(pd.DataFrame({"Papel": p["Papel"], "Nome": p["Nome"], "Tipo": p["Tipo_Pessoa"], "CPF/CNPJ": p["CPF_CNPJ"].map(mascara),
                             "Local": [f"{m}/{u}" if not vazio(m) else "—" for m, u in zip(p["Municipio"], p["UF"])]}))
        fonte("termos de securitização. O grupo econômico é uma inferência a partir das partes e endereços.")


_V = st.query_params.get("v", "")
if _V in ("cra", "devedor"):
    st.markdown('<div class="barra"><div class="marca">Monitor de Crédito<small>Crédito privado agro</small></div></div>', unsafe_allow_html=True)
    if _V == "cra":
        ficha_cra(st.query_params.get("id", ""))
    else:
        ficha_devedor(st.query_params.get("d", ""))
    st.stop()


# ---------------------------------------------------------------------------
# Cabeçalho, indicadores e resumo
# ---------------------------------------------------------------------------
def _foto():
    import base64
    from pathlib import Path
    for nome in FOTO_CAPA:
        p = Path(__file__).resolve().parent / nome
        if p.exists():
            return f"data:image/{p.suffix.lstrip('.').replace('jpg', 'jpeg')};base64," + base64.b64encode(p.read_bytes()).decode()
    return None


_mes = sorted(m for m in df_all["Mes"].map(str).unique() if re.match(r"\d{4}-\d{2}", m))
_ref = (lambda m: ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"][int(m[5:7]) - 1] + "/" + m[:4])(_mes[-1]) if _mes else None
st.markdown(f'<div class="barra"><div class="marca">Monitor de Crédito<small>Crédito privado agro</small></div>'
            f'<div class="info">{df_all["Fundo"].nunique()} fundo(s) · {len(df_all)} ativos' + (f" · base {_ref}" if _ref else "") + "</div></div>",
            unsafe_allow_html=True)

if df.empty:
    st.info("Nenhum ativo para os filtros escolhidos.")
    st.stop()

_total0 = df["Valor"].sum()
_f = _foto()
_maior = df.sort_values("Valor", ascending=False).iloc[0]
_cta = (f'<a class="pill lime" href="{link(v="cra", id=_maior["Codigo"])}" target="_self">Abrir a maior operação</a>'
        if len(str(_maior["Codigo"])) > 3 else "")
st.markdown(f'<div class="hero{"" if _f else " sem-foto"}"><div class="txt"><div class="regua"></div>'
            '<h1>O crédito agro privado, visto por dentro</h1>'
            f'<div class="deck">{brl(_total0)} em {len(df)} ativos de {df["Devedor"].nunique()} devedores. '
            'Quanto o mercado paga, onde o risco se concentra e quem está por trás de cada operação.</div>'
            f'{_cta}</div>' + (f'<div class="foto" style="background-image:url({_f})" role="img" aria-label="Imagem de lavoura"></div>' if _f else "") + "</div>",
            unsafe_allow_html=True)

# alerta de evento de crédito (documentos das emissões)
_venc = [c for c in df["Codigo"].unique() if "vencido" in norm(situacao(c))]
if _venc:
    _t = "; ".join(f'<a href="{link(v="cra", id=c)}" target="_self"><b>{df.loc[df["Codigo"] == c, "Ativo"].iloc[0]}</b></a> '
                   f'({brl(df.loc[df["Codigo"] == c, "Valor"].sum())})' for c in _venc)
    st.markdown(f'<div class="alerta">{icone("alerta", 22, RED)}<div><b>Evento de crédito.</b> {_t} consta(m) como vencido(s) e não repactuado(s) '
                f'nos documentos da emissão.</div></div>', unsafe_allow_html=True)

total = df["Valor"].sum()
cdi = df[df["Indexador"] == "CDI+"]
ipca = df[df["Indexador"] == "IPCA+"]
por_dev = df.groupby("Devedor")["Valor"].sum().sort_values(ascending=False)
top10 = por_dev.head(10).sum() / total * 100
maior_dev, maior_pct = por_dev.index[0], por_dev.iloc[0] / total * 100
cruzados = df.groupby("Devedor")["Fundo"].nunique()
n_cruz = int((cruzados > 1).sum())

kpis = [
    ("volume", brl(total), "Volume em carteira", f"{df['Fundo'].nunique()} fundo(s), {len(df)} ativos"),
    ("taxa", taxa_txt(media_pond(cdi)), "Taxa média em CDI+", f"{len(cdi)} ativos, ponderada pelo valor"),
    ("ipca", taxa_txt(media_pond(ipca), "IPCA+"), "Taxa média em IPCA+", f"{len(ipca)} ativos, ponderada pelo valor" if len(ipca) else "Nenhum ativo"),
    ("ativos", str(df["Devedor"].nunique()), "Devedores", f"{df['Instrumento'].nunique()} tipos de instrumento"),
    ("concentracao", f"{num_br(top10, 0)}%", "Nos 10 maiores devedores", "do volume filtrado"),
    ("rede", str(n_cruz), "Em mais de um fundo", "devedores com risco em carteiras diferentes" if n_cruz else "nenhum devedor no filtro"),
]
st.markdown('<div class="faixa"><div class="stats">' + "".join(
    f'<div class="stat"><div class="top">{icone(i, 24)}<div class="l">{l}</div></div><div class="v">{v}</div><div class="n">{n}</div></div>'
    for i, v, l, n in kpis) + "</div></div>", unsafe_allow_html=True)

disp_cdi = dispersao(cdi, "Fundo")
_nf = df["Fundo"].nunique()
frases = [(f"O {df['Fundo'].iloc[0]} soma" if _nf == 1 else f"Os {_nf} fundos filtrados somam") + f" {brl(total)} em {len(df)} ativos de {df['Devedor'].nunique()} devedores."]
if len(cdi):
    frases.append(f"Em CDI+, as taxas vão de {taxa_txt(cdi['Taxa'].min())} a {taxa_txt(cdi['Taxa'].max())}, com média ponderada de {taxa_txt(media_pond(cdi))}.")
frases.append(f"O maior devedor é {maior_dev}, com {num_br(maior_pct, 1)}% do volume; os dez maiores somam {num_br(top10, 0)}%.")
if n_cruz:
    frases.append(f"{n_cruz} devedor(es) aparecem em mais de um fundo.")
_dest = [f"<b>{maior_dev}</b> é o maior devedor, com {num_br(maior_pct, 1)}% do volume."]
if len(cdi):
    _top_tx = cdi.sort_values("Taxa", ascending=False).iloc[0]
    _dest.append(f"A maior taxa em CDI+ é <b>{taxa_txt(_top_tx['Taxa'])}</b>, em {_top_tx['Ativo']}.")
if _venc:
    _dest.append(f"<b>{len(_venc)} ativo(s)</b> em evento de crédito, somando {brl(df[df['Codigo'].isin(_venc)]['Valor'].sum())}.")
else:
    _dest.append(f"Os 10 maiores devedores concentram <b>{num_br(top10, 0)}%</b> do volume.")
st.markdown(f'<div class="leitura"><p class="lead">{" ".join(frases)}</p>'
            f'<div class="painel"><div class="t">Em destaque este mês</div>' + "".join(f'<div class="i">{x}</div>' for x in _dest) + "</div></div>",
            unsafe_allow_html=True)
if COMPACTO:
    st.caption("Filtros de fundo, indexador e instrumento ficam no menu (seta › no canto superior esquerdo).")

t1, t2, t3, t4, tpq, t5 = st.tabs(["Visão geral", "Taxas", "Concentração", "Fundos", "Pesquisa", "Carteira"])

# ---------------------------------------------------------------------------
# Visão geral
# ---------------------------------------------------------------------------
with t1:
    c1, c2 = st.columns([1, 1], gap="large")
    with c1:
        vf = df.groupby("Fundo", as_index=False)["Valor"].sum().sort_values("Valor")
        lider = vf.iloc[-1]
        legenda_fig(1, f"{lider['Fundo']} reúne {num_br(lider['Valor'] / total * 100, 0)}% do volume" if len(vf) > 1 else f"{lider['Fundo']}: {brl(lider['Valor'])}",
                    "Volume por fundo, R$ milhões")
        vf["mi"] = vf["Valor"] / 1e6
        vf["rot"] = vf.apply(lambda r: f"{num_br(r['mi'], 1)}  ({num_br(r['Valor'] / total * 100, 0)}%)", axis=1)
        fig = px.bar(vf, x="mi", y="Fundo", orientation="h", text="rot", color="Fundo", color_discrete_map=CORES_FUNDO)
        fig.update_traces(textposition="outside", cliponaxis=False, hovertemplate="%{y}<br>R$ %{x:,.1f} mi<extra></extra>")
        fig.update_xaxes(title=None, showticklabels=False, range=[0, vf["mi"].max() * 1.6])
        fig.update_yaxes(title=None, showgrid=False, categoryorder="total ascending")
        mostrar(estilo(fig, max(220, 60 + 42 * len(vf)), legenda=False), vf[["Fundo", "Valor"]].sort_values("Valor", ascending=False), "volume_por_fundo")
        fonte()
    with c2:
        ci = df.groupby(["Fundo", "Instrumento"], as_index=False)["Valor"].sum()
        inst_tot = ci.groupby("Instrumento")["Valor"].sum().sort_values(ascending=False)
        legenda_fig(2, f"{inst_tot.index[0]} responde por {num_br(inst_tot.iloc[0] / total * 100, 0)}% do volume",
                    "Composição por instrumento, participação no volume de cada fundo")
        ci["pct"] = ci["Valor"] / ci.groupby("Fundo")["Valor"].transform("sum") * 100
        fig = px.bar(ci, x="pct", y="Fundo", color="Instrumento", orientation="h", color_discrete_map=CORES_INSTRUMENTO,
                     category_orders={"Instrumento": list(inst_tot.index)},
                     custom_data=["Instrumento", "Valor"])
        fig.update_traces(hovertemplate="%{customdata[0]}: %{x:.1f}%<extra></extra>")
        fig.update_xaxes(title=None, ticksuffix="%", range=[0, 100])
        fig.update_yaxes(title=None, showgrid=False)
        fig.update_layout(barmode="stack")
        mostrar(estilo(fig, max(220, 90 + 42 * df["Fundo"].nunique())), ci.round({"pct": 2}).rename(columns={"pct": "% do fundo"}), "composicao_instrumento")
        fonte()

    # ---------------- Principais operações: rankings por volume e por taxa ----------------
    st.markdown('<div class="h2">Principais operações</div>', unsafe_allow_html=True)
    st.markdown('<p class="note">Cada operação reúne o mesmo ativo em todos os fundos filtrados (pelo código; sem código, pelo nome). '
                'Volume é a soma das posições; taxa é a média ponderada pelo volume.</p>', unsafe_allow_html=True)
    ops = operacoes(df)
    n_rank = st.select_slider("Tamanho dos rankings", options=[5, 10, 15, 20, 30], value=10 if COMPACTO else 15)

    st.markdown(f'<div class="figt">Maiores operações por volume</div><div class="figs">Top {n_rank}, todas as taxas e indexadores</div>', unsafe_allow_html=True)
    rv = ops.sort_values("Volume", ascending=False).head(n_rank).reset_index(drop=True)
    rv.insert(0, "#", range(1, len(rv) + 1))
    tabela_nav(rank_view(rv, total, curto=COMPACTO, com_fundo=True), [{"v": "cra", "id": c} if len(str(c)) > 3 else None for c in rv["Codigo"]], "rk_vol",
               column_config=RANK_CFG(total, rv["Volume"].max()), height=38 + 35 * len(rv))
    st.markdown('<div class="src">Marque uma linha para abrir a ficha da operação.</div>', unsafe_allow_html=True)
    fonte()

    idx_rank = [i for i in ["CDI+", "IPCA+", "%CDI", "Pré"] if (ops["Indexador"] == i).any()]
    if idx_rank:
        idx_r = st.radio("Indexador dos rankings de taxa", idx_rank, horizontal=True)
        base = ops[(ops["Indexador"] == idx_r) & ops["Taxa"].notna()]
        c1, c2 = st.columns(2, gap="large")
        for col, titulo, asc in [(c1, "Maiores taxas", False), (c2, "Menores taxas", True)]:
            with col:
                rt = base.sort_values(["Taxa", "Volume"], ascending=[asc, False]).head(n_rank).reset_index(drop=True)
                rt.insert(0, "#", range(1, len(rt) + 1))
                st.markdown(f'<div class="figt">{titulo} em {idx_r}</div><div class="figs">Top {min(n_rank, len(rt))} operações</div>', unsafe_allow_html=True)
                tabela_nav(rank_view(rt, total, curto=True, com_fundo=True), [{"v": "cra", "id": c} if len(str(c)) > 3 else None for c in rt["Codigo"]],
                           f"rk_{titulo}_{idx_r}", column_config=RANK_CFG(total, max(1, base["Volume"].max()), idx=idx_r), height=38 + 35 * len(rt))
        fonte()

        sc = base.copy()
        sc["mi"] = sc["Volume"] / 1e6
        k_top = 5 if COMPACTO else 10
        top = set(sc.nlargest(k_top, "Volume")["Chave"])
        acima = int((sc[sc["Chave"].isin(top)]["Taxa"] > sc["Taxa"].median()).sum())
        legenda_fig(3, f"{acima} das {min(k_top, len(sc))} maiores operações pagam acima da mediana em {idx_r}",
                    f"Volume e taxa das operações; as {k_top} maiores por volume estão identificadas. Linha tracejada: mediana da taxa")
        sc["rotulo"] = np.where(sc["Chave"].isin(top), sc["Ativo"].str.replace(r"^(CRA|CRI|CPR-F|CPR|Debênture|FIDC|FIAGRO|CDCA|NC)\s+", "", regex=True), "")
        fig = px.scatter(sc, x="Taxa", y="mi", size="mi", text="rotulo", color="Instrumento", color_discrete_map=CORES_INSTRUMENTO, size_max=22 if COMPACTO else 40,
                         custom_data=["Ativo", "Fundos", "Taxa", "mi"])
        fig.update_traces(textposition="top center", textfont=dict(size=9.5 if COMPACTO else 11, color=INK), marker=dict(opacity=0.8, line=dict(width=0.5, color="white")),
                          hovertemplate="<b>%{customdata[0]}</b><br>%{customdata[1]}<br>Taxa: %{customdata[2]:.2f}%<br>R$ %{customdata[3]:,.1f} mi<extra></extra>")
        fig.add_vline(x=float(sc["Taxa"].median()), line=dict(color=MUTED, width=1, dash="dash"))
        fig.update_xaxes(title=f"Taxa ({idx_r}, % a.a.)", ticksuffix="%", showgrid=True, gridcolor="#EDF1F5")
        fig.update_yaxes(title="Volume (R$ milhões)")
        mostrar(estilo(fig, 460), sc[["Ativo", "Codigo", "Instrumento", "Fundos", "Taxa", "Volume"]].sort_values("Volume", ascending=False), "volume_taxa_operacoes")
        fonte()

    if tem_venc and df["Vencimento"].notna().any():
        vv = df[df["Vencimento"].notna()].assign(Ano=lambda x: x["Vencimento"].dt.year).groupby(["Ano", "Fundo"], as_index=False)["Valor"].sum()
        ano_top = vv.groupby("Ano")["Valor"].sum().idxmax()
        legenda_fig(4, f"{ano_top} concentra os maiores vencimentos", "Vencimentos por ano, R$ milhões")
        vv["mi"] = vv["Valor"] / 1e6
        fig = px.bar(vv, x="Ano", y="mi", color="Fundo", color_discrete_map=CORES_FUNDO)
        fig.update_xaxes(title=None, dtick=1)
        fig.update_yaxes(title=None)
        mostrar(estilo(fig, 320), vv[["Ano", "Fundo", "Valor"]], "vencimentos_por_ano")
        fonte()

# ---------------------------------------------------------------------------
# Taxas
# ---------------------------------------------------------------------------
with t2:
    idx_ok = [i for i in ["CDI+", "IPCA+", "%CDI", "Pré"] if (df["Indexador"] == i).any() and df.loc[df["Indexador"] == i, "Taxa"].notna().any()]
    if not idx_ok:
        st.info("Nenhum ativo com indexador e taxa preenchidos.")
    else:
        idx = st.radio("Indexador", idx_ok, horizontal=True, label_visibility="collapsed")
        d = df[(df["Indexador"] == idx) & df["Taxa"].notna()]
        st.markdown(f'<p class="note">{len(d)} ativos em {idx}, somando {brl(d["Valor"].sum())}. Média ponderada pelo valor em carteira.</p>', unsafe_allow_html=True)

        c1, c2 = st.columns([1.15, 1], gap="large")
        with c1:
            dsp = dispersao(d, "Fundo")
            f_top = dsp.sort_values("Média ponderada", ascending=False).iloc[0]
            legenda_fig(5, f"{f_top['Fundo']} tem a maior taxa média: {taxa_txt(f_top['Média ponderada'], idx)}", f"Taxas por fundo em {idx}; cada ponto é um ativo")
            fig = px.strip(d, x="Taxa", y="Fundo", color="Fundo", color_discrete_map=CORES_FUNDO, custom_data=["Ativo", "Valor"])
            fig.update_traces(marker=dict(size=10, opacity=0.75, line=dict(width=0.5, color="white")), jitter=0.45,
                              hovertemplate="%{customdata[0]}<br>%{x:.2f}%<br>R$ %{customdata[1]:,.0f}<extra></extra>")
            for _, r in dsp.iterrows():
                fig.add_trace(go.Scatter(x=[r["Média ponderada"]], y=[r["Fundo"]], mode="markers", showlegend=False,
                                         marker=dict(symbol="line-ns", size=26, line=dict(width=3, color=INK)),
                                         hovertemplate=f"Média ponderada: {num_br(r['Média ponderada'], 2)}%<extra></extra>"))
            fig.update_xaxes(title=f"Taxa ({idx}, % a.a.)", ticksuffix="%", showgrid=True, gridcolor="#EDF1F5")
            fig.update_yaxes(title=None, showgrid=False)
            mostrar(estilo(fig, max(260, 90 + 70 * d["Fundo"].nunique()), legenda=False), d[["Fundo", "Ativo", "Codigo", "Taxa", "Valor"]], f"taxas_por_fundo_{norm(idx)}")
            st.markdown('<div class="src">Traço preto: média ponderada do fundo. Fonte: carteiras informadas nos relatórios de gestão.</div>', unsafe_allow_html=True)
        with c2:
            lo, hi = np.floor(d["Taxa"].min() * 2) / 2, np.ceil(d["Taxa"].max() * 2) / 2 + 0.5
            faixas = pd.cut(d["Taxa"], bins=np.arange(lo, hi + 0.01, 0.5), right=False)
            hf = d.groupby(faixas, observed=True)["Valor"].sum().reset_index()
            hf["centro"] = hf["Taxa"].map(lambda b: (b.left + b.right) / 2)
            hf["faixa"] = hf["Taxa"].map(lambda b: f"{num_br(b.left, 1)}% a {num_br(b.right, 1)}%")
            hf["mi"] = hf["Valor"] / 1e6
            legenda_fig(6, "O maior volume está entre " + hf.loc[hf["Valor"].idxmax(), "faixa"].replace("% a ", "% e "), f"Volume por faixa de taxa, R$ milhões por faixa de 0,5 ponto, {idx}")
            fig = px.bar(hf, x="centro", y="mi", color_discrete_sequence=[CORES_INDEXADOR.get(idx, MID)], text=hf["mi"].map(lambda v: num_br(v, 0)), custom_data=["faixa"])
            fig.update_traces(width=0.42, textposition="outside", cliponaxis=False, hovertemplate="%{customdata[0]}<br>R$ %{y:,.1f} mi<extra></extra>")
            fig.update_xaxes(title=f"Taxa ({idx}, % a.a.)", tickmode="linear", dtick=1 if COMPACTO else 0.5, ticksuffix="%", tickformat=".0f" if COMPACTO else ".1f")
            fig.update_yaxes(title=None, showticklabels=False, showgrid=False)
            mostrar(estilo(fig, 320, legenda=False), hf[["faixa", "Valor"]].rename(columns={"faixa": "Faixa de taxa"}), f"volume_por_faixa_{norm(idx)}")
            fonte()

        st.markdown('<div class="h2">Dispersão das taxas, por indexador</div>', unsafe_allow_html=True)
        st.markdown('<p class="note">Cada indexador tem sua própria tabela: spread sobre o CDI, juro real sobre o IPCA, percentual do CDI e taxa prefixada '
                    'não são comparáveis entre si. Médias ponderadas pelo valor em carteira.</p>', unsafe_allow_html=True)
        grupos = ["Fundo", "Instrumento"] + (["Segmento"] if tem_seg else [])
        por = st.radio("Agrupar por", grupos, horizontal=True)
        UNID = {"CDI+": ("Spread sobre o CDI", "CDI + %"), "IPCA+": ("Juro real sobre o IPCA", "IPCA + %"),
                "%CDI": ("Percentual do CDI", "% do CDI"), "Pré": ("Taxa prefixada", "% a.a.")}
        for ix in idx_ok:
            di = df[(df["Indexador"] == ix) & df["Taxa"].notna()]
            if di.empty:
                continue
            nome, un = UNID.get(ix, (ix, "%"))
            st.markdown(f'<div class="figt" style="margin-top:16px">{ix}: {nome.lower()}</div>'
                        f'<div class="figs">{len(di)} ativos, {brl(di["Valor"].sum())} em carteira. Valores em {un} ao ano</div>', unsafe_allow_html=True)
            tb = dispersao(di, por)
            tb["Volume"] = tb["Volume"] / 1e3
            tb = tb.round({"Volume": 0, "Mínimo": 2, "Média ponderada": 2, "Mediana": 2, "Máximo": 2})
            if COMPACTO:
                tb = tb[[por, "Ativos", "Média ponderada", "Mediana"]]
            tabela(tb, column_config={
                "Volume": st.column_config.NumberColumn("Volume (R$ mil)", format="localized"),
                "Mínimo": st.column_config.NumberColumn(f"Mínimo ({un})", format="localized"),
                "Média ponderada": st.column_config.NumberColumn(f"Média ponderada ({un})", format="localized"),
                "Mediana": st.column_config.NumberColumn(f"Mediana ({un})", format="localized"),
                "Máximo": st.column_config.NumberColumn(f"Máximo ({un})", format="localized"),
            })
        fonte()

        if d["Duration"].notna().any() or d["Vencimento"].notna().any():
            legenda_fig(7, "Taxa por prazo", "Cada ponto é um ativo")
            dd = d.copy()
            dd["Prazo (anos)"] = dd["Duration"].where(dd["Duration"].notna(), (dd["Vencimento"] - pd.Timestamp.today()).dt.days / 365.25)
            fig = px.scatter(dd, x="Prazo (anos)", y="Taxa", size="Valor", color="Fundo", color_discrete_map=CORES_FUNDO, hover_name="Ativo", size_max=34)
            fig.update_yaxes(title=f"Taxa ({idx}, % a.a.)", ticksuffix="%")
            mostrar(estilo(fig, 380), dd[["Fundo", "Ativo", "Prazo (anos)", "Taxa", "Valor"]], f"taxa_por_prazo_{norm(idx)}")
            fonte()

# ---------------------------------------------------------------------------
# Concentração
# ---------------------------------------------------------------------------
with t3:
    c1, c2 = st.columns([1.2, 1], gap="large")
    with c1:
        td = df.groupby("Devedor").agg(Valor=("Valor", "sum"), Fundos=("Fundo", "nunique")).sort_values("Valor", ascending=False).head(10 if COMPACTO else 15).reset_index()
        td["mi"] = td["Valor"] / 1e6
        legenda_fig(8, f"{td.loc[0, 'Devedor']} é o maior devedor, com {num_br(td.loc[0, 'Valor'] / total * 100, 1)}% do volume",
                    "Maiores devedores, soma de todas as séries e fundos filtrados, R$ milhões")
        td["rot"] = td.apply(lambda r: f"{num_br(r['Valor'] / total * 100, 1)}%" if COMPACTO else f"{num_br(r['mi'], 1)}  ({num_br(r['Valor'] / total * 100, 1)}%)", axis=1)
        td["cor"] = np.where(td["Fundos"] > 1, "Em mais de um fundo", "Em um fundo")
        fig = px.bar(td.iloc[::-1], x="mi", y="Devedor", orientation="h", text="rot", color="cor",
                     color_discrete_map={"Em um fundo": MID, "Em mais de um fundo": GREEN})
        fig.update_traces(textposition="outside", cliponaxis=False, hovertemplate="%{y}<br>R$ %{x:,.1f} mi<extra></extra>")
        fig.update_xaxes(title=None, showticklabels=False, range=[0, td["mi"].max() * 1.35])
        fig.update_yaxes(title=None, showgrid=False, categoryorder="total ascending")
        mostrar(estilo(fig, 520), td[["Devedor", "Valor", "Fundos"]].rename(columns={"Fundos": "Nº de fundos"}), "maiores_devedores")
        fonte()
    with c2:
        cum = (por_dev.cumsum() / total * 100).reset_index(drop=True)
        cc = pd.DataFrame({"Devedores": np.arange(1, len(cum) + 1), "Acumulado": cum.values})
        legenda_fig(9, f"Os 10 maiores devedores somam {num_br(top10, 0)}% do volume", "Curva de concentração: volume acumulado, do maior devedor para o menor")
        fig = px.area(cc, x="Devedores", y="Acumulado", color_discrete_sequence=[GREEN])
        fig.update_traces(line=dict(width=2), fillcolor="rgba(196,216,46,0.30)", hovertemplate="%{x} devedores: %{y:.1f}%<extra></extra>")
        for k in [5, 10]:
            if k <= len(cc):
                v = cc.loc[k - 1, "Acumulado"]
                fig.add_annotation(x=k, y=v, text=f"{k} maiores: {num_br(v, 0)}%", showarrow=True, arrowhead=0, ax=40, ay=30, font=dict(size=12, color=INK))
        fig.update_yaxes(title=None, ticksuffix="%", range=[0, 102])
        fig.update_xaxes(title="Número de devedores")
        mostrar(estilo(fig, 520, legenda=False), cc.round({"Acumulado": 2}).rename(columns={"Acumulado": "% acumulado do volume"}), "curva_concentracao")
        fonte()

    st.markdown('<div class="h2">Mesmo devedor em fundos diferentes</div>', unsafe_allow_html=True)
    mult = df.groupby("Devedor").filter(lambda x: x["Fundo"].nunique() > 1)
    if mult.empty:
        st.markdown('<p class="note">Nenhum devedor aparece em mais de um dos fundos filtrados.</p>', unsafe_allow_html=True)
    else:
        linhas = []
        for dev, x in mult.groupby("Devedor"):
            xc = x[x["Indexador"] == "CDI+"]
            cods = sorted(c for c in x["Codigo"].astype(str).unique() if c and c.lower() not in ("nan", "none", "-"))
            linhas.append({"Devedor": dev, "Códigos": ", ".join(cods) if cods else "—", "Fundos": ", ".join(sorted(x["Fundo"].unique())), "Valor total": x["Valor"].sum(),
                           "Taxa mínima (CDI+)": xc["Taxa"].min() if len(xc) else np.nan, "Taxa máxima (CDI+)": xc["Taxa"].max() if len(xc) else np.nan,
                           "Diferença (bps)": (xc["Taxa"].max() - xc["Taxa"].min()) * 100 if len(xc) else np.nan})
        tm_ = pd.DataFrame(linhas).sort_values("Valor total", ascending=False)
        tm_["Nº de fundos"] = tm_["Fundos"].str.count(",") + 1
        tm_["Valor total"] = tm_["Valor total"] / 1e3
        tm_ = tm_.astype({"Taxa mínima (CDI+)": float, "Taxa máxima (CDI+)": float, "Diferença (bps)": float}).round({"Valor total": 0, "Taxa mínima (CDI+)": 2, "Taxa máxima (CDI+)": 2, "Diferença (bps)": 0})
        if COMPACTO:
            tm_ = tm_[["Devedor", "Códigos", "Nº de fundos", "Diferença (bps)"]]
        else:
            tm_ = tm_.drop(columns=["Nº de fundos"])
        tabela(tm_, column_config={
            "Valor total": st.column_config.NumberColumn("Valor total (R$ mil)", format="localized"),
            "Taxa mínima (CDI+)": st.column_config.NumberColumn("Taxa mínima (CDI + %)", format="localized"),
            "Taxa máxima (CDI+)": st.column_config.NumberColumn("Taxa máxima (CDI + %)", format="localized"),
            "Diferença (bps)": st.column_config.NumberColumn(format="localized"),
        })
        st.markdown('<p class="note">Diferenças de taxa para o mesmo devedor costumam refletir séries, datas de aquisição ou garantias diferentes. Vale olhar caso a caso.</p>', unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Fundos (comparação, patrimônio líquido e gestoras)
# ---------------------------------------------------------------------------
with t4:
    tem_pl = bool(PL_FUNDO)
    tem_gestora = any(GESTORA.get(f) for f in df["Fundo"].unique())
    linhas = []
    for f, x in df.groupby("Fundo"):
        dv = x.groupby("Devedor")["Valor"].sum().sort_values(ascending=False)
        tot = x["Valor"].sum()
        xc = x[x["Indexador"] == "CDI+"]
        pl_f = PL_FUNDO.get(f)
        linhas.append({"Fundo": f, "Gestora": GESTORA.get(f, ""), "Data-base": BASE.get(f, "") or (x["Mes"].iloc[0] if x["Mes"].iloc[0] else ""),
                       "PL": pl_f if pl_f else np.nan, "Volume": tot, "% do PL em crédito": tot / pl_f * 100 if pl_f else np.nan,
                       "Ativos": len(x), "Devedores": len(dv), "Taxa média CDI+": media_pond(xc),
                       "Mediana CDI+": xc["Taxa"].median() if len(xc) else np.nan, "Maior devedor": dv.index[0],
                       "Maior devedor (%)": dv.iloc[0] / tot * 100, "5 maiores (%)": dv.head(5).sum() / tot * 100, "HHI": hhi(dv),
                       "% em CRA": x.loc[x["Instrumento"] == "CRA", "Valor"].sum() / tot * 100,
                       "% em CPR-F": x.loc[x["Instrumento"] == "CPR-F", "Valor"].sum() / tot * 100})
    cf = pd.DataFrame(linhas).astype({"PL": float, "% do PL em crédito": float, "Taxa média CDI+": float, "Mediana CDI+": float})
    cf = cf.sort_values("Volume", ascending=False).reset_index(drop=True)
    vol_tot = cf["Volume"].sum()
    cf["% do volume"] = cf["Volume"] / vol_tot * 100

    # indicadores: PL e gestoras só aparecem quando informados na aba Fundos
    pl_sum = cf["PL"].sum() if tem_pl else None
    kp = [("Volume em carteira", brl(vol_tot), f"{len(cf)} fundo(s)"),
          ("Maior carteira", cf.loc[0, "Fundo"], f"{brl(cf.loc[0, 'Volume'])}, {num_br(cf.loc[0, '% do volume'], 0)}% do volume"),
          ("5 maiores carteiras", f"{num_br(cf['Volume'].head(5).sum() / vol_tot * 100, 0)}%", "do volume filtrado"),
          ("PL somado", brl(pl_sum) if tem_pl else "—", "dos fundos com PL informado" if tem_pl else "a preencher na aba Fundos"),
          ("% do PL em crédito", f"{num_br(cf.loc[cf['PL'].notna(), 'Volume'].sum() / pl_sum * 100, 0)}%" if tem_pl and pl_sum else "—",
           "volume em carteira ÷ PL" if tem_pl else "depende do PL"),
          ("Gestoras", str(len({g for g in cf["Gestora"] if g})) if tem_gestora else "—", "na base filtrada" if tem_gestora else "a preencher na aba Fundos")]
    st.markdown('<div class="kpis">' + "".join(f'<div class="kpi"><div class="l">{l}</div><div class="v">{v}</div><div class="n">{n}</div></div>' for l, v, n in kp) + "</div>",
                unsafe_allow_html=True)
    if not tem_pl:
        st.markdown('<p class="note">Patrimônio líquido, gestora e data-base ficam em branco até serem preenchidos na planilha, '
                    'numa aba chamada <b>Fundos</b>. Veja como em "Como enriquecer a planilha", na barra lateral.</p>', unsafe_allow_html=True)

    cA, cB = st.columns([1, 2], vertical_alignment="bottom")
    opcoes = ["Por fundo", "Por gestora"] if tem_gestora else ["Por fundo"]
    visao = cA.radio("Agrupar", opcoes, horizontal=True, label_visibility="collapsed", key="f_visao")
    qf = norm(cB.text_input("Filtrar fundo ou gestora", placeholder="Filtrar fundo ou gestora", label_visibility="collapsed", key="f_q"))

    if visao == "Por fundo":
        tv = cf if not qf else cf[cf["Fundo"].map(norm).str.contains(qf) | cf["Gestora"].map(norm).str.contains(qf)]
        st.markdown(f'<div class="sumline">{len(tv)} fundo(s) · {brl(tv["Volume"].sum())} em carteira</div>', unsafe_allow_html=True)
        tv_v = tv.copy()
        tv_v["PL"] = (tv_v["PL"] / 1e3).round(0)
        tv_v["Volume"] = (tv_v["Volume"] / 1e3).round(0)
        tv_v = tv_v.round({"% do volume": 1, "% do PL em crédito": 1, "Taxa média CDI+": 2, "Mediana CDI+": 2, "Maior devedor (%)": 1, "5 maiores (%)": 1, "HHI": 0, "% em CRA": 0, "% em CPR-F": 0})
        tv_v["Gestora"] = tv_v["Gestora"].replace("", "—")
        tv_v["Data-base"] = tv_v["Data-base"].replace("", "—")
        if COMPACTO:
            cols = ["Fundo", "Volume", "Taxa média CDI+", "5 maiores (%)"]
        else:
            cols = ["Fundo", "Gestora", "Data-base", "PL", "Volume", "% do volume", "% do PL em crédito", "Ativos", "Devedores",
                    "Taxa média CDI+", "Mediana CDI+", "Maior devedor", "Maior devedor (%)", "5 maiores (%)", "HHI", "% em CRA", "% em CPR-F"]
        cfg = {"PL": st.column_config.NumberColumn("PL (R$ mil)", format="localized", help="Preenchido pela aba Fundos da planilha."),
               "Volume": st.column_config.NumberColumn("Volume em carteira (R$ mil)", format="localized"),
               "% do volume": st.column_config.NumberColumn(format="%.1f%%"),
               "% do PL em crédito": st.column_config.NumberColumn(format="%.1f%%", help="Volume em carteira dividido pelo PL."),
               "Taxa média CDI+": st.column_config.NumberColumn("Taxa média (CDI + %)", format="localized"),
               "Mediana CDI+": st.column_config.NumberColumn("Mediana (CDI + %)", format="localized"),
               "Maior devedor (%)": st.column_config.NumberColumn(format="%.1f%%"),
               "5 maiores (%)": st.column_config.NumberColumn("5 maiores devedores", format="%.1f%%"),
               "HHI": st.column_config.NumberColumn("HHI", format="localized", help="Índice Herfindahl-Hirschman por devedor: acima de 1.500 indica concentração moderada; acima de 2.500, alta."),
               "% em CRA": st.column_config.NumberColumn(format="%.0f%%"), "% em CPR-F": st.column_config.NumberColumn(format="%.0f%%")}
        sel = None
        try:
            ev = st.dataframe(tv_v[cols], hide_index=True, width="stretch", column_config=cfg, on_select="rerun",
                              selection_mode="single-row", key="f_tab", height=min(38 + 35 * len(tv_v), 560))
            linhas_sel = ev.selection.rows if ev and ev.selection else []
            sel = tv_v.iloc[linhas_sel[0]]["Fundo"] if linhas_sel else None
        except TypeError:
            tabela(tv_v[cols], column_config=cfg)
        st.markdown('<div class="src">Clique numa linha para ver a carteira do fundo. Clique no nome de uma coluna para ordenar.</div>', unsafe_allow_html=True)
        if sel:
            cx = df[df["Fundo"] == sel].sort_values("Valor", ascending=False).copy()
            sub = f'{len(cx)} ativos, {brl(cx["Valor"].sum())} em carteira' + (f', {num_br(cx["Valor"].sum() / PL_FUNDO[sel] * 100, 1)}% do PL' if PL_FUNDO.get(sel) else "")
            st.markdown(f'<div class="figt" style="margin-top:18px">Carteira do {sel}</div><div class="figs">{sub}</div>', unsafe_allow_html=True)
            cx["Taxa"] = [taxa_txt(t, i) for t, i in zip(cx["Taxa"], cx["Indexador"])]
            cx["% da carteira"] = (cx["Valor"] / cx["Valor"].sum() * 100).round(2)
            cx["Valor"] = (cx["Valor"] / 1e3).round(0)
            tabela(cx[["Ativo", "Codigo", "Instrumento", "Taxa", "Valor", "% da carteira"]], column_config={
                "Codigo": st.column_config.TextColumn("Código"), "Valor": st.column_config.NumberColumn("Valor (R$ mil)", format="localized"),
                "% da carteira": st.column_config.NumberColumn(format="%.2f%%")})
    else:
        gg = cf[cf["Gestora"] != ""].groupby("Gestora").agg(Fundos=("Fundo", "count"), Lista=("Fundo", lambda v: ", ".join(v)),
                                                             PL=("PL", "sum"), Volume=("Volume", "sum"), Ativos=("Ativos", "sum")).reset_index()
        gg["% do volume"] = gg["Volume"] / vol_tot * 100
        gg = gg.sort_values("Volume", ascending=False)
        if qf:
            gg = gg[gg["Gestora"].map(norm).str.contains(qf) | gg["Lista"].map(norm).str.contains(qf)]
        st.markdown(f'<div class="sumline">{len(gg)} gestora(s) · {brl(gg["Volume"].sum())} em carteira</div>', unsafe_allow_html=True)
        gg["PL"] = (gg["PL"].replace(0, np.nan) / 1e3).round(0)
        gg["Volume"] = (gg["Volume"] / 1e3).round(0)
        gg = gg.round({"% do volume": 1})
        cols = ["Gestora", "Fundos", "Volume"] if COMPACTO else ["Gestora", "Fundos", "Lista", "PL", "Volume", "% do volume", "Ativos"]
        tabela(gg[cols], column_config={"Lista": st.column_config.TextColumn("Fundos da gestora"),
                                        "PL": st.column_config.NumberColumn("PL (R$ mil)", format="localized"),
                                        "Volume": st.column_config.NumberColumn("Volume em carteira (R$ mil)", format="localized"),
                                        "% do volume": st.column_config.NumberColumn(format="%.1f%%")})

    if tem_pl and cf["PL"].notna().any():
        gp = cf[cf["PL"].notna()].sort_values("PL", ascending=False).head(10 if COMPACTO else 15).copy()
        gp["mi"] = gp["PL"] / 1e6
        legenda_fig(11, f"{gp.iloc[0]['Fundo']} tem o maior patrimônio líquido: {brl(gp.iloc[0]['PL'])}", "Patrimônio líquido por fundo, R$ milhões")
        fig = px.bar(gp, x="mi", y="Fundo", orientation="h", color="Fundo", color_discrete_map=CORES_FUNDO,
                     text=gp["mi"].map(lambda v: num_br(v, 0)))
        fig.update_traces(textposition="outside", cliponaxis=False, hovertemplate="%{y}<br>R$ %{x:,.0f} mi<extra></extra>")
        fig.update_xaxes(title=None, showticklabels=False, range=[0, gp["mi"].max() * 1.3])
        fig.update_yaxes(title=None, showgrid=False, categoryorder="total ascending")
        mostrar(estilo(fig, max(240, 60 + 34 * len(gp)), legenda=False), gp[["Fundo", "Gestora", "Data-base", "PL"]], "patrimonio_liquido")
        fonte("aba Fundos da planilha.")

    if len(cf) > 1 and cf["Taxa média CDI+"].notna().any():
        f_tx = cf.sort_values("Taxa média CDI+", ascending=False).iloc[0]
        f_cc = cf.sort_values("5 maiores (%)", ascending=False).iloc[0]
        legenda_fig(10, f"{f_tx['Fundo']} paga a maior taxa média e é o mais concentrado" if f_tx["Fundo"] == f_cc["Fundo"]
                    else f"{f_tx['Fundo']} paga a maior taxa média; {f_cc['Fundo']} é o mais concentrado",
                    "Taxa média em CDI+ contra a participação dos 5 maiores devedores; tamanho pelo volume em carteira")
        fig = px.scatter(cf, x="5 maiores (%)", y="Taxa média CDI+", size="Volume", text="Fundo", color="Fundo", color_discrete_map=CORES_FUNDO, size_max=30 if COMPACTO else 60)
        fig.update_traces(textposition="top center", hovertemplate="%{text}<br>5 maiores: %{x:.1f}%<br>CDI + %{y:.2f}%<extra></extra>")
        fig.update_xaxes(title="Participação dos 5 maiores devedores", ticksuffix="%", showgrid=True, gridcolor="#EDF1F5")
        fig.update_yaxes(title="Taxa média (CDI + % a.a.)", ticksuffix="%")
        mostrar(estilo(fig, 420, legenda=False), cf[["Fundo", "Volume", "Taxa média CDI+", "5 maiores (%)"]], "taxa_e_concentracao")
        fonte()

# ---------------------------------------------------------------------------
# Pesquisa de operações (mesmo modelo de "operação" dos rankings)
# ---------------------------------------------------------------------------
def _sugerir(v):
    st.session_state["busca_ativo"] = v


with tpq:
    st.markdown('<p class="note">Busque por código ou pelo nome do devedor. Cada resultado é uma operação, como nos rankings: '
                'o mesmo ativo reunido em todos os fundos filtrados que o detêm.</p>', unsafe_allow_html=True)
    q = st.text_input("Pesquisar", placeholder="Ex.: nome do devedor ou código do ativo", key="busca_ativo", label_visibility="collapsed")
    ops_all = operacoes(df)
    # exemplos tirados da própria base: operações presentes em mais fundos
    sug = ops_all[ops_all["Nº fundos"] > 1].sort_values(["Nº fundos", "Volume"], ascending=False)["Devedor"].drop_duplicates().head(4 if COMPACTO else 6).tolist()
    if sug:
        cs = st.columns(len(sug) + 1)
        cs[0].markdown('<div class="sumline" style="margin-top:8px">Em mais fundos:</div>', unsafe_allow_html=True)
        for c, v in zip(cs[1:], sug):
            try:
                c.button(v, key=f"sug_{norm(v)}", on_click=_sugerir, args=(v,), width="stretch")
            except TypeError:
                c.button(v, key=f"sug_{norm(v)}", on_click=_sugerir, args=(v,))

    qn = norm(q.strip())
    if len(qn) < 2:
        st.markdown('<p class="note">Digite pelo menos 2 caracteres.</p>', unsafe_allow_html=True)
    else:
        x = df.copy()
        x["Chave"] = np.where(x["Codigo"].astype(str).str.len() > 3, x["Codigo"].astype(str).str.upper(), x["Ativo"].map(norm))
        achou = x["Ativo"].map(norm).str.contains(qn, regex=False) | x["Devedor"].map(norm).str.contains(qn, regex=False) | x["Codigo"].map(norm).str.contains(qn, regex=False)
        chaves = set(x.loc[achou, "Chave"])
        res = ops_all[ops_all["Chave"].isin(chaves)].sort_values(["Nº fundos", "Volume"], ascending=False)
        if res.empty:
            st.markdown(f'<p class="note">Nenhuma operação encontrada para “{q.strip()}” nos fundos filtrados.</p>', unsafe_allow_html=True)
        else:
            linhas_q = x[x["Chave"].isin(chaves)]
            st.markdown(f'<div class="sumline">{len(res)} operação(ões) · em {linhas_q["Fundo"].nunique()} fundo(s) · {brl(res["Volume"].sum())} somados</div>', unsafe_allow_html=True)
            limite = 20
            for _, op in res.head(limite).iterrows():
                a = linhas_q[linhas_q["Chave"] == op["Chave"]].sort_values("Valor", ascending=False)
                nomes = list(dict.fromkeys(a["Ativo"]))
                nf = int(op["Nº fundos"])
                badges = [f'<span class="bdg">{op["Indexador"]}</span>', f'<span class="bdg">{op["Instrumento"]}</span>',
                          f'<span class="bdg">{nf} fundo{"s" if nf > 1 else ""}</span>',
                          f'<span class="bdg">{taxa_txt(op["Taxa"], op["Indexador"])} média</span>' if pd.notna(op["Taxa"]) else ""]
                tx = a.loc[a["Indexador"] == op["Indexador"], "Taxa"].dropna()
                if nf > 1 and len(tx) > 1:
                    bps = (tx.max() - tx.min()) * 100
                    cls = "hi" if bps >= 200 else ("md" if bps >= 50 else "lo")
                    badges.append(f'<span class="bdg {cls}">{num_br(bps, 0)} bps entre fundos</span>')
                with st.container(border=True):
                    st.markdown(f'<div class="sc-id">{op["Codigo"] if len(str(op["Codigo"])) > 3 else "Sem código na planilha"}</div>'
                                f'<div class="sc-d">{nomes[0]}</div>'
                                + (f'<div class="sc-alias">Também na planilha como: {", ".join(nomes[1:])}</div>' if len(nomes) > 1 else "")
                                + f'<div class="sc-meta">{"".join(badges)}</div>'
                                + (f'<div class="sumline"><a href="{link(v="cra", id=op["Codigo"])}" target="_self">Abrir ficha da operação ›</a>&nbsp;&nbsp; '
                                   f'<a href="{link(v="devedor", d=op["Devedor"])}" target="_self">Ver devedor ›</a></div>' if len(str(op["Codigo"])) > 3 else ""),
                                unsafe_allow_html=True)
                    tb = pd.DataFrame({"Fundo": a["Fundo"].values})
                    if any(GESTORA.get(f) for f in a["Fundo"]):
                        tb["Gestora"] = [GESTORA.get(f, "") or "—" for f in a["Fundo"]]
                    tb["Taxa"] = [taxa_txt(t, i) for t, i in zip(a["Taxa"], a["Indexador"])]
                    if a["Vencimento"].notna().any():
                        tb["Vencimento"] = a["Vencimento"].dt.strftime("%d/%m/%Y").fillna("—").values
                    tb["Valor"] = (a["Valor"] / 1e3).round(0).values
                    tb["% da carteira do fundo"] = [round(v / df.loc[df["Fundo"] == f, "Valor"].sum() * 100, 2) for v, f in zip(a["Valor"], a["Fundo"])]
                    pct_pl = [(p if pd.notna(p) else (v / PL_FUNDO[f] * 100 if PL_FUNDO.get(f) else np.nan)) for p, v, f in zip(a["PctPL"], a["Valor"], a["Fundo"])]
                    if any(pd.notna(p) for p in pct_pl):
                        tb["% do PL"] = np.round(pct_pl, 2)
                    if a["Mes"].astype(str).str.len().gt(0).any():
                        tb["Mês"] = a["Mes"].values
                    if COMPACTO:
                        tb = tb[["Fundo", "Taxa", "Valor"]]
                    tabela(tb, column_config={"Valor": st.column_config.NumberColumn("Valor (R$ mil)", format="localized"),
                                              "% da carteira do fundo": st.column_config.NumberColumn(format="%.2f%%"),
                                              "% do PL": st.column_config.NumberColumn(format="%.2f%%")})
            if len(res) > limite:
                st.markdown(f'<p class="note">Mostrando as {limite} maiores de {len(res)} operações. Refine a busca para ver as demais.</p>', unsafe_allow_html=True)
            st.markdown('<div class="src">Diferença de taxa entre fundos, no mesmo indexador: 200 bps ou mais em vermelho, de 50 a 199 bps em amarelo, abaixo de 50 bps em verde. '
                        'Fonte: carteiras informadas nos relatórios de gestão dos fundos.</div>', unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Carteira
# ---------------------------------------------------------------------------
with t5:
    cart = df.copy()
    cart["% do fundo"] = (cart["Valor"] / cart.groupby("Fundo")["Valor"].transform("sum") * 100).round(2)
    cart["Valor"] = cart["Valor"].round(2)
    cart["Taxa"] = [taxa_txt(t, i) for t, i in zip(cart["Taxa"], cart["Indexador"])]
    cols = ["Fundo", "Ativo", "Devedor", "Codigo", "Instrumento", "Valor", "% do fundo", "Indexador", "Taxa"]
    cols += [c for c in ["Segmento", "Vencimento", "Duration", "Rating"] if (cart[c].astype(str).str.strip().replace({"NaT": "", "nan": ""}) != "").any()]
    cart = cart.sort_values(["Fundo", "Valor"], ascending=[True, False])
    cart["Valor"] = (cart["Valor"] / 1e3).round(0)
    if COMPACTO:
        cols = ["Fundo", "Ativo", "Codigo", "Valor", "Taxa"]
    tabela_nav(cart[cols], [{"v": "cra", "id": c} if len(str(c)) > 3 else None for c in cart["Codigo"]], "carteira", height=460 if COMPACTO else 560, column_config={
        "Codigo": st.column_config.TextColumn("Código"),
        "Valor": st.column_config.NumberColumn("Valor (R$ mil)", format="localized"),
        "% do fundo": st.column_config.NumberColumn("% do fundo", format="%.2f%%"),
        "Vencimento": st.column_config.DateColumn(format="DD/MM/YYYY"),
    })
    exp = df.rename(columns={"Codigo": "codigo_ativo", "Taxa": "taxa_aa"}).copy()
    exp.columns = [norm(c) if c not in ("codigo_ativo", "taxa_aa") else c for c in exp.columns]
    c1, c2 = st.columns([1, 3])
    c1.download_button("Exportar CSV (pt-BR)", exp.to_csv(index=False, sep=";", decimal=",").encode("utf-8-sig"),
                       file_name="carteiras_filtradas.csv", mime="text/csv", type="primary")
    c2.markdown('<p class="note">Exporta o que está filtrado, com separador ponto e vírgula e vírgula decimal, pronto para o Excel em português.</p>', unsafe_allow_html=True)

st.markdown('<div class="rodape">Dados das carteiras publicadas pelos fundos e dos documentos das emissões. Não constitui recomendação de investimento.</div>',
            unsafe_allow_html=True)
