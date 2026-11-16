"""
Monitor de Crédito — piloto interno

Lê a planilha Monitor_Credito_base_fundos.xlsx (na mesma pasta do app).
Abas: Resumo, Carteira, Riscos e agenda, Originação, Estruturação.
Fichas em camadas: clique numa linha ou numa bolha para abrir o CRA ou o devedor (?v=cra / ?v=devedor).
"""
from __future__ import annotations

import io
import re
import unicodedata
from pathlib import Path
from urllib.parse import urlencode

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Monitor de Crédito", page_icon="📊", layout="wide")

ARQUIVO = "Monitor_Credito_base_fundos.xlsx"
# CPF das partes: False mostra mascarado (***.867.360-**); True mostra completo.
MOSTRAR_CPF_COMPLETO = False

INK, MUTED, LINE, BLUE, GRAY, NAVY, RED = "#16181B", "#6A6F76", "#E6E8EB", "#2F4F9A", "#9AA0A8", "#0F2A4A", "#A32020"
PALETA = ["#16181B", "#2F4F9A", "#9AA0A8", "#5A6068", "#6F8FD0", "#C9CDD2", "#1F3570", "#B5B9BF", "#3C4650", "#8C939C"]
HOJE = pd.Timestamp.today().normalize()

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Schibsted+Grotesk:wght@400;500;600;700;800&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;1,6..72,400&display=swap');
html, body, .stApp, button, input, select, textarea {{ font-family: 'Schibsted Grotesk', 'Segoe UI', system-ui, sans-serif; }}
.stApp {{ background: #FFFFFF; }}
.block-container {{ padding-top: 1.8rem; max-width: 1240px; }}
.topo {{ background: {NAVY}; color: #fff; padding: 16px 24px; margin-bottom: 14px; display: flex; align-items: center; justify-content: space-between; gap: 16px; flex-wrap: wrap; }}
.topo .t {{ font-size: 26px; font-weight: 800; letter-spacing: -0.02em; }}
.topo .s {{ font-size: 13px; color: rgba(255,255,255,0.75); }}
.trilha {{ font-size: 13.5px; color: {MUTED}; margin: 2px 0 6px; }}
.trilha a {{ color: {BLUE}; text-decoration: none; font-weight: 600; }}
.cab .k {{ font-size: 13px; font-weight: 600; color: {MUTED}; }}
.cab .t {{ font-size: 23px; font-weight: 700; letter-spacing: -0.015em; color: {INK}; line-height: 1.25; }}
.cab .d {{ font-family: 'Newsreader', Georgia, serif; font-size: 17px; color: #3A3E44; margin: 2px 0 6px; }}
.cab .d a {{ color: {BLUE}; }}
.kpis {{ display: grid; grid-template-columns: repeat(var(--n, 6), minmax(0, 1fr)); border-top: 1px solid {INK}; border-bottom: 1px solid {LINE}; margin: 10px 0 26px; }}
.kpi {{ padding: 16px 16px 16px 0; min-width: 0; }}
.kpi .l {{ font-size: 12.5px; color: {MUTED}; }}
.kpi .v {{ font-size: 23px; font-weight: 700; color: {INK}; font-variant-numeric: tabular-nums; line-height: 1.3; letter-spacing: -0.01em; }}
.kpi .n {{ font-size: 12px; color: {MUTED}; }}
@media (max-width: 1000px) {{ .kpis {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }} }}
.lead, .note {{ font-family: 'Newsreader', Georgia, serif; color: #2C3036; max-width: 820px; }}
.lead {{ font-size: 19px; line-height: 1.65; margin: 0 0 20px; }}
.note {{ font-size: 16.5px; line-height: 1.6; }}
.fig {{ font-size: 12px; font-weight: 600; color: {MUTED}; margin-top: 22px; }}
.figt {{ font-size: 18px; font-weight: 700; color: {INK}; letter-spacing: -0.01em; }}
.figs {{ font-family: 'Newsreader', Georgia, serif; font-size: 15.5px; color: #4A5057; margin-bottom: 4px; }}
.src {{ font-size: 11.5px; color: {MUTED}; margin: -2px 0 18px; }}
.h2 {{ font-size: 22px; font-weight: 700; color: {INK}; letter-spacing: -0.015em; margin: 34px 0 8px; padding-top: 22px; border-top: 1px solid {LINE}; }}
.al {{ display: flex; gap: 12px; align-items: baseline; padding: 11px 16px; margin: 0 0 8px; font-size: 15px; line-height: 1.5;
       background: #FAFAFB; border: 1px solid {LINE}; border-left-width: 3px; }}
.al a {{ color: {BLUE}; font-weight: 600; text-decoration: none; white-space: nowrap; }}
.al .nv {{ flex: 0 0 70px; font-size: 11.5px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.04em; color: {MUTED}; }}
.al.crit {{ border-left-color: {RED}; }} .al.crit .nv {{ color: {RED}; }}
.al.alto {{ border-left-color: {INK}; }} .al.alto .nv {{ color: {INK}; }}
.al.medio {{ border-left-color: {GRAY}; }}
.grade {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 0 28px; }}
.campo {{ padding: 10px 0; border-bottom: 1px solid {LINE}; }}
.campo .l {{ font-size: 12.5px; color: {MUTED}; }}
.campo .v {{ font-size: 15.5px; color: {INK}; font-weight: 500; }}
@media (max-width: 900px) {{ .grade {{ grid-template-columns: 1fr; }} }}
div.stButton > button {{ font-size: 15.5px; font-weight: 600; min-height: 44px; }}
div[data-testid="stTextInput"] input {{ font-size: 15.5px; min-height: 44px; }}
div[data-testid="stDataFrame"] {{ border-top: 1px solid {INK}; }}
div[data-testid="stDownloadButton"] button {{ font-size: 12.5px; padding: 2px 12px; min-height: 30px; }}
.rodape {{ margin-top: 36px; padding-top: 12px; border-top: 1px solid {LINE}; font-size: 12px; color: {MUTED}; }}
@media (max-width: 640px) {{ .topo .t {{ font-size: 21px; }} .cab .t {{ font-size: 20px; }} .kpi .v {{ font-size: 19px; }} .lead {{ font-size: 16px; }} }}
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------
def H(t) -> str:
    import html
    return html.escape("" if vazio(t) else str(t))


def norm(s) -> str:
    s = unicodedata.normalize("NFD", "" if s is None else str(s))
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in s if unicodedata.category(c) != "Mn").lower())


def vazio(v) -> bool:
    if v is None or v is pd.NaT:
        return True
    if isinstance(v, float) and np.isnan(v):
        return True
    return isinstance(v, str) and v.strip() in ("", "nan", "None", "NaT")


def num_br(v, dec=0) -> str:
    if vazio(v):
        return "—"
    return f"{float(v):,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def brl(v) -> str:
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


def pct(v, dec=1) -> str:
    return "—" if vazio(v) else f"{num_br(v * 100, dec)}%"


def idx_grupo(idx) -> str:
    s = "" if vazio(idx) else str(idx).upper()
    if s.startswith("IPCA"):
        return "IPCA+"
    if "%" in s:
        return "%CDI"
    if s.startswith("PR"):
        return "Pré"
    return "CDI+"


def taxa_txt(t, idx) -> str:
    if vazio(t):
        return "—"
    g = idx_grupo(idx)
    return {"CDI+": f"CDI + {num_br(t * 100, 2)}%", "IPCA+": f"IPCA + {num_br(t * 100, 2)}%",
            "%CDI": f"{num_br(t * 100, 1)}% do CDI", "Pré": f"{num_br(t * 100, 2)}% a.a."}[g]


def data_br(v) -> str:
    if vazio(v):
        return "—"
    try:
        return pd.Timestamp(v).strftime("%d/%m/%Y")
    except Exception:
        return str(v)


def mes_br(v) -> str:
    m = re.match(r"(\d{4})-(\d{2})", "" if vazio(v) else str(v))
    if not m:
        return "—"
    return ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"][int(m.group(2)) - 1] + "/" + m.group(1)


def mascara(doc) -> str:
    if vazio(doc):
        return "—"
    d = str(doc)
    m = re.match(r"^(\d{3})\.(\d{3})\.(\d{3})-(\d{2})$", d)
    return d if (MOSTRAR_CPF_COMPLETO or not m) else f"***.{m.group(2)}.{m.group(3)}-**"


def link(**p) -> str:
    return "?" + urlencode({k: str(v) for k, v in p.items() if v is not None})


def ir(**p):
    st.query_params.clear()
    for k, v in p.items():
        st.query_params[k] = v
    st.rerun()


def kpis(itens):
    st.markdown(f'<div class="kpis" style="--n:{len(itens)}">' + "".join(
        f'<div class="kpi"><div class="l">{H(l)}</div><div class="v">{H(v)}</div><div class="n">{H(n)}</div></div>' for l, v, n in itens) + "</div>",
        unsafe_allow_html=True)


def campos(pares):
    st.markdown('<div class="grade">' + "".join(f'<div class="campo"><div class="l">{H(l)}</div><div class="v">{H(v)}</div></div>' for l, v in pares) + "</div>",
                unsafe_allow_html=True)


FIG = {"n": 0}


def legenda_fig(titulo, sub=""):
    FIG["n"] += 1
    st.markdown(f'<div class="fig">Figura {FIG["n"]}</div><div class="figt">{H(titulo)}</div>' + (f'<div class="figs">{H(sub)}</div>' if sub else ""),
                unsafe_allow_html=True)


def fonte(txt="carteiras publicadas nos relatórios de gestão dos fundos."):
    st.markdown(f'<div class="src">Fonte: {H(txt)}</div>', unsafe_allow_html=True)


def estilo(fig, altura=380, legenda=True):
    fig.update_layout(template="simple_white", height=altura, separators=",.", margin=dict(l=8, r=16, t=10, b=8),
                      font=dict(family="Schibsted Grotesk, Segoe UI, sans-serif", size=13, color=INK), dragmode=False,
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", showlegend=legenda,
                      legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, title=None), hoverlabel=dict(bgcolor="white", font_size=13))
    fig.update_xaxes(showgrid=False, linecolor=LINE, tickfont=dict(color=MUTED), fixedrange=True)
    fig.update_yaxes(showgrid=True, gridcolor="#EEF0F2", linecolor=LINE, tickfont=dict(color=MUTED), fixedrange=True)
    return fig


def mostrar(fig, dados: pd.DataFrame | None = None, nome="grafico", clique=False):
    """Gráfico com botão de imagem e, se houver, os dados em Excel. clique=True devolve a seleção (bolha clicada)."""
    cfg = {"displaylogo": False, "modeBarButtons": [["toImage"]], "toImageButtonOptions": {"format": "png", "filename": f"monitor_{nome}", "scale": 2}}
    ev = None
    try:
        if clique:
            ev = st.plotly_chart(fig, width="stretch", config=cfg, key=f"g_{nome}", on_select="rerun", selection_mode="points")
        else:
            st.plotly_chart(fig, width="stretch", config=cfg, key=f"g_{nome}")
    except TypeError:
        st.plotly_chart(fig, use_container_width=True, config=cfg, key=f"g_{nome}")
    if dados is not None and len(dados):
        buf = io.BytesIO()
        dados.to_excel(buf, index=False, sheet_name="dados")
        st.download_button("Baixar dados (Excel)", buf.getvalue(), file_name=f"monitor_{nome}.xlsx", key=f"dl_{nome}",
                           mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    return ev


def grade(df, chave, cfg=None, destinos=None, altura=None):
    """Tabela nativa (ordenável). Com destinos, clicar numa linha abre a camada correspondente."""
    kw = dict(hide_index=True, column_config=cfg or {}, height=altura or min(38 + 35 * len(df), 620))
    try:
        if destinos:
            ev = st.dataframe(df, width="stretch", on_select="rerun", selection_mode="single-row", key=f"t_{chave}", **kw)
            rows = ev.selection.rows if ev and ev.selection else []
            if rows:
                ir(**destinos[rows[0]])
        else:
            st.dataframe(df, width="stretch", key=f"t_{chave}", **kw)
    except TypeError:
        st.dataframe(df, use_container_width=True, **kw)


NUM = lambda r: st.column_config.NumberColumn(r, format="localized")
PCT = lambda r: st.column_config.NumberColumn(r, format="%.1f%%")


# ---------------------------------------------------------------------------
# Dados
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def carregar(conteudo: bytes | None, versao: float) -> dict[str, pd.DataFrame]:
    texto = {c: str for c in ["Matricula", "Codigo", "Codigo_IF", "CPF_CNPJ", "CNPJ_CPF_Devedor", "CNPJ_Securitizadora", "Mes_Ref", "Vencimento", "Inicio"]}
    abas = pd.read_excel(io.BytesIO(conteudo) if conteudo else ARQUIVO, sheet_name=None, dtype=texto)
    out = {}
    for nome in ["Fundos", "Carteira", "CRA", "Fluxo", "Partes", "Garantias", "Imoveis", "Despesas"]:
        out[nome] = abas.get(nome, pd.DataFrame()).dropna(how="all").reset_index(drop=True)
    for c in ["Data_Emissao", "Data_Vencimento", "Data_Emissao_Lastro"]:
        if c in out["CRA"]:
            out["CRA"][c] = pd.to_datetime(out["CRA"][c], errors="coerce")
    if "Data_Pagamento" in out["Fluxo"]:
        out["Fluxo"]["Data_Pagamento"] = pd.to_datetime(out["Fluxo"]["Data_Pagamento"], errors="coerce")
    for nome, cols in {"Carteira": ["Taxa_aa", "Valor_RS", "Pct_PL", "Duration_anos", "LTV"], "Fundos": ["PL_RS", "Cotas_Emitidas"],
                       "Fluxo": ["Pct_Amortizacao"], "Despesas": ["Valor_RS"], "Garantias": ["Valor_Garantia_RS"]}.items():
        for c in cols:
            if c in out[nome]:
                out[nome][c] = pd.to_numeric(out[nome][c], errors="coerce")
    for d in out.values():
        for c in d.columns:
            if d[c].dtype == object:
                d[c] = d[c].where(d[c].notna(), None)
    return out


with st.sidebar:
    st.markdown("### Base de dados")
    up = st.file_uploader("Usar outra planilha (opcional)", type=["xlsx"])
    st.markdown("### Limites de referência")
    LIM_DEV = st.number_input("Limite por devedor (% do PL)", 1.0, 50.0, 10.0, 0.5) / 100
    LIM_SET = st.number_input("Limite por setor (% do PL)", 5.0, 100.0, 35.0, 5.0) / 100
    LIM_LTV = st.number_input("LTV de atenção (%)", 10.0, 100.0, 60.0, 5.0) / 100
    JANELA = st.select_slider("Agenda de pagamentos", options=[3, 6, 12, 24], value=12, format_func=lambda m: f"{m} meses")

try:
    D = carregar(up.getvalue() if up else None, Path(ARQUIVO).stat().st_mtime if Path(ARQUIVO).exists() else 0)
except FileNotFoundError:
    st.error(f"Não encontrei a planilha {ARQUIVO} na pasta do app. Envie pela barra lateral.")
    st.stop()

FUN, CAR, CRA, FLX, PRT, GAR, IMV, DSP = (D[k] for k in ["Fundos", "Carteira", "CRA", "Fluxo", "Partes", "Garantias", "Imoveis", "Despesas"])
if FUN.empty or CAR.empty:
    st.error("A planilha precisa das abas Fundos e Carteira preenchidas.")
    st.stop()
FUN["_o"] = FUN["Mes_Ref"].fillna("").astype(str)
FUN_ULT = FUN.sort_values("_o").groupby("Fundo").tail(1).set_index("Fundo")
CAR["_o"] = CAR["Mes_Ref"].fillna("").astype(str)
CART = CAR[CAR["_o"] == CAR.groupby("Fundo")["_o"].transform("max")].copy()
CRA_IDX = CRA.set_index("Codigo_IF") if len(CRA) else pd.DataFrame(columns=["Devedor"])
CART["Devedor_Final"] = [CRA_IDX.loc[c, "Devedor"] if c in CRA_IDX.index and not vazio(CRA_IDX.loc[c, "Devedor"]) else d
                         for c, d in zip(CART["Codigo"], CART["Devedor"])]
CART["Idx"] = CART["Indexador"].map(idx_grupo)
FUNDOS_CART = sorted(set(CART["Fundo"]))


def grupo_de(dev):
    if len(CRA) and "Grupo_Economico" in CRA:
        g = CRA.loc[CRA["Devedor"] == dev, "Grupo_Economico"].dropna()
        return g.iloc[0] if len(g) else None
    return None


def situacao(cod) -> str:
    if cod in CRA_IDX.index and not vazio(CRA_IDX.loc[cod, "Situacao"]):
        return str(CRA_IDX.loc[cod, "Situacao"])
    return ""


def vencido(cod) -> bool:
    return "vencido" in norm(situacao(cod))


# ---------------------------------------------------------------------------
# Topo e navegação
# ---------------------------------------------------------------------------
Q = st.query_params
V = Q.get("v", "resumo")
F = Q.get("f", FUNDOS_CART[0])
if F not in FUNDOS_CART:
    F = FUNDOS_CART[0]
RF = FUN_ULT.loc[F] if F in FUN_ULT.index else pd.Series(dtype=object)
PL = float(RF["PL_RS"]) if not vazio(RF.get("PL_RS")) else None
X = CART[CART["Fundo"] == F].copy()

st.markdown(f'<div class="topo"><div class="t">Monitor de Crédito</div><div class="s">{H(F)} · {H(RF.get("Gestora"))} · '
            + (mes_br(RF.get("Mes_Ref")) if not vazio(RF.get("Mes_Ref")) else "mês de referência não informado") + "</div></div>", unsafe_allow_html=True)
ABAS = [("resumo", "Resumo"), ("carteira", "Carteira"), ("riscos", "Riscos e agenda"), ("originacao", "Originação"), ("estruturacao", "Estruturação")]
cols = st.columns([1, 1, 1.2, 1, 1.1, 1.8], vertical_alignment="bottom")
for col, (k, rot) in zip(cols, ABAS):
    if col.button(rot, type="primary" if V == k else "secondary", use_container_width=True, key=f"nav_{k}"):
        ir(v=k, f=F)
with cols[-1]:
    if len(FUNDOS_CART) > 1:
        novo = st.selectbox("Fundo", FUNDOS_CART, index=FUNDOS_CART.index(F), label_visibility="collapsed")
        if novo != F:
            ir(v=V, f=novo)
busca = st.text_input("Buscar", placeholder="Buscar ativo, código ou devedor", label_visibility="collapsed", key="busca")


def trilha(*itens):
    st.markdown('<div class="trilha">' + "  ›  ".join(f'<a href="{h}" target="_self">{H(r)}</a>' if h else H(r) for r, h in itens) + "</div>",
                unsafe_allow_html=True)


def cabecalho(titulo, deck="", kicker=""):
    st.markdown('<div class="cab">' + (f'<div class="k">{kicker}</div>' if kicker else "") + f'<div class="t">{H(titulo)}</div>'
                + (f'<div class="d">{deck}</div>' if deck else "") + "</div>", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Cálculos
# ---------------------------------------------------------------------------
def indicadores(x, pl):
    cred = x[x["Tipo_Ativo"] != "Caixa"]
    cra = x[x["Tipo_Ativo"] == "CRA"]

    def tx(g):
        z = cra[(cra["Idx"] == g) & cra["Taxa_aa"].notna()]
        return ((z["Taxa_aa"] * z["Valor_RS"]).sum() / z["Valor_RS"].sum(), z["Valor_RS"].sum()) if len(z) else (None, 0)
    dur = cra[cra["Duration_anos"].notna()]
    dv = cred[cred["Devedor_Final"].notna()].groupby("Devedor_Final")["Valor_RS"].sum().sort_values(ascending=False)
    return {"cred": cred, "cra": cra, "cotas": x[x["Tipo_Ativo"].astype(str).str.startswith("Cota")],
            "caixa": x.loc[x["Tipo_Ativo"] == "Caixa", "Valor_RS"].sum(), "cdi": tx("CDI+"), "ipca": tx("IPCA+"),
            "dur": (dur["Duration_anos"] * dur["Valor_RS"]).sum() / dur["Valor_RS"].sum() if len(dur) else None,
            "dev": dv, "top5": dv.head(5).sum() / pl if pl else None, "venc": cred[cred["Codigo"].map(vencido)],
            "setor": cred.assign(S=cred["Setor"].fillna("Cotas de fundos")).groupby("S")["Valor_RS"].sum().sort_values(ascending=False)}


def agenda(x, meses):
    fim = HOJE + pd.DateOffset(months=meses)
    lin = []
    for _, a in x[x["Tipo_Ativo"] == "CRA"].iterrows():
        fl = FLX[FLX["Codigo_IF"] == a["Codigo"]].sort_values("Parcela") if len(FLX) else pd.DataFrame()
        if len(fl):
            saldo = 1.0
            for _, p in fl.iterrows():
                am = saldo * float(p["Pct_Amortizacao"] or 0)
                saldo -= am
                dt = pd.Timestamp(p["Data_Pagamento"])
                if am > 0 and dt <= fim:
                    atras = dt < HOJE and saldo <= 1e-6 and vencido(a["Codigo"])
                    if dt >= HOJE or atras:
                        lin.append({"Data": dt, "Codigo": a["Codigo"], "Ativo": a["Ativo"], "Evento": "Amortização final" if saldo <= 1e-6 else "Amortização",
                                    "Pct": am * 100, "Situacao": "Em atraso" if atras else "", "Fonte": "Documento da emissão"})
        elif not vazio(a.get("Vencimento")):
            dt = pd.Timestamp(str(a["Vencimento"])[:7] + "-01") + pd.offsets.MonthEnd(0)
            if HOJE <= dt <= fim:
                lin.append({"Data": dt, "Codigo": a["Codigo"], "Ativo": a["Ativo"], "Evento": "Vencimento", "Pct": None, "Situacao": "",
                            "Fonte": "Relatório do fundo (mês)"})
    return pd.DataFrame(lin).sort_values("Data") if lin else pd.DataFrame()


def alertas(x, pl, ind):
    al = []
    for _, a in ind["venc"].iterrows():
        c = CRA_IDX.loc[a["Codigo"]] if a["Codigo"] in CRA_IDX.index else None
        dias = (HOJE - pd.Timestamp(c["Data_Vencimento"])).days if c is not None and not vazio(c.get("Data_Vencimento")) else None
        al.append(("crit", "Crítico", f"<b>{H(a['Ativo'])}</b> está vencido e não repactuado" + (f" há {dias} dias" if dias and dias > 0 else "")
                   + f", com {pct(a['Valor_RS'] / pl)} do PL ({brl(a['Valor_RS'])}), ainda marcado a {taxa_txt(a['Taxa_aa'], a['Indexador'])}.",
                   link(v="cra", id=a["Codigo"], f=F)))
    if pl:
        for d, v in ind["dev"].items():
            if v / pl > LIM_DEV:
                al.append(("alto", "Alto", f"<b>{H(d)}</b> soma {pct(v / pl)} do PL, acima do limite de {pct(LIM_DEV, 0)}.", link(v="devedor", d=d, f=F)))
        for s, v in ind["setor"].items():
            if v / pl > LIM_SET:
                al.append(("medio", "Atenção", f"Setor <b>{H(s)}</b> concentra {pct(v / pl)} do PL, acima de {pct(LIM_SET, 0)}.", None))
    for _, a in ind["cra"][ind["cra"]["LTV"].notna() & (ind["cra"]["LTV"] > LIM_LTV)].iterrows():
        al.append(("medio", "Atenção", f"<b>{H(a['Ativo'])}</b> com LTV de {pct(a['LTV'], 0)}, acima de {pct(LIM_LTV, 0)}.", link(v="cra", id=a["Codigo"], f=F)))
    ag = agenda(x, 3)
    ag = ag[ag["Situacao"] != "Em atraso"] if len(ag) else ag
    if len(ag):
        al.append(("info", "Agenda", f"{len(ag)} amortização(ões) ou vencimento(s) nos próximos 3 meses.", link(v="riscos", f=F)))
    sem = ind["cra"][~ind["cra"]["Codigo"].isin(CRA_IDX.index)]
    if len(sem) and pl:
        al.append(("info", "Dados", f"{len(sem)} de {len(ind['cra'])} CRAs ({pct(sem['Valor_RS'].sum() / pl)} do PL) ainda sem documentos carregados.",
                   link(v="estruturacao", f=F)))
    return al


def mostrar_alertas(al):
    if not al:
        st.markdown('<div class="al"><span class="nv">OK</span> Nenhum ponto de atenção pelos limites definidos.</div>', unsafe_allow_html=True)
    for cls, rot, txt, href in al:
        st.markdown(f'<div class="al {cls}"><span class="nv">{rot}</span><span>{txt}' + (f' <a href="{href}" target="_self">Abrir ›</a>' if href else "")
                    + "</span></div>", unsafe_allow_html=True)


def barras(s, titulo, sub, fmt, nome, cor=INK, limite=None, horizontal=True):
    legenda_fig(titulo, sub)
    s = s.sort_values(ascending=horizontal)
    if horizontal:
        fig = px.bar(x=s.values, y=s.index, orientation="h", text=[fmt(v) for v in s.values], color_discrete_sequence=[cor])
        fig.update_xaxes(title=None, showticklabels=False, range=[0, max(s.max(), limite or 0) * 1.3])
        fig.update_yaxes(title=None, showgrid=False)
        if limite is not None:
            fig.add_vline(x=limite, line=dict(color=MUTED, dash="dash", width=1))
        alt = 60 + 34 * len(s)
    else:
        fig = px.bar(x=s.index, y=s.values, text=[fmt(v) for v in s.values], color_discrete_sequence=[cor])
        fig.update_xaxes(title=None, type="category")
        fig.update_yaxes(title=None, range=[0, s.max() * 1.22])
        alt = 330
    fig.update_traces(textposition="outside", cliponaxis=False)
    mostrar(estilo(fig, alt, legenda=False), s.rename("Valor").reset_index().rename(columns={"index": "Item"}), nome)


def dispersao(x, chave, destaque=None):
    """Taxa × volume por indexador, no estilo das figuras numeradas. Clique na bolha abre o CRA."""
    b = x[(x["Tipo_Ativo"] != "Caixa") & x["Taxa_aa"].notna()].copy()
    if b.empty:
        return None
    opts = [i for i in ["CDI+", "IPCA+", "%CDI", "Pré"] if (b["Idx"] == i).any()]
    idx = st.radio("Indexador", opts, horizontal=True, key=f"idx_{chave}",
                   help="Cada indexador é analisado separadamente: spread sobre o CDI e juro real sobre o IPCA não se comparam.")
    d = b[b["Idx"] == idx].copy()
    d["Taxa (%)"], d["Volume (R$ mi)"] = d["Taxa_aa"] * 100, d["Valor_RS"] / 1e6
    d["Setor_G"] = np.where(d["Tipo_Ativo"].astype(str).str.startswith("Cota"), "Cotas de fundos", d["Setor"].fillna("Sem setor"))
    top = set(d.nlargest(10, "Valor_RS")["Codigo"]) | ({destaque} if destaque else set())
    d["rot"] = np.where(d["Codigo"].isin(top), d["Ativo"], "")
    med = d["Taxa (%)"].median()
    acima = int((d[d["Codigo"].isin(set(d.nlargest(10, "Valor_RS")["Codigo"]))]["Taxa (%)"] > med).sum())
    legenda_fig(f"{acima} das {min(10, len(d))} maiores posições pagam acima da mediana em {idx}",
                "Volume e taxa de cada ativo; as 10 maiores estão identificadas. Linha tracejada: mediana. Clique numa bolha para abrir o ativo.")
    fig = px.scatter(d, x="Taxa (%)", y="Volume (R$ mi)", size="Volume (R$ mi)", text="rot", color="Setor_G", color_discrete_sequence=PALETA, size_max=40,
                     custom_data=["Codigo", "Ativo", "Fundo"])
    fig.update_traces(textposition="top center", textfont=dict(size=11, color=INK), marker=dict(opacity=0.8, line=dict(width=0.5, color="white")),
                      hovertemplate="<b>%{customdata[1]}</b><br>%{customdata[2]}<br>Taxa: %{x:.2f}%<br>R$ %{y:,.1f} mi<extra></extra>")
    if destaque is not None and (d["Codigo"] == destaque).any():
        z = d[d["Codigo"] == destaque]
        fig.add_scatter(x=z["Taxa (%)"], y=z["Volume (R$ mi)"], mode="markers", showlegend=False, hoverinfo="skip",
                        marker=dict(size=44, color="rgba(0,0,0,0)", line=dict(width=2.5, color=RED)))
    fig.add_vline(x=float(med), line=dict(color=MUTED, width=1, dash="dash"))
    fig.update_xaxes(title=f"Taxa ({idx}, % a.a.)", ticksuffix="%", showgrid=True, gridcolor="#EEF0F2")
    fig.update_yaxes(title="Volume (R$ milhões)", rangemode="tozero")
    ev = mostrar(estilo(fig, 460), d[["Ativo", "Codigo", "Setor_G", "Taxa (%)", "Volume (R$ mi)"]], f"dispersao_{chave}_{norm(idx)}", clique=True)
    try:
        pts = ev.selection.points if ev and ev.selection else []
        if pts and pts[0].get("customdata"):
            ir(v="cra", id=pts[0]["customdata"][0], f=F)
    except Exception:
        pass
    fonte()
    return idx, d


# ---------------------------------------------------------------------------
# Resumo
# ---------------------------------------------------------------------------
def tela_resumo():
    cabecalho(f"Resumo do {F}", H(RF.get("Nome_Fundo")))
    ind = indicadores(X, PL)
    cdi, ipca = ind["cdi"], ind["ipca"]
    kpis([("Patrimônio líquido", brl(PL), f"{num_br(RF.get('Cotas_Emitidas'))} cotas"),
          ("Carrego em CDI+", taxa_txt(cdi[0], "CDI") if cdi[0] else "—", f"{pct(cdi[1] / PL)} do PL" if PL else ""),
          ("Carrego em IPCA+", taxa_txt(ipca[0], "IPCA") if ipca[0] else "—", f"{pct(ipca[1] / PL)} do PL" if PL else ""),
          ("Em evento de crédito", pct(ind["venc"]["Valor_RS"].sum() / PL) if PL else "—", f"{len(ind['venc'])} ativo(s)"),
          ("5 maiores devedores", pct(ind["top5"]), "do PL"),
          ("Duration média", f"{num_br(ind['dur'], 1)} anos" if ind["dur"] else "—", "CRAs com duration")])
    frases = [f"O {F} tem {brl(PL)} de patrimônio, {pct(ind['cra']['Valor_RS'].sum() / PL, 0)} em CRAs e {pct(ind['cotas']['Valor_RS'].sum() / PL, 0)} em cotas de outros fundos."]
    if cdi[0]:
        frases.append(f"Os CRAs em CDI+ rendem em média {taxa_txt(cdi[0], 'CDI')}" + (f" e os em IPCA+, {taxa_txt(ipca[0], 'IPCA')}." if ipca[0] else "."))
    if len(ind["dev"]):
        frases.append(f"O maior devedor é {ind['dev'].index[0]}, com {pct(ind['dev'].iloc[0] / PL)} do PL; os cinco maiores somam {pct(ind['top5'], 0)}.")
    if len(ind["venc"]):
        frases.append(f"{len(ind['venc'])} ativo(s), somando {pct(ind['venc']['Valor_RS'].sum() / PL)} do PL, constam como vencidos e não repactuados.")
    st.markdown(f'<p class="lead">{" ".join(frases)}</p>', unsafe_allow_html=True)
    st.markdown('<div class="h2">Pontos de atenção</div>', unsafe_allow_html=True)
    mostrar_alertas(alertas(X, PL, ind))

    st.markdown('<div class="h2">Onde está o dinheiro</div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2, gap="large")
    with c1:
        aloc = pd.Series({"CRA": ind["cra"]["Valor_RS"].sum(), "Cotas de Fiagro e FIDC": ind["cotas"]["Valor_RS"].sum(), "Caixa": ind["caixa"]}) / PL * 100
        barras(aloc, f"CRAs são {num_br(aloc['CRA'], 0)}% do patrimônio", "Alocação por tipo, % do PL", lambda v: f"{num_br(v, 1)}%", "alocacao_tipo", BLUE)
        fonte()
    with c2:
        s = ind["setor"] / PL * 100
        barras(s, f"{s.index[0]} concentra {num_br(s.iloc[0], 0)}% do PL", f"Alocação por setor, % do PL; tracejado: limite de {pct(LIM_SET, 0)}",
               lambda v: f"{num_br(v, 1)}%", "alocacao_setor", INK, limite=LIM_SET * 100)
        fonte()
    c3, c4 = st.columns(2, gap="large")
    with c3:
        s = ind["dev"].head(8) / PL * 100
        barras(s, f"{s.index[0]} é o maior devedor, com {num_br(s.iloc[0], 1)}% do PL", f"Maiores devedores, % do PL; tracejado: limite de {pct(LIM_DEV, 0)}",
               lambda v: f"{num_br(v, 1)}%", "maiores_devedores", INK, limite=LIM_DEV * 100)
        fonte()
    with c4:
        s = ind["cra"].groupby("Idx")["Valor_RS"].sum() / PL * 100
        barras(s, f"{s.idxmax()} é o principal indexador dos CRAs", "CRAs por indexador, % do PL", lambda v: f"{num_br(v, 1)}%", "indexadores", BLUE)
        fonte()


# ---------------------------------------------------------------------------
# Carteira
# ---------------------------------------------------------------------------
def tela_carteira():
    cabecalho("Carteira", "Clique numa linha para abrir a ficha do ativo. Clique no nome de uma coluna para ordenar.")
    a, b, c = st.columns([1.2, 1.2, 2], vertical_alignment="bottom")
    tipo = a.selectbox("Tipo", ["Todos", "CRA", "Cotas de fundos", "Caixa"])
    setor = b.selectbox("Setor", ["Todos"] + sorted(X["Setor"].dropna().unique()))
    y = X.copy()
    if tipo == "CRA":
        y = y[y["Tipo_Ativo"] == "CRA"]
    elif tipo == "Cotas de fundos":
        y = y[y["Tipo_Ativo"].astype(str).str.startswith("Cota")]
    elif tipo == "Caixa":
        y = y[y["Tipo_Ativo"] == "Caixa"]
    if setor != "Todos":
        y = y[y["Setor"] == setor]
    y = y.sort_values("Valor_RS", ascending=False)
    c.markdown(f'<div class="src" style="text-align:right;margin:0">{len(y)} posições · {brl(y["Valor_RS"].sum())} · {pct(y["Valor_RS"].sum() / PL)} do PL</div>',
               unsafe_allow_html=True)
    t = pd.DataFrame({"Ativo": y["Ativo"], "Código": y["Codigo"], "Tipo": y["Tipo_Ativo"], "Devedor": y["Devedor_Final"].fillna("—"),
                      "Setor": y["Setor"].fillna("—"), "Taxa": [taxa_txt(t_, i) for t_, i in zip(y["Taxa_aa"], y["Indexador"])],
                      "Vencimento": y["Vencimento"].map(mes_br), "Duration": y["Duration_anos"], "Valor": (y["Valor_RS"] / 1e3).round(0),
                      "% do PL": (y["Pct_PL"] * 100).round(1), "LTV": (y["LTV"] * 100).round(0), "Situação": y["Codigo"].map(situacao)})
    grade(t, f"cart_{F}", {"Valor": NUM("Valor (R$ mil)"), "% do PL": PCT("% do PL"), "LTV": st.column_config.NumberColumn("LTV (%)", format="%.0f%%"),
                           "Duration": st.column_config.NumberColumn("Duration (anos)", format="%.1f")},
          destinos=[{"v": "cra", "id": cd, "f": F} if tp != "Caixa" else {"v": "carteira", "f": F} for cd, tp in zip(y["Codigo"], y["Tipo_Ativo"])])
    fonte(f"{RF.get('Fonte')}. Taxa, vencimento, duration e LTV como informados pelo fundo.")

    st.markdown('<div class="h2">Taxas e prazos</div>', unsafe_allow_html=True)
    r = dispersao(X, f"cart_{F}")
    if r:
        idx, d = r
        c1, c2 = st.columns(2, gap="large")
        with c1:
            s = d.groupby("Setor_G").apply(lambda g: (g["Taxa (%)"] * g["Valor_RS"]).sum() / g["Valor_RS"].sum(), include_groups=False)
            barras(s, f"{s.idxmax()} paga a maior taxa média em {idx}", "Taxa média por setor, ponderada pelo volume, % a.a.",
                   lambda v: f"{num_br(v, 2)}%", f"taxa_setor_{norm(idx)}", INK, horizontal=False)
            fonte()
        with c2:
            lo, hi = np.floor(d["Taxa (%)"].min()), np.ceil(d["Taxa (%)"].max()) + 1
            hf = d.groupby(pd.cut(d["Taxa (%)"], bins=np.arange(lo, hi + 0.01, 1.0), right=False), observed=True)["Volume (R$ mi)"].sum()
            hf.index = [f"{num_br(i.left, 0)}% a {num_br(i.right, 0)}%" for i in hf.index]
            barras(hf, f"O maior volume está entre {hf.idxmax().replace('% a ', '% e ')}", f"Volume por faixa de taxa, R$ milhões, {idx}",
                   lambda v: num_br(v, 1), f"faixa_taxa_{norm(idx)}", BLUE, horizontal=False)
            fonte()
    v = X[(X["Tipo_Ativo"] == "CRA") & X["Vencimento"].notna()].copy()
    if len(v):
        s = v.assign(Ano=v["Vencimento"].astype(str).str[:4]).groupby("Ano")["Valor_RS"].sum() / 1e6
        barras(s, f"{s.idxmax()} concentra os maiores vencimentos", f"Vencimentos por ano, R$ milhões; {len(v)} CRAs informam vencimento",
               lambda x_: num_br(x_, 1), "vencimentos", INK, horizontal=False)
        fonte()


# ---------------------------------------------------------------------------
# Riscos e agenda
# ---------------------------------------------------------------------------
def tela_riscos():
    cabecalho("Riscos e agenda")
    ind = indicadores(X, PL)
    mostrar_alertas(alertas(X, PL, ind))
    st.markdown(f'<div class="h2">Agenda de amortizações e vencimentos, próximos {JANELA} meses</div>', unsafe_allow_html=True)
    ag = agenda(X, JANELA)
    if ag.empty:
        st.markdown('<p class="note">Nenhum pagamento previsto na janela, pelos dados disponíveis.</p>', unsafe_allow_html=True)
    else:
        t = pd.DataFrame({"Data": [data_br(d) if f_.startswith("Documento") else mes_br(d.strftime("%Y-%m")) for d, f_ in zip(ag["Data"], ag["Fonte"])],
                          "Ativo": ag["Ativo"], "Código": ag["Codigo"], "Evento": ag["Evento"], "% do valor original": ag["Pct"].round(1),
                          "Situação": ag["Situacao"], "Fonte da data": ag["Fonte"]})
        grade(t, "agenda", {"% do valor original": PCT("% do valor original")}, destinos=[{"v": "cra", "id": c, "f": F} for c in ag["Codigo"]])
        fonte("anexos de pagamentos dos documentos das emissões; sem documentos, mês de vencimento informado pelo fundo.")
    st.markdown('<div class="h2">Concentração</div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2, gap="large")
    with c1:
        s = ind["dev"].head(10) / PL * 100
        barras(s, f"{int((s > LIM_DEV * 100).sum())} devedor(es) acima do limite de {pct(LIM_DEV, 0)}", "Exposição por devedor, % do PL; tracejado: limite",
               lambda v: f"{num_br(v, 1)}%", "exposicao_devedor", INK, limite=LIM_DEV * 100)
        fonte()
    with c2:
        lt = ind["cra"][ind["cra"]["LTV"].notna()].set_index("Ativo")["LTV"] * 100
        if len(lt):
            barras(lt, f"Maior LTV informado: {lt.idxmax()}, {num_br(lt.max(), 0)}%", f"LTV por CRA, %; tracejado: {pct(LIM_LTV, 0)}; {len(lt)} de {len(ind['cra'])} informam",
                   lambda v: f"{num_br(v, 0)}%", "ltv", BLUE, limite=LIM_LTV * 100)
            fonte()


# ---------------------------------------------------------------------------
# Originação
# ---------------------------------------------------------------------------
def tela_originacao():
    cabecalho("Originação", "Preço de referência, espaço por devedor e regiões onde a carteira já atua.")
    ind = indicadores(X, PL)
    kpis([("Ticket máximo para devedor novo", brl(PL * LIM_DEV) if PL else "—", f"{pct(LIM_DEV, 0)} do PL"),
          ("Caixa disponível", brl(ind["caixa"]), f"{pct(ind['caixa'] / PL)} do PL" if PL else ""),
          ("Devedores na carteira", str(len(ind["dev"])), "com devedor identificado"),
          ("Setores", str(ind["cra"]["Setor"].nunique()), "com CRA na carteira")])
    st.markdown('<div class="h2">Preço de referência por setor</div>', unsafe_allow_html=True)
    st.markdown('<p class="note">Taxas praticadas hoje nos CRAs da carteira, por setor e indexador. Ponto de partida para precificar operações novas.</p>',
                unsafe_allow_html=True)
    b = ind["cra"][ind["cra"]["Taxa_aa"].notna()]
    lin = []
    for (s, i), g in b.groupby([b["Setor"].fillna("Sem setor"), "Idx"]):
        lin.append({"Setor": s, "Indexador": i, "CRAs": len(g), "Mínima (%)": g["Taxa_aa"].min() * 100,
                    "Média ponderada (%)": (g["Taxa_aa"] * g["Valor_RS"]).sum() / g["Valor_RS"].sum() * 100, "Máxima (%)": g["Taxa_aa"].max() * 100,
                    "Volume": g["Valor_RS"].sum() / 1e3})
    t = pd.DataFrame(lin).round({"Mínima (%)": 2, "Média ponderada (%)": 2, "Máxima (%)": 2, "Volume": 0})
    grade(t, "preco", {"Mínima (%)": NUM("Mínima (% a.a.)"), "Média ponderada (%)": NUM("Média ponderada (% a.a.)"), "Máxima (%)": NUM("Máxima (% a.a.)"),
                       "Volume": NUM("Volume (R$ mil)")})
    fonte("taxa como informada pelo fundo; CDI+ em spread sobre o CDI e IPCA+ em juro real.")

    st.markdown(f'<div class="h2">Espaço por devedor até o limite de {pct(LIM_DEV, 0)} do PL</div>', unsafe_allow_html=True)
    dv = ind["dev"]
    t = pd.DataFrame({"Devedor": dv.index, "Grupo": [grupo_de(d) or "—" for d in dv.index], "Exposição": (dv.values / 1e3).round(0),
                      "% do PL": (dv.values / PL * 100).round(1), "Espaço até o limite": ((PL * LIM_DEV - dv.values) / 1e3).round(0),
                      "Situação": ["Evento de crédito" if any(vencido(c) for c in X.loc[X["Devedor_Final"] == d, "Codigo"]) else "" for d in dv.index]})
    grade(t, "espaco", {"Exposição": NUM("Exposição (R$ mil)"), "% do PL": PCT("% do PL"), "Espaço até o limite": NUM("Espaço até o limite (R$ mil)")},
          destinos=[{"v": "devedor", "d": d, "f": F} for d in dv.index])
    fonte("valores negativos indicam exposição acima do limite.")

    loc = IMV[IMV["Codigo_IF"].isin(X["Codigo"])] if len(IMV) else pd.DataFrame()
    st.markdown('<div class="h2">Onde a carteira atua</div>', unsafe_allow_html=True)
    if len(loc):
        m = loc.groupby(["Municipio_Comarca", "UF"]).size().reset_index(name="Matrículas").sort_values("Matrículas", ascending=False)
        grade(m.rename(columns={"Municipio_Comarca": "Município"}), "regioes")
        fonte(f"imóveis dos CRAs com documentos carregados ({loc['Codigo_IF'].nunique()} de {len(ind['cra'])}).")
    else:
        st.markdown('<p class="note">Aparece quando houver CRAs com imóveis carregados.</p>', unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Estruturação
# ---------------------------------------------------------------------------
def tela_estruturacao():
    cabecalho("Estruturação", "Documentação, garantias e custo das estruturas dos CRAs da carteira.")
    cra = X[X["Tipo_Ativo"] == "CRA"].sort_values("Valor_RS", ascending=False)
    doc = cra[cra["Codigo"].isin(CRA_IDX.index)]
    kpis([("CRAs com documentos", f"{len(doc)} de {len(cra)}", f"{pct(doc['Valor_RS'].sum() / cra['Valor_RS'].sum())} do volume em CRA" if len(cra) else ""),
          ("Com garantia real", str(GAR[GAR["Codigo_IF"].isin(doc["Codigo"]) & GAR["Tipo_Garantia"].astype(str).str.contains("fiduciária|Penhor", case=False)]["Codigo_IF"].nunique())
           if len(GAR) else "—", "alienação fiduciária ou penhor"),
          ("Securitizadoras", str(CRA["Securitizadora"].nunique()) if len(CRA) else "—", "nas emissões carregadas")])
    st.markdown('<div class="h2">Estrutura de cada CRA</div>', unsafe_allow_html=True)
    lin = []
    for _, a in cra.iterrows():
        c = CRA_IDX.loc[a["Codigo"]] if a["Codigo"] in CRA_IDX.index else None
        if c is not None:
            d = DSP[DSP["Codigo_IF"] == a["Codigo"]] if len(DSP) else pd.DataFrame()
            custo = d.loc[d["Tipo"] == "Anual", "Valor_RS"].sum() / c["Valor_Total_RS"] * 100 if len(d) else None
            lin.append({"CRA": a["Ativo"], "Código": a["Codigo"], "Documentos": "Completo", "Securitizadora": c["Securitizadora"], "Lastro": c.get("Tipo_Lastro"),
                        "Garantias": ", ".join(GAR.loc[GAR["Codigo_IF"] == a["Codigo"], "Tipo_Garantia"]) if len(GAR) else "",
                        "Imóveis": int((IMV["Codigo_IF"] == a["Codigo"]).sum()) if len(IMV) else None, "Custo anual (%)": custo,
                        "Agente fiduciário": c.get("Agente_Fiduciario")})
        else:
            lin.append({"CRA": a["Ativo"], "Código": a["Codigo"], "Documentos": "Pendente", "Securitizadora": "—", "Lastro": "—", "Garantias": "—",
                        "Imóveis": None, "Custo anual (%)": None, "Agente fiduciário": "—"})
    grade(pd.DataFrame(lin), "estrutura", {"Custo anual (%)": st.column_config.NumberColumn("Custo anual (% da emissão)", format="%.2f%%")},
          destinos=[{"v": "cra", "id": c, "f": F} for c in cra["Codigo"]])
    fonte("termos de securitização carregados na planilha; custo anual = despesas recorrentes ÷ valor da emissão.")
    pend = cra[~cra["Codigo"].isin(CRA_IDX.index)]
    if len(pend) and PL:
        st.markdown('<div class="h2">Próximos documentos a carregar</div>', unsafe_allow_html=True)
        st.markdown('<p class="note">Em ordem de peso no PL: carregar estes primeiro cobre a maior parte do risco.</p>', unsafe_allow_html=True)
        p = pend.head(10)
        grade(pd.DataFrame({"CRA": p["Ativo"], "Código": p["Codigo"], "% do PL": (p["Pct_PL"] * 100).round(1),
                            "Cobertura acumulada": (p["Valor_RS"].cumsum() / PL * 100).round(1)}), "pendentes",
              {"% do PL": PCT("% do PL"), "Cobertura acumulada": PCT("Cobertura acumulada")})


# ---------------------------------------------------------------------------
# Ficha do CRA
# ---------------------------------------------------------------------------
def tela_cra(cod):
    pos = CART[CART["Codigo"] == cod]
    tem = cod in CRA_IDX.index
    if pos.empty and not tem:
        st.warning("Ativo não encontrado.")
        return
    nome = CRA_IDX.loc[cod, "Nome_Ativo"] if tem else pos.iloc[0]["Ativo"]
    trilha(("Resumo", link(v="resumo", f=F)), ("Carteira", link(v="carteira", f=F)), (str(nome), None))
    if not tem:
        a = pos.iloc[0]
        cabecalho(str(nome), "Os documentos deste ativo ainda não foram carregados. Abaixo, o que consta na carteira do fundo.", f"{H(a['Tipo_Ativo'])} · {H(cod)}")
        campos([("Tipo", a["Tipo_Ativo"]), ("Classe", a["Classe"]), ("Taxa informada", taxa_txt(a["Taxa_aa"], a["Indexador"])),
                ("Vencimento", mes_br(a.get("Vencimento"))), ("Setor", a.get("Setor")), ("Devedor", a.get("Devedor_Final"))])
    else:
        c = CRA_IDX.loc[cod]
        dev = c["Devedor"]
        cabecalho(str(nome), f'Devedor: <a href="{link(v="devedor", d=dev, f=F)}" target="_self"><b>{H(dev)}</b></a>'
                  + (f" · {H(c['Grupo_Economico'])}" if not vazio(c.get("Grupo_Economico")) else ""), f"CRA · {H(cod)} · {H(c['Securitizadora'])}")
        if vencido(cod):
            dias = (HOJE - pd.Timestamp(c["Data_Vencimento"])).days
            st.markdown(f'<div class="al crit"><span class="nv">Crítico</span><span>{H(c["Situacao"])}. Vencimento em {data_br(c["Data_Vencimento"])}, há {dias} dias. '
                        f'Fonte: {H(c.get("Fonte_Situacao"))}.</span></div>', unsafe_allow_html=True)
        prazo = (pd.Timestamp(c["Data_Vencimento"]) - pd.Timestamp(c["Data_Emissao"])).days / 365.25
        kpis([("Valor da emissão", brl(c["Valor_Total_RS"]), f"{num_br(c.get('Quantidade'))} CRA de {brl(c.get('Valor_Unitario_RS'))}"),
              ("Remuneração", taxa_txt(c["Taxa_aa"], c["Indexador"]), "na emissão"), ("Emissão", data_br(c["Data_Emissao"]), f"prazo de {num_br(prazo, 1)} anos"),
              ("Vencimento", data_br(c["Data_Vencimento"]), situacao(cod)), ("Nos fundos da base", brl(pos["Valor_RS"].sum()), f"{pos['Fundo'].nunique()} fundo(s)")])
        st.markdown('<div class="h2">Características</div>', unsafe_allow_html=True)
        campos([("Securitizadora", c["Securitizadora"]), ("Emissão e série", f"{c['Numero_Emissao']} emissão, série {c['Serie']}"), ("Classe", c["Classe"]),
                ("Lastro", c.get("Lastro_Identificacao") or c.get("Tipo_Lastro")),
                ("Produto", f"{c.get('Produto')}, {num_br(c.get('Sacas_60kg'))} sacas" if not vazio(c.get("Produto")) else "—"), ("Safras", c.get("Safras")),
                ("Remuneração", c.get("Remuneracao_Texto")), ("Agente fiduciário", c.get("Agente_Fiduciario")), ("Coordenador líder", c.get("Coordenador_Lider")),
                ("Custodiante", c.get("Custodiante")), ("Escriturador", c.get("Escriturador")), ("Auditor", c.get("Auditor"))])

        f = FLX[FLX["Codigo_IF"] == cod].sort_values("Parcela") if len(FLX) else pd.DataFrame()
        if len(f):
            st.markdown('<div class="h2">Cronograma</div>', unsafe_allow_html=True)
            saldo, am, sal = 1.0, [], []
            for p in f["Pct_Amortizacao"].fillna(0):
                a_ = saldo * float(p)
                saldo -= a_
                am.append(a_ * 100)
                sal.append(saldo * 100)
            f = f.assign(Amort=am, Saldo=sal)
            fa = f[f["Amort"] > 0]
            legenda_fig(f"{num_br(fa['Amort'].iloc[-1], 0)}% do valor ficou para o último pagamento",
                        "Amortizações (% do valor original) e saldo devedor previsto; tracejado: hoje")
            fig = go.Figure()
            fig.add_bar(x=fa["Data_Pagamento"], y=fa["Amort"], name="Amortização", marker_color=BLUE, width=1000 * 3600 * 24 * 40,
                        text=[f"{num_br(v, 1)}%" for v in fa["Amort"]], textposition="outside", cliponaxis=False)
            fig.add_scatter(x=f["Data_Pagamento"], y=f["Saldo"], name="Saldo devedor previsto", mode="lines", line=dict(color=INK, width=2, shape="hv"))
            fig.add_vline(x=HOJE.timestamp() * 1000, line=dict(color=MUTED, dash="dash", width=1))
            fig.update_yaxes(ticksuffix="%", range=[0, 112])
            mostrar(estilo(fig, 340), f[["Parcela", "Data_Pagamento", "Juros", "Amortizacao", "Amort", "Saldo"]].rename(
                columns={"Amort": "Amortizado (% do original)", "Saldo": "Saldo (% do original)"}), f"cronograma_{cod}")
            fonte(f"{f['Fonte'].iloc[0]}. Percentuais do anexo convertidos para o valor original.")

        st.markdown('<div class="h2">Garantias e imóveis</div>', unsafe_allow_html=True)
        g = GAR[GAR["Codigo_IF"] == cod] if len(GAR) else pd.DataFrame()
        if len(g):
            grade(g[["Tipo_Garantia", "Descricao", "Garantidores"]].rename(columns={"Tipo_Garantia": "Garantia", "Descricao": "Descrição"}), f"gar_{cod}")
        im = IMV[IMV["Codigo_IF"] == cod] if len(IMV) else pd.DataFrame()
        if len(im):
            both = ((im["Lavoura"] == "S") & (im["Alienado_Fiduciariamente"] == "S")).sum()
            st.markdown(f'<p class="note">{len(im)} matrículas: {(im["Lavoura"] == "S").sum()} com lavoura, {(im["Alienado_Fiduciariamente"] == "S").sum()} '
                        f'em alienação fiduciária, {both} nas duas condições.</p>', unsafe_allow_html=True)
            grade(pd.DataFrame({"Matrícula": im["Matricula"], "Cartório": im["Cartorio"], "Comarca": im["Municipio_Comarca"] + "/" + im["UF"],
                                "Lavoura": im["Lavoura"].map({"S": "Sim", "N": "Não"}), "Alienação fiduciária": im["Alienado_Fiduciariamente"].map({"S": "Sim", "N": "Não"})}),
                  f"imv_{cod}")
        p = PRT[PRT["Codigo_IF"] == cod] if len(PRT) else pd.DataFrame()
        if len(p):
            st.markdown('<div class="h2">Partes</div>', unsafe_allow_html=True)
            grade(pd.DataFrame({"Papel": p["Papel"], "Nome": p["Nome"], "CPF/CNPJ": p["CPF_CNPJ"].map(mascara),
                                "Local": [f"{m}/{u}" if not vazio(m) else "—" for m, u in zip(p["Municipio"], p["UF"])]}), f"prt_{cod}",
                  destinos=[{"v": "devedor", "d": dev, "f": F} if pp in ("Devedora", "Avalista", "Garantidor") else {"v": "cra", "id": cod, "f": F} for pp in p["Papel"]])
            fonte("termo de securitização. Devedora, avalistas e garantidores levam à ficha do devedor.")
        d = DSP[DSP["Codigo_IF"] == cod] if len(DSP) else pd.DataFrame()
        if len(d):
            anual, flat = d.loc[d["Tipo"] == "Anual", "Valor_RS"].sum(), d.loc[d["Tipo"] == "Flat", "Valor_RS"].sum()
            st.markdown(f'<p class="note"><b>Custo da estrutura:</b> {brl(anual)} por ano ({pct(anual / c["Valor_Total_RS"], 2)} da emissão) e {brl(flat)} na emissão.</p>',
                        unsafe_allow_html=True)
    if len(pos):
        st.markdown('<div class="h2">Posição nos fundos</div>', unsafe_allow_html=True)
        grade(pd.DataFrame({"Fundo": pos["Fundo"], "Mês": pos["Mes_Ref"].map(mes_br), "Valor": (pos["Valor_RS"] / 1e3).round(0), "% do PL": (pos["Pct_PL"] * 100).round(1),
                            "Taxa informada": [taxa_txt(t, i) for t, i in zip(pos["Taxa_aa"], pos["Indexador"])], "Vencimento informado": pos["Vencimento"].map(mes_br)}),
              f"pos_{cod}", {"Valor": NUM("Valor (R$ mil)"), "% do PL": PCT("% do PL")})
        st.markdown('<div class="h2">Onde este ativo está entre os demais</div>', unsafe_allow_html=True)
        dispersao(CART[CART["Fundo"].isin(pos["Fundo"].unique())], f"cra_{cod}", destaque=cod)


# ---------------------------------------------------------------------------
# Ficha do devedor
# ---------------------------------------------------------------------------
def tela_devedor(dev):
    cods = list(CRA.loc[CRA["Devedor"] == dev, "Codigo_IF"]) if len(CRA) else []
    ops = CART[(CART["Devedor_Final"] == dev) | CART["Codigo"].isin(cods)].sort_values("Valor_RS", ascending=False)
    if ops.empty:
        st.warning("Devedor não encontrado.")
        return
    trilha(("Resumo", link(v="resumo", f=F)), ("Originação", link(v="originacao", f=F)), (dev, None))
    doc = CRA.loc[CRA["Devedor"] == dev, "CNPJ_CPF_Devedor"].dropna() if cods else pd.Series(dtype=str)
    grupo = grupo_de(dev)
    cabecalho(dev, f"{H(grupo)} (agrupamento a confirmar)" if grupo else "", "Devedor" + (f" · {mascara(doc.iloc[0])}" if len(doc) else ""))
    xc = ops[ops["Taxa_aa"].notna()]
    kpis([("Nos fundos da base", brl(ops["Valor_RS"].sum()), f"{ops['Fundo'].nunique()} fundo(s)"), ("Operações", str(ops["Codigo"].nunique()), "ativos distintos"),
          ("Taxa média", taxa_txt((xc["Taxa_aa"] * xc["Valor_RS"]).sum() / xc["Valor_RS"].sum(), xc["Indexador"].iloc[0]) if len(xc) else "—", "ponderada pelo valor"),
          ("Emissões com documentos", str(len(cods)), "")])
    st.markdown('<div class="h2">Onde este devedor toma crédito</div>', unsafe_allow_html=True)
    lin = []
    for _, r in ops.iterrows():
        c = CRA_IDX.loc[r["Codigo"]] if r["Codigo"] in CRA_IDX.index else None
        lin.append({"Operação": r["Ativo"], "Código": r["Codigo"], "Fundo": r["Fundo"], "Emissão": data_br(c["Data_Emissao"]) if c is not None else "—",
                    "Volume emitido": c["Valor_Total_RS"] / 1e3 if c is not None else None, "Posição": r["Valor_RS"] / 1e3,
                    "Taxa": taxa_txt(r["Taxa_aa"], r["Indexador"]), "Vencimento": data_br(c["Data_Vencimento"]) if c is not None else mes_br(r.get("Vencimento")),
                    "Situação": situacao(r["Codigo"])})
    grade(pd.DataFrame(lin).round({"Volume emitido": 0, "Posição": 0}), f"ops_{norm(dev)}", {"Volume emitido": NUM("Volume emitido (R$ mil)"), "Posição": NUM("Posição (R$ mil)")},
          destinos=[{"v": "cra", "id": c, "f": F} for c in ops["Codigo"]])
    fonte("posição nas carteiras da base; emissão, volume e vencimento dos documentos, quando carregados.")
    p = PRT[PRT["Codigo_IF"].isin(cods) & PRT["Papel"].isin(["Devedora", "Avalista", "Garantidor"])].drop_duplicates("Nome") if len(PRT) and cods else pd.DataFrame()
    if len(p):
        st.markdown('<div class="h2">Pessoas e empresas ligadas</div>', unsafe_allow_html=True)
        grade(pd.DataFrame({"Papel": p["Papel"], "Nome": p["Nome"], "Tipo": p["Tipo_Pessoa"], "CPF/CNPJ": p["CPF_CNPJ"].map(mascara),
                            "Local": [f"{m}/{u}" if not vazio(m) else "—" for m, u in zip(p["Municipio"], p["UF"])]}), f"lig_{norm(dev)}")
        fonte("termos de securitização. O grupo econômico é uma inferência a partir das partes e endereços.")
    im = IMV[IMV["Codigo_IF"].isin(cods)] if len(IMV) and cods else pd.DataFrame()
    if len(im):
        st.markdown('<div class="h2">Onde atua</div>', unsafe_allow_html=True)
        loc = im.groupby(["Municipio_Comarca", "UF"]).size()
        st.markdown('<p class="note">' + "; ".join(f"{m}/{u}: {n} matrícula(s)" for (m, u), n in loc.items()) + ".</p>", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Busca e roteamento
# ---------------------------------------------------------------------------
if busca and len(busca.strip()) >= 2:
    q = norm(busca)
    trilha(("Resumo", link(v="resumo", f=F)), ("Busca", None))
    cabecalho(f"Resultados para “{busca.strip()}”")
    res, dest = [], []
    for _, r in CART.drop_duplicates("Codigo").iterrows():
        if r["Tipo_Ativo"] != "Caixa" and (q in norm(r["Codigo"]) or q in norm(r["Ativo"])):
            res.append({"Tipo": "Ativo", "Resultado": r["Ativo"], "Detalhe": f"{r['Codigo']} · {r['Fundo']}"})
            dest.append({"v": "cra", "id": r["Codigo"], "f": F})
    for d in sorted(set(CART["Devedor_Final"].dropna()) | set(CRA["Devedor"].dropna() if len(CRA) else [])):
        if q in norm(d) or q in norm(grupo_de(d)):
            res.append({"Tipo": "Devedor", "Resultado": d, "Detalhe": grupo_de(d) or ""})
            dest.append({"v": "devedor", "d": d, "f": F})
    if res:
        grade(pd.DataFrame(res), "busca", destinos=dest)
    else:
        st.markdown('<p class="note">Nada encontrado.</p>', unsafe_allow_html=True)
elif V == "cra":
    tela_cra(Q.get("id", ""))
elif V == "devedor":
    tela_devedor(Q.get("d", ""))
else:
    {"resumo": tela_resumo, "carteira": tela_carteira, "riscos": tela_riscos, "originacao": tela_originacao,
     "estruturacao": tela_estruturacao}.get(V, tela_resumo)()

st.markdown('<div class="rodape">Dados das carteiras publicadas pelos fundos e dos documentos das emissões.</div>', unsafe_allow_html=True)
