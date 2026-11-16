"""
Monitor de Crédito — piloto interno

Lê a planilha Monitor_Credito_base_fundos.xlsx (na mesma pasta do app) e organiza a informação em camadas:
Fundos → Fundo → CRA → Devedor. Cada camada tem endereço próprio (?v=...), então o botão voltar do
navegador funciona e o link pode ser compartilhado.
"""
from __future__ import annotations

import html
import io
import re
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Monitor de Crédito", page_icon="📊", layout="wide")

ARQUIVO = "Monitor_Credito_base_fundos.xlsx"
# CPF das partes (avalistas, devedores pessoa física): False mostra mascarado (***.867.360-**); True mostra completo.
MOSTRAR_CPF_COMPLETO = False
NAVY, INK, MUTED, LINE, BLUE, ORANGE, RED = "#0F2A4A", "#16181B", "#6A6F76", "#E6E8EB", "#1F4E8C", "#C2410C", "#A32020"
HOJE = pd.Timestamp.today().normalize()

# ---------------------------------------------------------------------------
# Estilo
# ---------------------------------------------------------------------------
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Schibsted+Grotesk:wght@400;500;600;700;800&family=Newsreader:ital,opsz,wght@0,6..72,400;1,6..72,400&display=swap');
html, body, .stApp, button, input, select, textarea {{ font-family: 'Schibsted Grotesk', 'Segoe UI', system-ui, sans-serif; }}
.stApp {{ background: #FFFFFF; }}
.block-container {{ padding-top: 1.6rem; max-width: 1280px; }}
.topo {{ background: {NAVY}; color: #fff; padding: 26px 32px 22px; margin-bottom: 14px; }}
.topo .t {{ font-size: 30px; font-weight: 800; letter-spacing: -0.02em; }}
.topo .s {{ font-size: 14px; color: rgba(255,255,255,0.75); margin-top: 4px; }}
.trilha {{ font-size: 14px; color: {MUTED}; margin: 2px 0 10px; }}
.trilha a {{ color: {BLUE}; text-decoration: none; font-weight: 600; }}
.trilha a:hover {{ text-decoration: underline; }}
.cab .k {{ font-size: 14px; font-weight: 600; color: {MUTED}; }}
.cab .t {{ font-size: 40px; font-weight: 800; letter-spacing: -0.025em; line-height: 1.1; margin: 4px 0 6px; color: {INK}; }}
.cab .d {{ font-family: 'Newsreader', Georgia, serif; font-size: 19px; color: #3A3E44; margin-bottom: 18px; }}
.kpis {{ display: grid; grid-template-columns: repeat(var(--n, 5), minmax(0, 1fr)); border-top: 1px solid {LINE}; border-bottom: 1px solid {LINE}; margin: 6px 0 26px; }}
.kpi {{ padding: 16px 14px 16px 0; border-right: 1px solid {LINE}; margin-right: 14px; min-width: 0; }}
.kpi:last-child {{ border-right: none; }}
.kpi .l {{ font-size: 13px; color: {MUTED}; }}
.kpi .v {{ font-size: 26px; font-weight: 700; color: {INK}; letter-spacing: -0.01em; line-height: 1.3; }}
.kpi .n {{ font-size: 12.5px; color: {MUTED}; }}
@media (max-width: 900px) {{ .kpis {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }} .kpi {{ border-right: none; }} }}
.h2 {{ font-size: 22px; font-weight: 700; color: {INK}; margin: 30px 0 10px; padding-top: 20px; border-top: 1px solid {LINE}; }}
.nota {{ font-family: 'Newsreader', Georgia, serif; font-size: 16px; color: #3A3E44; line-height: 1.55; }}
.src {{ font-size: 12px; color: {MUTED}; margin-top: 4px; }}
.alerta {{ background: #FBEAEA; border-left: 5px solid {RED}; padding: 14px 18px; margin: 4px 0 20px; color: #6E1414; font-size: 15.5px; }}
.alerta b {{ color: #8E1B1B; }}
.aviso {{ background: #F5F6F7; border-left: 5px solid {MUTED}; padding: 12px 16px; margin: 4px 0 18px; font-size: 15px; color: #3A3E44; }}
.grade {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 0 28px; }}
.campo {{ padding: 11px 0; border-bottom: 1px solid {LINE}; }}
.campo .l {{ font-size: 12.5px; color: {MUTED}; }}
.campo .v {{ font-size: 16px; color: {INK}; font-weight: 500; }}
@media (max-width: 900px) {{ .grade {{ grid-template-columns: 1fr; }} }}
table.tb {{ width: 100%; border-collapse: collapse; font-size: 14.5px; font-variant-numeric: tabular-nums; }}
table.tb th {{ text-align: left; font-size: 12px; font-weight: 700; color: {MUTED}; text-transform: uppercase; letter-spacing: 0.03em;
              background: #F5F6F7; padding: 12px 12px; border-bottom: 1px solid {LINE}; }}
table.tb td {{ padding: 13px 12px; border-bottom: 1px solid {LINE}; vertical-align: middle; }}
table.tb .num {{ text-align: right; }}
table.tb tr.lk {{ position: relative; }}
table.tb tr.lk:hover td {{ background: #EEF3FA; cursor: pointer; }}
table.tb a.cover::after {{ content: ""; position: absolute; inset: 0; }}
table.tb a.row {{ color: {INK}; text-decoration: none; font-weight: 700; }}
table.tb .sub {{ display: block; font-size: 12.5px; color: {MUTED}; font-weight: 400; margin-top: 2px; }}
table.tb .seta {{ color: {BLUE}; font-weight: 700; font-size: 18px; text-align: right; }}
.bar {{ height: 10px; background: #1F7A4D; border-radius: 2px; }}
.bdg {{ display: inline-block; font-size: 12px; font-weight: 600; padding: 3px 10px; border-radius: 999px; border: 1px solid {LINE}; background: #fff; }}
.bdg.red {{ background: #FBEAEA; border-color: #F1C9C9; color: #8E1B1B; }}
.bdg.blue {{ background: #EAF0F8; border-color: #C9D6EA; color: #1F3F73; }}
.bdg.gray {{ color: {MUTED}; }}
div.stButton > button {{ font-size: 16px; font-weight: 600; min-height: 46px; padding: 6px 18px; border-radius: 6px; }}
div[data-testid="stTextInput"] input {{ font-size: 16px; min-height: 46px; }}
div[data-testid="stDownloadButton"] button {{ font-size: 14px; min-height: 40px; }}
@media (max-width: 640px) {{ .topo {{ padding: 18px 18px 16px; }} .topo .t {{ font-size: 23px; }} .cab .t {{ font-size: 28px; }} .kpi .v {{ font-size: 20px; }} }}
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------
def H(t) -> str:
    return html.escape("" if t is None or (isinstance(t, float) and np.isnan(t)) else str(t))


def norm(s) -> str:
    s = unicodedata.normalize("NFD", "" if s is None else str(s))
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in s if unicodedata.category(c) != "Mn").lower())


def vazio(v) -> bool:
    return v is None or (isinstance(v, float) and np.isnan(v)) or (isinstance(v, str) and v.strip() in ("", "nan", "None")) or v is pd.NaT


def num_br(v, dec=0) -> str:
    if vazio(v):
        return "—"
    return f"{float(v):,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def brl(v) -> str:
    """Escala automática para textos e indicadores."""
    if vazio(v):
        return "—"
    a = abs(v)
    if a >= 1e9:
        return f"R$ {num_br(v / 1e9, 2)} bi"
    if a >= 1e6:
        return f"R$ {num_br(v / 1e6, 1)} mi"
    if a >= 1e3:
        return f"R$ {num_br(v / 1e3, 0)} mil"
    return f"R$ {num_br(v, 2)}"


def mil(v) -> str:
    """Tabelas: R$ mil."""
    return "—" if vazio(v) else num_br(v / 1e3, 0)


def pct(v, dec=1) -> str:
    return "—" if vazio(v) else f"{num_br(v * 100, dec)}%"


def taxa_txt(t, idx) -> str:
    if vazio(t):
        return "—"
    idx = "" if vazio(idx) else str(idx)
    if idx.upper().startswith("CDI") and "%" not in idx:
        return f"CDI + {num_br(t * 100, 2)}%"
    if idx.upper().startswith("IPCA"):
        return f"IPCA + {num_br(t * 100, 2)}%"
    if "%" in idx:
        return f"{num_br(t * 100, 1)}% do CDI"
    return f"{num_br(t * 100, 2)}% a.a."


def data_br(v) -> str:
    if vazio(v):
        return "—"
    try:
        return pd.Timestamp(v).strftime("%d/%m/%Y")
    except Exception:
        return str(v)


def mes_br(v) -> str:
    if vazio(v):
        return "—"
    m = re.match(r"(\d{4})-(\d{2})", str(v))
    if not m:
        return str(v)
    nomes = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
    return f"{nomes[int(m.group(2)) - 1]}/{m.group(1)}"


def mascara(doc) -> str:
    """CPF mascarado; CNPJ aparece inteiro (não é dado pessoal)."""
    if vazio(doc):
        return "—"
    d = str(doc)
    if MOSTRAR_CPF_COMPLETO:
        return d
    m = re.match(r"^(\d{3})\.(\d{3})\.(\d{3})-(\d{2})$", d)
    return f"***.{m.group(2)}.{m.group(3)}-**" if m else d


def link(**params) -> str:
    from urllib.parse import urlencode
    return "?" + html.escape(urlencode({k: str(v) for k, v in params.items() if v is not None}), quote=True)


def ir(**params):
    st.query_params.clear()
    for k, v in params.items():
        st.query_params[k] = v
    st.rerun()


def tabela_html(cab: list[tuple[str, bool]], linhas: list[tuple[str | None, list[str]]]) -> str:
    """cab: (título, numérica?). linhas: (link ou None, células já em HTML). Linha com link vira clicável."""
    th = "".join(f'<th class="{"num" if n else ""}">{H(t)}</th>' for t, n in cab) + "<th></th>"
    corpo = ""
    for href, cels in linhas:
        tds = "".join(f'<td class="{"num" if cab[i][1] else ""}">{c}</td>' for i, c in enumerate(cels))
        if href:
            corpo += f'<tr class="lk">{tds}<td class="seta"><a class="row cover" href="{href}" target="_self" aria-label="Abrir">›</a></td></tr>'
        else:
            corpo += f"<tr>{tds}<td></td></tr>"
    return f'<div style="overflow-x:auto"><table class="tb"><thead><tr>{th}</tr></thead><tbody>{corpo}</tbody></table></div>'


def kpis(itens):
    st.markdown(f'<div class="kpis" style="--n:{len(itens)}">' + "".join(
        f'<div class="kpi"><div class="l">{H(l)}</div><div class="v">{H(v)}</div><div class="n">{H(n)}</div></div>' for l, v, n in itens) + "</div>",
        unsafe_allow_html=True)


def campos(pares):
    st.markdown('<div class="grade">' + "".join(
        f'<div class="campo"><div class="l">{H(l)}</div><div class="v">{v}</div></div>' for l, v in pares) + "</div>", unsafe_allow_html=True)


def mostrar_fig(fig, altura=320):
    fig.update_layout(template="simple_white", height=altura, margin=dict(l=8, r=12, t=10, b=8), separators=",.",
                      font=dict(family="Schibsted Grotesk, Segoe UI, sans-serif", size=13, color=INK), dragmode=False,
                      legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, title=None), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    fig.update_xaxes(fixedrange=True, linecolor=LINE)
    fig.update_yaxes(fixedrange=True, gridcolor="#EEF0F2", linecolor=LINE)
    try:
        st.plotly_chart(fig, width="stretch", config={"displaylogo": False, "modeBarButtons": [["toImage"]]})
    except TypeError:
        st.plotly_chart(fig, use_container_width=True, config={"displaylogo": False, "modeBarButtons": [["toImage"]]})


# ---------------------------------------------------------------------------
# Dados
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def carregar(conteudo: bytes | None, versao: float) -> dict[str, pd.DataFrame]:
    fonte = io.BytesIO(conteudo) if conteudo else ARQUIVO
    texto = {c: str for c in ["Matricula", "Codigo", "Codigo_IF", "CPF_CNPJ", "CNPJ_CPF_Devedor", "CNPJ_Securitizadora", "Mes_Ref", "Vencimento", "Inicio"]}
    abas = pd.read_excel(fonte, sheet_name=None, dtype=texto)
    out = {}
    for nome in ["Fundos", "Carteira", "CRA", "Fluxo", "Partes", "Garantias", "Imoveis", "Despesas"]:
        d = abas.get(nome, pd.DataFrame())
        d = d.dropna(how="all")
        out[nome] = d.reset_index(drop=True)
    for c in ["Data_Emissao", "Data_Vencimento", "Data_Emissao_Lastro"]:
        if c in out["CRA"]:
            out["CRA"][c] = pd.to_datetime(out["CRA"][c], errors="coerce")
    if "Data_Pagamento" in out["Fluxo"]:
        out["Fluxo"]["Data_Pagamento"] = pd.to_datetime(out["Fluxo"]["Data_Pagamento"], errors="coerce")
    for d in out.values():
        for c in d.columns:
            if d[c].dtype == object:
                d[c] = d[c].where(d[c].notna(), None)
    return out


with st.sidebar:
    st.markdown("### Base de dados")
    up = st.file_uploader("Usar outra planilha (opcional)", type=["xlsx"])

try:
    versao = Path(ARQUIVO).stat().st_mtime if Path(ARQUIVO).exists() else 0
    D = carregar(up.getvalue() if up else None, versao)
except FileNotFoundError:
    st.error(f"Não encontrei a planilha {ARQUIVO} na pasta do app. Envie pela barra lateral.")
    st.stop()

FUN, CAR, CRA, FLX, PRT, GAR, IMV, DSP = (D[k] for k in ["Fundos", "Carteira", "CRA", "Fluxo", "Partes", "Garantias", "Imoveis", "Despesas"])
if FUN.empty or CAR.empty:
    st.error("A planilha precisa das abas Fundos e Carteira preenchidas.")
    st.stop()

# último mês de cada fundo (sem mês, considera a linha mais recente)
FUN["_ord"] = FUN["Mes_Ref"].fillna("").astype(str)
FUN_ULT = FUN.sort_values("_ord").groupby("Fundo").tail(1).set_index("Fundo")
CAR["_ord"] = CAR["Mes_Ref"].fillna("").astype(str)
ult_mes = CAR.groupby("Fundo")["_ord"].transform("max")
CART = CAR[CAR["_ord"] == ult_mes].copy()
CART["Devedor_Final"] = CART["Devedor"]
CRA_IDX = CRA.set_index("Codigo_IF") if len(CRA) else pd.DataFrame()
for i, r in CART.iterrows():
    if r["Codigo"] in CRA_IDX.index and not vazio(CRA_IDX.loc[r["Codigo"], "Devedor"]):
        CART.at[i, "Devedor_Final"] = CRA_IDX.loc[r["Codigo"], "Devedor"]
FUNDOS_COM_CARTEIRA = set(CART["Fundo"])


def grupo_de(devedor):
    if len(CRA) and "Grupo_Economico" in CRA:
        g = CRA.loc[CRA["Devedor"] == devedor, "Grupo_Economico"].dropna()
        if len(g):
            return g.iloc[0]
    return None


def situacao(codigo):
    if codigo in CRA_IDX.index:
        s = CRA_IDX.loc[codigo, "Situacao"]
        return None if vazio(s) else s
    return None


def bdg_situacao(s):
    if vazio(s):
        return ""
    cls = "red" if any(k in norm(s) for k in ["vencido", "inadimpl", "renegoc"]) else "blue"
    return f'<span class="bdg {cls}">{H(s)}</span>'


# ---------------------------------------------------------------------------
# Topo, busca e navegação
# ---------------------------------------------------------------------------
Q = st.query_params
V = Q.get("v", "fundos")

st.markdown(f'<div class="topo"><div class="t">Monitor de Crédito</div>'
            f'<div class="s">{len(FUN_ULT)} fundo{"s" if len(FUN_ULT) != 1 else ""} na base · {len(FUNDOS_COM_CARTEIRA)} com carteira carregada · '
            f'{len(CRA)} CRA com documentos</div></div>',
            unsafe_allow_html=True)

c1, c2, c3, c4 = st.columns([1, 1, 1, 2.4], vertical_alignment="bottom")
for col, rot, alvo in [(c1, "Fundos", "fundos"), (c2, "Ativos", "ativos"), (c3, "Devedores", "devedores")]:
    ativo = V == alvo or (alvo == "fundos" and V == "fundo") or (alvo == "ativos" and V == "cra") or (alvo == "devedores" and V == "devedor")
    if col.button(rot, type="primary" if ativo else "secondary", use_container_width=True, key=f"nav_{alvo}"):
        ir(v=alvo)
busca = c4.text_input("Buscar", placeholder="Buscar fundo, código do ativo ou devedor", label_visibility="collapsed", key="busca")


def trilha(*itens):
    partes = []
    for rot, href in itens:
        partes.append(f'<a href="{href}" target="_self">{H(rot)}</a>' if href else f"<span>{H(rot)}</span>")
    st.markdown('<div class="trilha">' + "  ›  ".join(partes) + "</div>", unsafe_allow_html=True)


def cabecalho(kicker, titulo, deck=""):
    st.markdown(f'<div class="cab"><div class="k">{kicker}</div><div class="t">{H(titulo)}</div>'
                + (f'<div class="d">{deck}</div>' if deck else "") + "</div>", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Busca
# ---------------------------------------------------------------------------
if busca and len(busca.strip()) >= 2:
    q = norm(busca)
    trilha(("Busca", None))
    cabecalho("Busca", f"Resultados para “{busca.strip()}”")
    linhas = []
    for f, r in FUN_ULT.iterrows():
        if q in norm(f) or q in norm(r.get("Nome_Fundo")) or q in norm(r.get("Gestora")):
            linhas.append((link(v="fundo", f=f), ['<span class="bdg gray">Fundo</span>', f"<b>{H(f)}</b><span class='sub'>{H(r.get('Nome_Fundo'))}</span>"]))
    vistos = set()
    for _, r in CART.iterrows():
        if (q in norm(r["Codigo"]) or q in norm(r["Ativo"])) and r["Codigo"] not in vistos:
            vistos.add(r["Codigo"])
            linhas.append((link(v="cra", id=r["Codigo"]), ['<span class="bdg gray">Ativo</span>', f"<b>{H(r['Ativo'])}</b><span class='sub'>{H(r['Codigo'])}</span>"]))
    devs = set(CART["Devedor_Final"].dropna()) | set(CRA["Devedor"].dropna() if len(CRA) else [])
    for d in sorted(devs):
        if q in norm(d) or q in norm(grupo_de(d)):
            linhas.append((link(v="devedor", d=d), ['<span class="bdg gray">Devedor</span>', f"<b>{H(d)}</b><span class='sub'>{H(grupo_de(d) or '')}</span>"]))
    if linhas:
        st.markdown(tabela_html([("Tipo", False), ("Resultado", False)], linhas), unsafe_allow_html=True)
    else:
        st.markdown('<p class="nota">Nada encontrado.</p>', unsafe_allow_html=True)
    st.stop()


# ---------------------------------------------------------------------------
# Camada 0: fundos
# ---------------------------------------------------------------------------
def tela_fundos():
    trilha(("Fundos", None))
    cabecalho("Visão de mercado", "Fundos", "Quanto cada fundo tem de patrimônio líquido. Clique num fundo para abrir a carteira.")
    pf = FUN_ULT.reset_index()
    pf = pf[pf["PL_RS"].notna()].sort_values("PL_RS", ascending=False)
    if pf.empty:
        st.info("Nenhum fundo com PL preenchido na aba Fundos.")
        return
    tot = pf["PL_RS"].sum()
    kpis([("PL somado", brl(tot), f"{len(pf)} fundos"), ("Maior fundo", pf.iloc[0]["Fundo"], brl(pf.iloc[0]["PL_RS"])),
          ("PL mediano", brl(pf["PL_RS"].median()), ""), ("5 maiores fundos", pct(pf["PL_RS"].head(5).sum() / tot, 0), "do PL somado"),
          ("Gestoras", str(pf["Gestora"].nunique()), "")])
    a, b, c = st.columns([1.1, 2, 1.6], vertical_alignment="bottom")
    modo = a.radio("Agrupar", ["Por fundo", "Por gestora"], horizontal=True, label_visibility="collapsed")
    filtro = norm(b.text_input("Filtrar", placeholder="Filtrar fundo ou gestora", label_visibility="collapsed", key="f_fundos"))
    if modo == "Por fundo":
        t = pf if not filtro else pf[pf["Fundo"].map(norm).str.contains(filtro) | pf["Gestora"].map(norm).str.contains(filtro)]
        c.markdown(f'<div class="src" style="text-align:right">{len(t)} fundos · {brl(t["PL_RS"].sum())}</div>', unsafe_allow_html=True)
        mx = t["PL_RS"].max()
        linhas = []
        for _, r in t.iterrows():
            n_at = int((CART["Fundo"] == r["Fundo"]).sum())
            sub = H(r.get("Gestora")) + ("" if r["Fundo"] in FUNDOS_COM_CARTEIRA else " · carteira não carregada")
            linhas.append((link(v="fundo", f=r["Fundo"]), [
                f"<b>{H(r['Fundo'])}</b><span class='sub'>{sub}</span>",
                f'<div class="bar" style="width:{r["PL_RS"] / mx * 100:.0f}%"></div>', f"<b>{brl(r['PL_RS'])}</b>",
                pct(r["PL_RS"] / tot), str(n_at) if n_at else "—"]))
        st.markdown(tabela_html([("Fundo", False), ("Patrimônio líquido", False), ("", True), ("% do total", True), ("Ativos", True)], linhas), unsafe_allow_html=True)
    else:
        g = pf.groupby("Gestora").agg(Fundos=("Fundo", list), PL=("PL_RS", "sum")).reset_index().sort_values("PL", ascending=False)
        if filtro:
            g = g[g["Gestora"].map(norm).str.contains(filtro) | g["Fundos"].map(lambda l: any(filtro in norm(x) for x in l))]
        c.markdown(f'<div class="src" style="text-align:right">{len(g)} gestoras · {brl(g["PL"].sum())}</div>', unsafe_allow_html=True)
        mx = g["PL"].max()
        linhas = []
        for _, r in g.iterrows():
            n_at = int(CART["Fundo"].isin(r["Fundos"]).sum())
            alvo = link(v="fundo", f=r["Fundos"][0]) if len(r["Fundos"]) == 1 else None
            linhas.append((alvo, [f"<b>{H(r['Gestora'])}</b><span class='sub'>{H(', '.join(r['Fundos']))}</span>", str(len(r["Fundos"])),
                                  f'<div class="bar" style="width:{r["PL"] / mx * 100:.0f}%"></div>', f"<b>{brl(r['PL'])}</b>", pct(r["PL"] / tot),
                                  str(n_at) if n_at else "—"]))
        st.markdown(tabela_html([("Gestora", False), ("Fundos", True), ("Patrimônio líquido", False), ("", True), ("% do total", True), ("Ativos", True)], linhas),
                    unsafe_allow_html=True)
    st.markdown('<div class="src">Fonte: relatórios mensais dos fundos (aba Fundos da planilha).</div>', unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Camada 1: fundo
# ---------------------------------------------------------------------------
def tela_fundo(f):
    if f not in FUN_ULT.index:
        st.warning("Fundo não encontrado.")
        return
    r = FUN_ULT.loc[f]
    trilha(("Fundos", link(v="fundos")), (f, None))
    cabecalho(f"{H(r.get('Gestora'))} · " + (mes_br(r.get('Mes_Ref')) if not vazio(r.get('Mes_Ref')) else "mês de referência não informado"), f"{f}", H(r.get("Nome_Fundo")))
    x = CART[CART["Fundo"] == f].copy()
    pl = r.get("PL_RS")
    if x.empty:
        st.markdown('<div class="aviso">A carteira deste fundo ainda não foi carregada na planilha.</div>', unsafe_allow_html=True)
        campos([("Patrimônio líquido", brl(pl)), ("Gestora", H(r.get("Gestora"))), ("Administrador", H(r.get("Administrador")))])
        return
    cra = x[x["Tipo_Ativo"] == "CRA"]
    cotas = x[x["Tipo_Ativo"].astype(str).str.startswith("Cota")]
    cx = x[x["Tipo_Ativo"] == "Caixa"]["Valor_RS"].sum()
    xc = cra[cra["Indexador"].astype(str).str.upper().str.startswith("CDI") & cra["Taxa_aa"].notna()]
    tx_cdi = (xc["Taxa_aa"] * xc["Valor_RS"]).sum() / xc["Valor_RS"].sum() if len(xc) else None
    dur = cra[cra["Duration_anos"].notna()]
    dur_m = (dur["Duration_anos"] * dur["Valor_RS"]).sum() / dur["Valor_RS"].sum() if len(dur) else None
    alertas = [c for c in x["Codigo"] if situacao(c) and "vencido" in norm(situacao(c))]
    kpis([("Patrimônio líquido", brl(pl), f"{num_br(r.get('Cotas_Emitidas'))} cotas"),
          ("Em CRA", pct(cra["Valor_RS"].sum() / pl) if pl else "—", f"{len(cra)} operações"),
          ("Em cotas de fundos", pct(cotas["Valor_RS"].sum() / pl) if pl else "—", f"{len(cotas)} posições"),
          ("Taxa média em CDI+", taxa_txt(tx_cdi, "CDI") if tx_cdi else "—", "CRAs, ponderada pelo valor"),
          ("Duration média", f"{num_br(dur_m, 1)} anos" if dur_m else "—", "CRAs com duration informada")])
    if alertas:
        nomes = ", ".join(f'<a href="{link(v="cra", id=c)}" target="_self">{H(x.loc[x["Codigo"] == c, "Ativo"].iloc[0])}</a>' for c in alertas)
        st.markdown(f'<div class="alerta"><b>Atenção:</b> {len(alertas)} ativo(s) da carteira constam como vencidos e não repactuados nos documentos da emissão: {nomes}.</div>',
                    unsafe_allow_html=True)

    st.markdown('<div class="h2">Carteira</div>', unsafe_allow_html=True)
    st.markdown('<p class="nota">Clique numa linha para abrir a ficha do ativo.</p>', unsafe_allow_html=True)
    filtro = st.radio("Mostrar", ["Todos", "CRA", "Cotas de fundos"], horizontal=True, label_visibility="collapsed", key="f_tipo")
    y = x if filtro == "Todos" else (cra if filtro == "CRA" else cotas)
    linhas = []
    for _, a in y.sort_values("Valor_RS", ascending=False).iterrows():
        if a["Tipo_Ativo"] == "Caixa":
            linhas.append((None, ["<b>Caixa</b>", "—", "—", "—", mil(a["Valor_RS"]), pct(a["Pct_PL"]), "—", ""]))
            continue
        tem_doc = a["Codigo"] in CRA_IDX.index
        sub = H(a["Codigo"]) + (" · ficha completa" if tem_doc else "")
        linhas.append((link(v="cra", id=a["Codigo"]), [
            f"<b>{H(a['Ativo'])}</b><span class='sub'>{sub}</span>", H(a["Tipo_Ativo"]),
            H(a["Devedor_Final"]) if not vazio(a["Devedor_Final"]) else "—", taxa_txt(a["Taxa_aa"], a["Indexador"]),
            mil(a["Valor_RS"]), pct(a["Pct_PL"]), mes_br(a.get("Vencimento")), bdg_situacao(situacao(a["Codigo"]))]))
    st.markdown(tabela_html([("Ativo", False), ("Tipo", False), ("Devedor", False), ("Taxa", False), ("Valor (R$ mil)", True),
                             ("% do PL", True), ("Vencimento", False), ("Situação", False)], linhas), unsafe_allow_html=True)
    st.markdown(f'<div class="src">Fonte: {H(r.get("Fonte"))}. Taxa e vencimento como informados pelo fundo.</div>', unsafe_allow_html=True)

    st.markdown('<div class="h2">Composição</div>', unsafe_allow_html=True)
    g1, g2 = st.columns(2, gap="large")
    with g1:
        s = x[x["Tipo_Ativo"] != "Caixa"].groupby(x["Setor"].fillna("Sem setor (cotas de fundos)"))["Valor_RS"].sum().sort_values()
        fig = go.Figure(go.Bar(x=s.values / 1e6, y=s.index, orientation="h", marker_color=BLUE,
                               text=[f"{num_br(v / 1e6, 1)}" for v in s.values], textposition="outside", cliponaxis=False))
        fig.update_xaxes(showticklabels=False, range=[0, s.max() / 1e6 * 1.3])
        st.markdown("**Por setor** · R$ milhões", unsafe_allow_html=True)
        mostrar_fig(fig, 60 + 34 * len(s))
    with g2:
        s = x[x["Tipo_Ativo"] != "Caixa"].groupby("Devedor_Final")["Valor_RS"].sum().sort_values().tail(10)
        fig = go.Figure(go.Bar(x=s.values / pl * 100, y=s.index, orientation="h", marker_color=NAVY,
                               text=[f"{num_br(v / pl * 100, 1)}%" for v in s.values], textposition="outside", cliponaxis=False))
        fig.update_xaxes(showticklabels=False, range=[0, s.max() / pl * 130])
        st.markdown("**Maiores devedores** · % do PL (CRAs; cotas de fundos não têm devedor único)", unsafe_allow_html=True)
        mostrar_fig(fig, 60 + 34 * len(s))

    outros = [o for o in FUNDOS_COM_CARTEIRA if o != f]
    st.markdown('<div class="h2">Comparação com outros fundos</div>', unsafe_allow_html=True)
    if not outros:
        st.markdown('<p class="nota">A comparação aparece quando houver a carteira de outro fundo na planilha.</p>', unsafe_allow_html=True)
    else:
        linhas = []
        for o in [f] + outros:
            z = CART[CART["Fundo"] == o]
            plo = FUN_ULT.loc[o, "PL_RS"] if o in FUN_ULT.index else np.nan
            zc = z[(z["Tipo_Ativo"] == "CRA") & z["Indexador"].astype(str).str.upper().str.startswith("CDI") & z["Taxa_aa"].notna()]
            t = (zc["Taxa_aa"] * zc["Valor_RS"]).sum() / zc["Valor_RS"].sum() if len(zc) else None
            linhas.append((link(v="fundo", f=o), [f"<b>{H(o)}</b>", brl(plo), str(len(z)), pct(z.loc[z["Tipo_Ativo"] == "CRA", "Valor_RS"].sum() / plo) if plo else "—",
                                                  taxa_txt(t, "CDI") if t else "—"]))
        st.markdown(tabela_html([("Fundo", False), ("PL", True), ("Ativos", True), ("Em CRA", True), ("Taxa média CDI+", False)], linhas), unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Camada 2: CRA
# ---------------------------------------------------------------------------
def tela_cra(cod):
    pos = CART[CART["Codigo"] == cod]
    tem = cod in CRA_IDX.index
    if pos.empty and not tem:
        st.warning("Ativo não encontrado.")
        return
    nome = CRA_IDX.loc[cod, "Nome_Ativo"] if tem else pos.iloc[0]["Ativo"]
    fundo0 = pos.iloc[0]["Fundo"] if len(pos) else None
    trilha(("Fundos", link(v="fundos")), *( [(fundo0, link(v="fundo", f=fundo0))] if fundo0 else [] ), (str(nome), None))
    if not tem:
        a = pos.iloc[0]
        cabecalho(f"{H(a['Tipo_Ativo'])} · {H(cod)}", str(nome))
        st.markdown('<div class="aviso">Os documentos deste ativo ainda não foram carregados. Abaixo, só o que consta na carteira dos fundos.</div>', unsafe_allow_html=True)
        campos([("Tipo", H(a["Tipo_Ativo"])), ("Classe", H(a["Classe"])), ("Indexador", H(a["Indexador"])),
                ("Taxa informada", taxa_txt(a["Taxa_aa"], a["Indexador"])), ("Vencimento", mes_br(a.get("Vencimento"))), ("Setor", H(a.get("Setor")))])
    else:
        c = CRA_IDX.loc[cod]
        dev = c["Devedor"]
        cabecalho(f"CRA · {H(cod)} · {H(c['Securitizadora'])}", str(nome),
                  f'Devedor: <a href="{link(v="devedor", d=dev)}" target="_self"><b>{H(dev)}</b></a>'
                  + (f" · {H(c['Grupo_Economico'])}" if not vazio(c.get("Grupo_Economico")) else ""))
        s = c.get("Situacao")
        if not vazio(s) and "vencido" in norm(s):
            dias = (HOJE - pd.Timestamp(c["Data_Vencimento"])).days if not vazio(c.get("Data_Vencimento")) else None
            st.markdown(f'<div class="alerta"><b>{H(s)}.</b> Vencimento em {data_br(c["Data_Vencimento"])}'
                        + (f", há {dias} dias" if dias and dias > 0 else "") + f'. Fonte: {H(c.get("Fonte_Situacao"))}.</div>', unsafe_allow_html=True)
        prazo = (pd.Timestamp(c["Data_Vencimento"]) - pd.Timestamp(c["Data_Emissao"])).days / 365.25 if not vazio(c.get("Data_Vencimento")) else None
        kpis([("Valor da emissão", brl(c["Valor_Total_RS"]), f"{num_br(c.get('Quantidade'))} CRA de {brl(c.get('Valor_Unitario_RS'))}"),
              ("Remuneração", taxa_txt(c["Taxa_aa"], c["Indexador"]), "na emissão"),
              ("Emissão", data_br(c["Data_Emissao"]), f"prazo de {num_br(prazo, 1)} anos" if prazo else ""),
              ("Vencimento", data_br(c["Data_Vencimento"]), H(s) if not vazio(s) else ""),
              ("Nos fundos da base", brl(pos["Valor_RS"].sum()) if len(pos) else "—", f"{pos['Fundo'].nunique()} fundo(s)")])

        st.markdown('<div class="h2">Características</div>', unsafe_allow_html=True)
        campos([("Securitizadora", H(c["Securitizadora"])), ("Emissão e série", f"{H(c['Numero_Emissao'])} emissão, série {H(c['Serie'])}"),
                ("Classe", H(c["Classe"])), ("Lastro", H(c.get("Lastro_Identificacao") or c.get("Tipo_Lastro"))),
                ("Produto", f"{H(c.get('Produto'))}, {num_br(c.get('Sacas_60kg'))} sacas" if not vazio(c.get("Produto")) else "—"),
                ("Safras", H(c.get("Safras"))), ("Remuneração", H(c.get("Remuneracao_Texto"))),
                ("Agente fiduciário", H(c.get("Agente_Fiduciario"))), ("Coordenador líder", H(c.get("Coordenador_Lider"))),
                ("Custodiante", H(c.get("Custodiante"))), ("Escriturador", H(c.get("Escriturador"))), ("Auditor", H(c.get("Auditor")))])

        f = FLX[FLX["Codigo_IF"] == cod].sort_values("Parcela") if len(FLX) else pd.DataFrame()
        if len(f):
            st.markdown('<div class="h2">Cronograma de amortização</div>', unsafe_allow_html=True)
            saldo, am, sal = 1.0, [], []
            for p in f["Pct_Amortizacao"].fillna(0):
                a_ = saldo * float(p); saldo -= a_; am.append(a_ * 100); sal.append(saldo * 100)
            f = f.assign(Amort=am, Saldo=sal)
            fa = f[f["Amort"] > 0]
            fig = go.Figure()
            fig.add_bar(x=fa["Data_Pagamento"], y=fa["Amort"], name="Amortização (% do valor original)", marker_color=BLUE, width=1000 * 3600 * 24 * 40,
                        text=[f"{num_br(v, 1)}%" for v in fa["Amort"]], textposition="outside", cliponaxis=False)
            fig.add_scatter(x=f["Data_Pagamento"], y=f["Saldo"], name="Saldo devedor previsto (%)", mode="lines", line=dict(color=INK, width=2, shape="hv"))
            fig.add_vline(x=HOJE.timestamp() * 1000, line=dict(color=RED, dash="dash", width=1))
            fig.add_annotation(x=HOJE, y=105, text="hoje", showarrow=False, font=dict(color=RED, size=12))
            fig.update_yaxes(ticksuffix="%", range=[0, 112])
            mostrar_fig(fig, 340)
            st.markdown(f'<div class="src">{len(f)} pagamentos de juros e {len(fa)} amortizações. Percentuais do anexo convertidos para o valor original. '
                        f'Fonte: {H(f["Fonte"].iloc[0])}.</div>', unsafe_allow_html=True)

        st.markdown('<div class="h2">Garantias</div>', unsafe_allow_html=True)
        g = GAR[GAR["Codigo_IF"] == cod] if len(GAR) else pd.DataFrame()
        if len(g):
            st.markdown(tabela_html([("Garantia", False), ("Descrição", False), ("Garantidores", False), ("Valor (R$ mil)", True)],
                                    [(None, [f"<b>{H(r['Tipo_Garantia'])}</b>", H(r["Descricao"]), H(r["Garantidores"]), mil(r.get("Valor_Garantia_RS"))])
                                     for _, r in g.iterrows()]), unsafe_allow_html=True)
        im = IMV[IMV["Codigo_IF"] == cod] if len(IMV) else pd.DataFrame()
        if len(im):
            n_af, n_lav = (im["Alienado_Fiduciariamente"] == "S").sum(), (im["Lavoura"] == "S").sum()
            st.markdown(f'<p class="nota" style="margin-top:14px"><b>Imóveis:</b> {len(im)} matrículas; {n_lav} com lavoura, {n_af} em alienação fiduciária, '
                        f'{((im["Alienado_Fiduciariamente"] == "S") & (im["Lavoura"] == "S")).sum()} nas duas condições.</p>', unsafe_allow_html=True)
            st.markdown(tabela_html([("Matrícula", False), ("Cartório", False), ("Comarca", False), ("Lavoura", False), ("Alienação fiduciária", False)],
                                    [(None, [f"<b>{H(r['Matricula'])}</b>", H(r["Cartorio"]), f"{H(r['Municipio_Comarca'])}/{H(r['UF'])}",
                                             "Sim" if r["Lavoura"] == "S" else "Não", "Sim" if r["Alienado_Fiduciariamente"] == "S" else "Não"])
                                     for _, r in im.iterrows()]), unsafe_allow_html=True)

        p = PRT[PRT["Codigo_IF"] == cod] if len(PRT) else pd.DataFrame()
        if len(p):
            st.markdown('<div class="h2">Partes</div>', unsafe_allow_html=True)
            linhas = []
            for _, r in p.iterrows():
                alvo = link(v="devedor", d=dev) if r["Papel"] in ("Devedora", "Avalista", "Garantidor") else None
                linhas.append((alvo, [H(r["Papel"]), f"<b>{H(r['Nome'])}</b>", mascara(r["CPF_CNPJ"]),
                                      f"{H(r['Municipio'])}/{H(r['UF'])}" if not vazio(r.get("Municipio")) else "—"]))
            st.markdown(tabela_html([("Papel", False), ("Nome", False), ("CPF/CNPJ", False), ("Local", False)], linhas), unsafe_allow_html=True)
            st.markdown('<div class="src">Devedora, avalistas e garantidores levam à visão do devedor.</div>', unsafe_allow_html=True)

        d = DSP[DSP["Codigo_IF"] == cod] if len(DSP) else pd.DataFrame()
        if len(d):
            anual, flat = d.loc[d["Tipo"] == "Anual", "Valor_RS"].sum(), d.loc[d["Tipo"] == "Flat", "Valor_RS"].sum()
            st.markdown(f'<p class="nota" style="margin-top:18px"><b>Custo da estrutura:</b> {brl(anual)} por ano '
                        f'({pct(anual / c["Valor_Total_RS"], 2)} da emissão) e {brl(flat)} na emissão.</p>', unsafe_allow_html=True)

    if len(pos):
        st.markdown('<div class="h2">Fundos que detêm este ativo</div>', unsafe_allow_html=True)
        st.markdown(tabela_html([("Fundo", False), ("Mês", False), ("Valor (R$ mil)", True), ("% do PL", True), ("Taxa informada", False), ("Vencimento informado", False)],
                                [(link(v="fundo", f=r["Fundo"]), [f"<b>{H(r['Fundo'])}</b>", mes_br(r.get("Mes_Ref")), mil(r["Valor_RS"]), pct(r["Pct_PL"]),
                                                                  taxa_txt(r["Taxa_aa"], r["Indexador"]), mes_br(r.get("Vencimento"))]) for _, r in pos.iterrows()]),
                    unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Camada 3: devedor
# ---------------------------------------------------------------------------
def tela_devedor(dev):
    grupo = grupo_de(dev)
    cods_cra = list(CRA.loc[CRA["Devedor"] == dev, "Codigo_IF"]) if len(CRA) else []
    ops = CART[(CART["Devedor_Final"] == dev) | CART["Codigo"].isin(cods_cra)]
    if ops.empty and not cods_cra:
        st.warning("Devedor não encontrado.")
        return
    trilha(("Fundos", link(v="fundos")), ("Devedores", link(v="devedores")), (dev, None))
    doc = CRA.loc[CRA["Devedor"] == dev, "CNPJ_CPF_Devedor"].dropna().iloc[0] if cods_cra and CRA.loc[CRA["Devedor"] == dev, "CNPJ_CPF_Devedor"].notna().any() else None
    cabecalho("Devedor" + (f" · {mascara(doc)}" if doc else ""), dev,
              (f"{H(grupo)} (agrupamento a confirmar)" if grupo else ""))
    xc = ops[ops["Taxa_aa"].notna()]
    kpis([("Nos fundos da base", brl(ops["Valor_RS"].sum()), f"{ops['Fundo'].nunique()} fundo(s)"),
          ("Operações", str(ops["Codigo"].nunique()), "ativos distintos"),
          ("Taxa média", taxa_txt((xc["Taxa_aa"] * xc["Valor_RS"]).sum() / xc["Valor_RS"].sum(), xc["Indexador"].mode().iloc[0]) if len(xc) else "—",
           "ponderada pelo valor"),
          ("Emissões com documentos", str(len(cods_cra)), "")])

    st.markdown('<div class="h2">Onde este devedor toma crédito</div>', unsafe_allow_html=True)
    linhas = []
    for _, r in ops.sort_values("Valor_RS", ascending=False).iterrows():
        c = CRA_IDX.loc[r["Codigo"]] if r["Codigo"] in CRA_IDX.index else None
        linhas.append((link(v="cra", id=r["Codigo"]), [
            f"<b>{H(r['Ativo'])}</b><span class='sub'>{H(r['Codigo'])}</span>", H(r["Tipo_Ativo"]), H(r["Fundo"]),
            data_br(c["Data_Emissao"]) if c is not None else "—", brl(c["Valor_Total_RS"]) if c is not None else "—",
            mil(r["Valor_RS"]), taxa_txt(r["Taxa_aa"], r["Indexador"]),
            data_br(c["Data_Vencimento"]) if c is not None else mes_br(r.get("Vencimento")), bdg_situacao(situacao(r["Codigo"]))]))
    st.markdown(tabela_html([("Operação", False), ("Tipo", False), ("Fundo", False), ("Emissão", False), ("Volume emitido", True),
                             ("Posição (R$ mil)", True), ("Taxa", False), ("Vencimento", False), ("Situação", False)], linhas), unsafe_allow_html=True)
    st.markdown('<div class="src">Posição: valor nas carteiras da base. Volume emitido e datas: documentos da emissão, quando carregados.</div>', unsafe_allow_html=True)

    p = PRT[PRT["Codigo_IF"].isin(cods_cra) & PRT["Papel"].isin(["Devedora", "Avalista", "Garantidor"])] if len(PRT) and cods_cra else pd.DataFrame()
    if len(p):
        st.markdown('<div class="h2">Pessoas e empresas ligadas</div>', unsafe_allow_html=True)
        st.markdown(tabela_html([("Papel", False), ("Nome", False), ("Tipo", False), ("CPF/CNPJ", False), ("Local", False)],
                                [(None, [H(r["Papel"]), f"<b>{H(r['Nome'])}</b>", H(r["Tipo_Pessoa"]), mascara(r["CPF_CNPJ"]),
                                         f"{H(r['Municipio'])}/{H(r['UF'])}" if not vazio(r.get("Municipio")) else "—"]) for _, r in p.drop_duplicates("Nome").iterrows()]),
                    unsafe_allow_html=True)
        st.markdown('<div class="src">Fonte: termos de securitização. O grupo econômico é uma inferência a partir das partes e endereços; confirme antes de usar.</div>',
                    unsafe_allow_html=True)
    im = IMV[IMV["Codigo_IF"].isin(cods_cra)] if len(IMV) and cods_cra else pd.DataFrame()
    if len(im):
        loc = im.groupby(["Municipio_Comarca", "UF"]).size().reset_index(name="n")
        st.markdown('<div class="h2">Onde atua</div>', unsafe_allow_html=True)
        st.markdown('<p class="nota">' + "; ".join(f"{H(r['Municipio_Comarca'])}/{H(r['UF'])}: {r['n']} matrícula(s)" for _, r in loc.iterrows())
                    + ". Base para as camadas de clima e crédito rural da região.</p>", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Listas de ativos e devedores
# ---------------------------------------------------------------------------
def tela_ativos():
    trilha(("Ativos", None))
    cabecalho("Visão de mercado", "Ativos", "Todos os ativos das carteiras carregadas. Clique para abrir a ficha.")
    g = CART[CART["Tipo_Ativo"] != "Caixa"].groupby("Codigo").agg(Ativo=("Ativo", "first"), Tipo=("Tipo_Ativo", "first"), Devedor=("Devedor_Final", "first"),
                                                                Indexador=("Indexador", "first"), Taxa=("Taxa_aa", "mean"), Valor=("Valor_RS", "sum"),
                                                                Fundos=("Fundo", lambda s: ", ".join(sorted(set(s))))).reset_index().sort_values("Valor", ascending=False)
    st.markdown(tabela_html([("Ativo", False), ("Tipo", False), ("Devedor", False), ("Taxa", False), ("Valor (R$ mil)", True), ("Fundos", False), ("Situação", False)],
                            [(link(v="cra", id=r["Codigo"]), [f"<b>{H(r['Ativo'])}</b><span class='sub'>{H(r['Codigo'])}</span>", H(r["Tipo"]),
                                                              H(r["Devedor"]) if not vazio(r["Devedor"]) else "—", taxa_txt(r["Taxa"], r["Indexador"]),
                                                              mil(r["Valor"]), H(r["Fundos"]), bdg_situacao(situacao(r["Codigo"]))]) for _, r in g.iterrows()]),
                unsafe_allow_html=True)


def tela_devedores():
    trilha(("Devedores", None))
    cabecalho("Visão de mercado", "Devedores", "Quem toma crédito nas carteiras carregadas. Clique para ver as operações.")
    x = CART[CART["Devedor_Final"].notna() & (CART["Tipo_Ativo"] != "Caixa")]
    g = x.groupby("Devedor_Final").agg(Ops=("Codigo", "nunique"), Valor=("Valor_RS", "sum"), Fundos=("Fundo", "nunique")).reset_index().sort_values("Valor", ascending=False)
    st.markdown(tabela_html([("Devedor", False), ("Operações", True), ("Fundos", True), ("Posição (R$ mil)", True)],
                            [(link(v="devedor", d=r["Devedor_Final"]), [f"<b>{H(r['Devedor_Final'])}</b><span class='sub'>{H(grupo_de(r['Devedor_Final']) or '')}</span>",
                                                                        str(r["Ops"]), str(r["Fundos"]), mil(r["Valor"])]) for _, r in g.iterrows()]), unsafe_allow_html=True)
    st.markdown('<div class="src">Cotas de fundos não aparecem aqui porque não têm um devedor único.</div>', unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Roteamento
# ---------------------------------------------------------------------------
if V == "fundo":
    tela_fundo(Q.get("f", ""))
elif V == "cra":
    tela_cra(Q.get("id", ""))
elif V == "devedor":
    tela_devedor(Q.get("d", ""))
elif V == "ativos":
    tela_ativos()
elif V == "devedores":
    tela_devedores()
else:
    tela_fundos()
