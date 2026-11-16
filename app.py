"""
Monitor de Crédito

Lê a planilha Monitor_Credito_base_fundos.xlsx do repositório (ou uma planilha enviada pela barra lateral)
e mostra as carteiras dos fundos: volumes, taxas praticadas, concentração por devedor,
comparação entre fundos, fichas de ativo/devedor e a carteira completa para exportar.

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

ARQUIVO = "Monitor_Credito_base_fundos.xlsx"
MOSTRAR_CPF_COMPLETO = False

MID, GOLD, INK, MUTED, LINE, RED = "#8C939C", "#2F4F9A", "#16181B", "#6A6F76", "#E6E8EB", "#A32020"
COR_CAPA = "#0F2A4A"

CORES_INDEXADOR = {
    "CDI+": "#1F4E8C",
    "IPCA+": "#C2410C",
    "%CDI": "#6B8CC2",
    "Pré": "#7A7F87",
    "USD": "#8C6D3F",
    "Sem indexador": "#C9CDD2",
}
CORES_INSTRUMENTO = {
    "CRA": "#16181B",
    "CPR-F": "#1F4E8C",
    "CRI": "#6B8CC2",
    "Debênture": "#8C939C",
    "Nota comercial": "#C2410C",
    "CDCA": "#5A6068",
    "Cotas de Fiagro": "#B5B9BF",
    "Cotas de FIDC": "#D9A47A",
    "Outros": "#DADDE1",
}
PALETA_FUNDOS = [
    "#1F4E8C", "#C2410C", "#16181B", "#6B8CC2", "#8C939C",
    "#D9A47A", "#3F6E5A", "#7D5BA6", "#B5B9BF", "#A63D40",
]

PREFIXOS = [
    ("cprf", "CPR-F"),
    ("cpr", "CPR-F"),
    ("cra", "CRA"),
    ("cri", "CRI"),
    ("debenture", "Debênture"),
    ("fidc", "Cotas de FIDC"),
    ("fiagro", "Cotas de Fiagro"),
    ("cdca", "CDCA"),
    ("nc", "Nota comercial"),
    ("notacomercial", "Nota comercial"),
]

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

COL_FUNDOS = {
    "fundo": ["fundo", "ticker", "codigo"],
    "nome": ["nome", "nomefundo", "nomedofundo", "razaosocial"],
    "gestora": ["gestora", "gestor"],
    "base": ["mesref", "database", "datadebase", "base", "mes", "referencia"],
    "pl": ["plrs", "pl", "plrmilhoes", "plrsmilhoes", "patrimonioliquido", "patrimonioliquidors", "patrimonio"],
    "caixa": ["caixa", "caixadopl", "caixapl", "caixa%"],
}

UNID_INDEXADOR = {
    "CDI+": ("Spread sobre o CDI", "CDI + %"),
    "IPCA+": ("Juro real sobre o IPCA", "IPCA + %"),
    "%CDI": ("Percentual do CDI", "% do CDI"),
    "Pré": ("Taxa prefixada", "% a.a."),
}


def _detectar_celular() -> bool:
    try:
        ua = st.context.headers.get("User-Agent", "") or ""
    except Exception:
        ua = ""
    return any(k in ua for k in ("iPhone", "Android", "Mobile", "iPad"))


st.markdown(
    f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Schibsted+Grotesk:wght@400;500;600;700;800&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;1,6..72,400&display=swap');
html, body, .stApp, button, input, select, textarea {{ font-family: 'Schibsted Grotesk', 'Segoe UI', system-ui, sans-serif; }}
.stApp {{ background: #FFFFFF; }}
.block-container {{ padding-top: 2.2rem; max-width: 1240px; }}
.capa {{ background: {COR_CAPA}; color: #FFFFFF; padding: 44px 48px 38px; margin: 0 0 28px; }}
.kick {{ font-size: 13px; font-weight: 600; color: rgba(255,255,255,0.72); display: flex; gap: 10px; }}
.kick b {{ color: #FFFFFF; font-weight: 600; }}
.tg-t {{ font-size: 48px; font-weight: 800; color: #FFFFFF; line-height: 1.05; letter-spacing: -0.03em; margin: 12px 0 14px; max-width: 900px; }}
.tg-d {{ font-family: 'Newsreader', Georgia, serif; font-size: 21px; line-height: 1.48; color: rgba(255,255,255,0.88); max-width: 760px; margin: 0 0 16px; }}
.tg-m {{ font-size: 13px; color: rgba(255,255,255,0.70); }}
div[data-testid="stDownloadButton"] button {{ font-size: 12.5px; padding: 2px 12px; min-height: 30px; }}
.sc-id {{ font-size: 12.5px; color: {MUTED}; letter-spacing: 0.02em; }}
.sc-d {{ font-size: 20px; font-weight: 700; letter-spacing: -0.01em; color: {INK}; margin: 2px 0; }}
.sc-alias {{ font-family: 'Newsreader', Georgia, serif; font-size: 15px; color: #4A5057; }}
.sc-meta {{ display: flex; flex-wrap: wrap; gap: 6px; margin: 8px 0 6px; }}
.bdg {{ display: inline-block; font-size: 12px; padding: 2px 10px; border: 1px solid {LINE}; border-radius: 999px; color: {INK}; background: #FFFFFF; }}
.bdg.hi {{ background: #FBEAEA; border-color: #F1C9C9; color: #8E1B1B; }}
.bdg.md {{ background: #FFF3D6; border-color: #F0DDA8; color: #7A4F00; }}
.bdg.lo {{ background: #E5F2EA; border-color: #C5E1CF; color: #1F5A3D; }}
.sumline {{ font-size: 13.5px; color: {MUTED}; margin: 6px 0 12px; }}
.alerta {{ background: #FAFAFB; border: 1px solid {LINE}; border-left: 3px solid {RED}; padding: 12px 16px; margin: 0 0 20px; font-size: 14.5px; }}
.campos {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 0 24px; }}
.campo {{ padding: 9px 0; border-bottom: 1px solid {LINE}; }}
.campo .l {{ font-size: 12px; color: {MUTED}; }}
.campo .v {{ font-size: 14.5px; color: {INK}; font-weight: 600; }}
@media (max-width: 900px) {{ .campos {{ grid-template-columns: 1fr; }} }}
.kpis {{ display: grid; grid-template-columns: repeat(6, minmax(0, 1fr)); border-top: 1px solid {INK}; border-bottom: 1px solid {LINE}; margin: 4px 0 26px; }}
.kpi {{ padding: 14px 14px 14px 0; min-width: 0; }}
.kpi + .kpi {{ padding-left: 14px; border-left: 1px solid {LINE}; }}
.kpi .l {{ font-size: 12px; color: {MUTED}; }}
.kpi .v {{ font-size: 22px; font-weight: 700; color: {INK}; font-variant-numeric: tabular-nums; line-height: 1.25; letter-spacing: -0.01em; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
.kpi .n {{ font-size: 11.5px; color: {MUTED}; }}
@media (max-width: 1000px) {{ .kpis {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }} }}
.lead {{ font-family: 'Newsreader', Georgia, serif; font-size: 19px; line-height: 1.65; color: #2C3036; max-width: 800px; margin: 0 0 24px; }}
.fig {{ font-size: 11.5px; font-weight: 700; color: {MUTED}; margin-top: 18px; text-transform: uppercase; letter-spacing: 0.04em; }}
.figt {{ font-size: 18px; font-weight: 700; color: {INK}; letter-spacing: -0.01em; }}
.figs {{ font-family: 'Newsreader', Georgia, serif; font-size: 15.5px; color: #4A5057; margin-bottom: 6px; }}
.src {{ font-size: 11.5px; color: {MUTED}; margin: 4px 0 16px; }}
.note {{ font-family: 'Newsreader', Georgia, serif; font-size: 16.5px; color: #3A3E44; line-height: 1.58; max-width: 800px; }}
.h2 {{ font-size: 24px; font-weight: 700; color: {INK}; letter-spacing: -0.015em; margin: 34px 0 8px; padding-top: 24px; border-top: 1px solid {LINE}; }}
div[data-testid="stTabs"] button p {{ font-size: 14.5px; font-weight: 600; }}
div[data-testid="stDataFrame"] {{ border-top: 1px solid {INK}; }}
@media (max-width: 640px) {{
  .block-container {{ padding: 2.2rem 0.9rem 2rem; }}
  .capa {{ padding: 26px 20px 22px; margin-bottom: 20px; }}
  .tg-t {{ font-size: 30px; }}
  .tg-d {{ font-size: 17px; }}
  .kpi {{ padding: 10px 8px 10px 0; }}
  .kpi .v {{ font-size: 18px; white-space: normal; }}
  .lead {{ font-size: 16px; line-height: 1.58; }}
  .h2 {{ font-size: 20px; margin-top: 24px; padding-top: 16px; }}
}}
</style>
""",
    unsafe_allow_html=True,
)


def norm(s) -> str:
    s = unicodedata.normalize("NFD", "" if s is None else str(s))
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]", "", s.lower())


def vazio(v) -> bool:
    if v is None or v is pd.NaT:
        return True
    if isinstance(v, (float, np.floating)) and np.isnan(v):
        return True
    return isinstance(v, str) and v.strip() in ("", "nan", "None", "NaT")


def num_br(v, dec=0) -> str:
    if vazio(v):
        return "—"
    try:
        val = float(v)
    except (TypeError, ValueError):
        return "—"
    if np.isnan(val):
        return "—"
    return f"{val:,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def brl(v) -> str:
    if vazio(v):
        return "—"
    val = float(v)
    a = abs(val)
    if a >= 1e9:
        return f"R$ {num_br(val / 1e9, 2)} bi"
    if a >= 1e6:
        return f"R$ {num_br(val / 1e6, 1)} mi"
    if a >= 1e3:
        return f"R$ {num_br(val / 1e3, 0)} mil"
    return f"R$ {num_br(val, 0)}"


def taxa_txt(v, idx="CDI+") -> str:
    if vazio(v):
        return "—"
    return {
        "CDI+": f"CDI + {num_br(v, 2)}%",
        "IPCA+": f"IPCA + {num_br(v, 2)}%",
        "%CDI": f"{num_br(v, 1)}% do CDI",
        "Pré": f"{num_br(v, 2)}% a.a.",
    }.get(idx, f"{num_br(v, 2)}%")


def para_numero(v) -> float:
    if vazio(v):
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
    if not n or n in ("na", "nan", "none"):
        return "Sem indexador"
    if "ipca" in n:
        return "IPCA+"
    if "pct" in n or ("%" in str(txt) and "cdi" in n):
        return "%CDI"
    if "cdi" in n or n == "di":
        return "CDI+"
    if "pre" in n:
        return "Pré"
    return str(txt).strip()


def instrumento_de(ativo) -> str:
    primeira = norm(str(ativo).split(" ")[0])
    for pre, nome in PREFIXOS:
        if primeira == pre:
            return nome
    return "Outros"


def devedor_de(ativo) -> str:
    d = re.sub(r"^(CRA|CRI|CPR-F|CPRF|CPR|Debênture|Debenture|FIDC|FIAGRO|CDCA|NC)\s+", "", str(ativo).strip(), flags=re.I)
    d = re.split(r"\s+-\s+", d)[0]
    d = re.sub(r"(\s+(I{1,3}|IV|V|VI{0,3}|IX|X|\d+[ªa]?\s*S(érie)?|\d+S|S[eê]nior|Mezanino|Sub(ordinada)?))+$", "", d, flags=re.I)
    return d.strip() or str(ativo)


def mapear_colunas(cols, mapa_chaves: dict[str, list[str]]) -> dict[str, str]:
    out = {}
    for campo, chaves in mapa_chaves.items():
        for c in cols:
            if norm(c) in chaves and c not in out.values():
                out[campo] = c
                break
    return out


def data_br(v) -> str:
    return "—" if vazio(v) else pd.Timestamp(v).strftime("%d/%m/%Y")


def mascara(doc) -> str:
    if vazio(doc):
        return "—"
    d = str(doc).strip()
    m = re.match(r"^(\d{3})\.(\d{3})\.(\d{3})-(\d{2})$", d)
    return d if (MOSTRAR_CPF_COMPLETO or not m) else f"***.{m.group(2)}.{m.group(3)}-**"


def hhi(valores: pd.Series) -> float:
    s = valores / valores.sum()
    return float((s ** 2).sum() * 10000)


def media_pond(d: pd.DataFrame, col="Taxa") -> float | None:
    x = d[d[col].notna()]
    soma = x["Valor"].sum()
    return float((x[col] * x["Valor"]).sum() / soma) if len(x) and soma > 0 else None


def dispersao(d: pd.DataFrame, por: str) -> pd.DataFrame:
    sub = d[d["Taxa"].notna()]
    if sub.empty:
        return pd.DataFrame()
    out = []
    for g, x in sub.groupby(por):
        out.append({
            por: g,
            "Ativos": len(x),
            "Volume": x["Valor"].sum(),
            "Mínimo": x["Taxa"].min(),
            "Média ponderada": media_pond(x),
            "Mediana": x["Taxa"].median(),
            "Máximo": x["Taxa"].max(),
        })
    return pd.DataFrame(out).sort_values("Volume", ascending=False).reset_index(drop=True)


def operacoes(d: pd.DataFrame) -> pd.DataFrame:
    x = d.copy()
    x["Chave"] = np.where(x["Codigo"].str.len() > 3, x["Codigo"].str.upper(), x["Ativo"].map(norm))
    linhas = []
    for k, g in x.groupby("Chave", sort=False):
        idx = g.groupby("Indexador")["Valor"].sum().idxmax()
        gi = g[g["Indexador"] == idx]
        linhas.append({
            "Chave": k,
            "Ativo": g.loc[g["Valor"].idxmax(), "Ativo"],
            "Devedor": g["Devedor"].iloc[0],
            "Codigo": g["Codigo"].iloc[0],
            "Instrumento": g["Instrumento"].iloc[0],
            "Indexador": idx,
            "Taxa": media_pond(gi),
            "Volume": g["Valor"].sum(),
            "Nº fundos": int(g["Fundo"].nunique()),
            "Fundos": ", ".join(sorted(g["Fundo"].unique())),
        })
    return pd.DataFrame(linhas)


def rank_view(r: pd.DataFrame, total: float, curto=False, com_fundo=False) -> pd.DataFrame:
    cod = r["Codigo"].astype(str).str.strip().replace({"": "—", "nan": "—", "None": "—"})
    v = pd.DataFrame({
        "#": r["#"],
        "Operação": r["Ativo"],
        "Código": cod,
        "Instrumento": r["Instrumento"],
        "Taxa": [taxa_txt(t, i) for t, i in zip(r["Taxa"], r["Indexador"])],
        "Volume": (r["Volume"] / 1e3).round(0),
        "% do total": (r["Volume"] / total * 100).round(2) if total else 0.0,
        "Fundos": r["Fundos"],
    })
    if curto:
        v = v.drop(columns=["Instrumento", "% do total", "Fundos"])
        v["Operação"] = v["Operação"].str.replace(
            r"^(CRA|CRI|CPR-F|CPR|Debênture|FIDC|FIAGRO|CDCA|NC)\s+", "", regex=True
        )
    if com_fundo:
        v = v.drop(columns=[c for c in ("#", "Fundos") if c in v.columns])
        v.insert(2, "Fundo", r["Fundos"].values)
    return v


def rank_cfg(compacto: bool) -> dict:
    return {
        "#": st.column_config.NumberColumn("#", width=32 if compacto else 40),
        "Operação": st.column_config.TextColumn("Operação", width=135 if compacto else "medium"),
        "Taxa": st.column_config.TextColumn("Taxa", width=95 if compacto else None),
        "Volume": st.column_config.NumberColumn("R$ mil" if compacto else "Volume (R$ mil)", format="localized", width=75 if compacto else None),
        "% do total": st.column_config.NumberColumn("% do total", format="%.2f%%"),
        "Fundos": st.column_config.TextColumn("Fundos", width="medium"),
        "Fundo": st.column_config.TextColumn("Fundo", width=80 if compacto else "small"),
        "Código": st.column_config.TextColumn("Código", width=105 if compacto else "small"),
    }


def estilo(fig, altura=380, legenda=True, compacto=False):
    if compacto:
        altura = max(260, int(altura * 0.75))
    fig.update_layout(
        template="simple_white",
        height=altura,
        separators=",.",
        margin=dict(l=4, r=8, t=10, b=4) if compacto else dict(l=8, r=16, t=10, b=8),
        font=dict(family="Schibsted Grotesk, Segoe UI, sans-serif", size=11 if compacto else 13, color=INK),
        dragmode=False,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=legenda,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, title=None),
        hoverlabel=dict(bgcolor="white", font_size=13),
    )
    fig.update_xaxes(showgrid=False, linecolor=LINE, tickfont=dict(color=MUTED), fixedrange=True)
    fig.update_yaxes(showgrid=True, gridcolor="#EEF0F2", linecolor=LINE, tickfont=dict(color=MUTED), fixedrange=True)
    return fig


def mostrar(fig, dados: pd.DataFrame | None = None, nome: str = "grafico"):
    cfg = {
        "displaylogo": False,
        "modeBarButtons": [["toImage"]],
        "toImageButtonOptions": {"format": "png", "filename": f"monitor_{nome}", "scale": 2},
    }
    st.plotly_chart(fig, use_container_width=True, config=cfg, key=f"g_{nome}")
    if dados is not None and len(dados):
        buf = io.BytesIO()
        dados.to_excel(buf, index=False, sheet_name="dados")
        st.download_button(
            "Baixar dados (Excel)",
            buf.getvalue(),
            file_name=f"monitor_{nome}.xlsx",
            key=f"dl_{nome}",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )


def legenda_fig(n, titulo, sub=""):
    st.markdown(
        f'<div class="fig">Figura {n}</div><div class="figt">{titulo}</div>'
        + (f'<div class="figs">{sub}</div>' if sub else ""),
        unsafe_allow_html=True,
    )


def fonte(txt="carteiras informadas nos relatórios de gestão dos fundos."):
    st.markdown(f'<div class="src">Fonte: {txt}</div>', unsafe_allow_html=True)


def tabela(df_tab, **kw):
    st.dataframe(df_tab, hide_index=True, use_container_width=True, **kw)


def kpis_html(itens):
    st.markdown(
        '<div class="kpis">'
        + "".join(f'<div class="kpi"><div class="l">{l}</div><div class="v">{v}</div><div class="n">{n}</div></div>' for l, v, n in itens)
        + "</div>",
        unsafe_allow_html=True,
    )


def campos_html(pares):
    st.markdown(
        '<div class="campos">'
        + "".join(f'<div class="campo"><div class="l">{l}</div><div class="v">{"—" if vazio(v) else v}</div></div>' for l, v in pares)
        + "</div>",
        unsafe_allow_html=True,
    )


@st.cache_data(show_spinner=False)
def ler_planilha(conteudo: bytes | None) -> pd.DataFrame:
    fonte_ = io.BytesIO(conteudo) if conteudo else ARQUIVO
    try:
        return pd.read_excel(fonte_, sheet_name="Carteira")
    except ValueError:
        fonte_2 = io.BytesIO(conteudo) if conteudo else ARQUIVO
        return pd.read_excel(fonte_2)


@st.cache_data(show_spinner=False)
def ler_fundos(conteudo: bytes | None) -> pd.DataFrame:
    fonte_ = io.BytesIO(conteudo) if conteudo else ARQUIVO
    try:
        bruto = pd.read_excel(fonte_, sheet_name="Fundos")
    except Exception:
        return pd.DataFrame()
    if bruto is None or bruto.empty:
        return pd.DataFrame()
    mp = mapear_colunas(bruto.columns, COL_FUNDOS)
    if "fundo" not in mp or "pl" not in mp:
        return pd.DataFrame()
    f = pd.DataFrame({"Fundo": bruto[mp["fundo"]].astype(str).str.strip()})
    f["Nome"] = bruto[mp["nome"]].fillna("").astype(str).str.strip() if "nome" in mp else ""
    f["Gestora"] = bruto[mp["gestora"]].fillna("").astype(str).str.strip() if "gestora" in mp else ""
    f["Base"] = bruto[mp["base"]].fillna("").astype(str).str.strip() if "base" in mp else ""
    pl = bruto[mp["pl"]].map(para_numero)
    f["PL"] = np.where(pl < 1e6, pl * 1e6, pl)
    if "caixa" in mp:
        cx = bruto[mp["caixa"]].map(para_numero)
        if cx.notna().any() and cx.dropna().abs().median() < 1:
            cx = cx * 100
        f["Caixa"] = cx
    else:
        f["Caixa"] = np.nan
    return f[f["Fundo"].str.len() > 0].drop_duplicates("Fundo").reset_index(drop=True)


@st.cache_data(show_spinner=False)
def ler_docs(conteudo: bytes | None) -> dict[str, pd.DataFrame]:
    fonte_ = io.BytesIO(conteudo) if conteudo else ARQUIVO
    try:
        abas = pd.read_excel(fonte_, sheet_name=None)
    except Exception:
        abas = {}
    out = {}
    for nome in ["CRA", "Fluxo", "Partes", "Garantias", "Imoveis", "Despesas"]:
        df_aba = abas.get(nome, pd.DataFrame()).dropna(how="all").reset_index(drop=True)
        for col_txt in ("Codigo_IF", "Matricula", "CPF_CNPJ", "CNPJ_CPF_Devedor"):
            if col_txt in df_aba.columns:
                df_aba[col_txt] = df_aba[col_txt].fillna("").astype(str).str.strip()
        out[nome] = df_aba
    for c in ["Data_Emissao", "Data_Vencimento"]:
        if c in out["CRA"].columns:
            out["CRA"][c] = pd.to_datetime(out["CRA"][c], errors="coerce")
    if "Data_Pagamento" in out["Fluxo"].columns:
        out["Fluxo"]["Data_Pagamento"] = pd.to_datetime(out["Fluxo"]["Data_Pagamento"], errors="coerce")
    for nome, cols in {
        "Fluxo": ["Pct_Amortizacao"],
        "Despesas": ["Valor_RS"],
        "CRA": ["Taxa_aa", "Valor_Total_RS", "Quantidade", "Valor_Unitario_RS", "Sacas_60kg"],
    }.items():
        for c in cols:
            if c in out[nome].columns:
                out[nome][c] = pd.to_numeric(out[nome][c], errors="coerce")
    return out


def preparar(bruto: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    mp = mapear_colunas(bruto.columns, COLUNAS)
    faltam = [c for c in ("fundo", "ativo", "valor") if c not in mp]
    if faltam:
        raise ValueError("A planilha precisa das colunas Fundo, Ativo e Valor. Não encontrei: " + ", ".join(faltam) + ".")
    df = pd.DataFrame({
        "Fundo": bruto[mp["fundo"]].fillna("").astype(str).str.strip(),
        "Ativo": bruto[mp["ativo"]].fillna("").astype(str).str.strip(),
        "Codigo": bruto[mp["codigo"]].fillna("").astype(str).str.strip().replace({"nan": "", "-": "", "None": ""}) if "codigo" in mp else "",
        "Valor": bruto[mp["valor"]].map(para_numero),
    })
    df["Indexador"] = bruto[mp["indexador"]].map(indexador_de) if "indexador" in mp else "Sem indexador"
    if "taxa" in mp:
        t = bruto[mp["taxa"]].map(para_numero)
        if t.dropna().abs().median() < 1:
            t = t * 100
        df["Taxa"] = t
    else:
        df["Taxa"] = np.nan
    df.loc[df["Indexador"] == "Sem indexador", "Taxa"] = np.nan
    df.loc[(df["Indexador"] == "CDI+") & (df["Taxa"] > 30), "Indexador"] = "%CDI"
    if "instrumento" in mp:
        ti = bruto[mp["instrumento"]].fillna("").astype(str).str.strip().replace({
            "Cota de Fiagro": "Cotas de Fiagro",
            "Cota de FIDC": "Cotas de FIDC",
            "nan": "",
        })
        df["Instrumento"] = np.where(ti != "", ti, df["Ativo"].map(instrumento_de))
    else:
        df["Instrumento"] = df["Ativo"].map(instrumento_de)
    dv = bruto[mp["devedor"]].fillna("").astype(str).str.strip().replace({"nan": "", "None": ""}) if "devedor" in mp else pd.Series("", index=bruto.index)
    df["Devedor"] = np.where(dv != "", dv, df["Ativo"].map(devedor_de))
    if "ltv" in mp:
        ltv = bruto[mp["ltv"]].map(para_numero)
        df["LTV"] = ltv * (100 if ltv.dropna().median() < 1.5 else 1)
    else:
        df["LTV"] = np.nan
    df["Segmento"] = bruto[mp["segmento"]].fillna("").astype(str).str.strip().replace({"nan": "", "None": ""}) if "segmento" in mp else ""
    df["Vencimento"] = pd.to_datetime(bruto[mp["vencimento"]].astype(str).str[:10], errors="coerce") if "vencimento" in mp else pd.NaT
    df["Duration"] = bruto[mp["duration"]].map(para_numero) if "duration" in mp else np.nan
    df["Rating"] = bruto[mp["rating"]].fillna("").astype(str).str.strip().replace({"nan": ""}) if "rating" in mp else ""
    df["Mes"] = bruto[mp["mes"]].fillna("").astype(str).str.strip().str[:7].replace({"nan": ""}) if "mes" in mp else ""
    df["Gestora"] = bruto[mp["gestora"]].fillna("").astype(str).str.strip().replace({"nan": ""}) if "gestora" in mp else ""
    if "pct_pl" in mp:
        pp = bruto[mp["pct_pl"]].map(para_numero)
        if pp.notna().any() and pp.dropna().abs().median() < 0.5:
            pp = pp * 100
        df["PctPL"] = pp
    else:
        df["PctPL"] = np.nan
    df = df[(df["Ativo"] != "") & (df["Ativo"].str.lower() != "nan") & df["Valor"].notna() & (df["Valor"] > 0)]
    df = df[~df["Ativo"].map(norm).str.startswith(("total", "caixa", "patrimonio", "rendimentos")) & (df["Instrumento"] != "Caixa")]
    return df.reset_index(drop=True), mp


def buscar_cra_doc(cra_df: pd.DataFrame, cod: str) -> pd.Series | None:
    if cra_df.empty or "Codigo_IF" not in cra_df.columns or vazio(cod):
        return None
    hits = cra_df[cra_df["Codigo_IF"] == str(cod).strip()]
    return hits.iloc[0] if not hits.empty else None


def situacao_cra(cra_df: pd.DataFrame, cod: str) -> str:
    row = buscar_cra_doc(cra_df, cod)
    if row is not None and not vazio(row.get("Situacao")):
        return str(row["Situacao"])
    return ""


@st.dialog("Ficha da Operação", width="large")
def dialog_cra(cod: str, df_base: pd.DataFrame, docs: dict[str, pd.DataFrame]):
    pos = df_base[df_base["Codigo"] == cod]
    c = buscar_cra_doc(docs["CRA"], cod)
    if pos.empty and c is None:
        st.warning("Ativo não encontrado.")
        return
    nome = c["Nome_Ativo"] if (c is not None and not vazio(c.get("Nome_Ativo"))) else pos.iloc[0]["Ativo"]
    if c is None:
        a = pos.iloc[0]
        st.markdown(f'<div class="figt">{nome}</div><div class="figs">{cod} · documentos da emissão ainda não carregados</div>', unsafe_allow_html=True)
        campos_html([
            ("Instrumento", a["Instrumento"]),
            ("Taxa informada", taxa_txt(a["Taxa"], a["Indexador"])),
            ("Devedor", a["Devedor"]),
            ("Setor", a["Segmento"] or "—"),
            ("Vencimento", data_br(a["Vencimento"])),
            ("Fundos", ", ".join(sorted(pos["Fundo"].unique()))),
        ])
    else:
        dev = c.get("Devedor", "")
        st.markdown(
            f'<div class="sc-id">CRA · {cod} · {c.get("Securitizadora", "—")}</div>'
            f'<div class="figt">{nome}</div>'
            f'<div class="figs">Devedor: <b>{dev}</b>'
            + (f' · {c["Grupo_Economico"]}' if not vazio(c.get("Grupo_Economico")) else "")
            + "</div>",
            unsafe_allow_html=True,
        )
        sit = situacao_cra(docs["CRA"], cod)
        if "vencido" in norm(sit) and not vazio(c.get("Data_Vencimento")):
            dias = (pd.Timestamp.today().normalize() - pd.Timestamp(c["Data_Vencimento"])).days
            st.markdown(
                f'<div class="alerta"><b>{sit}.</b> Vencimento em {data_br(c["Data_Vencimento"])}, há {dias} dias. Fonte: {c.get("Fonte_Situacao", "—")}.</div>',
                unsafe_allow_html=True,
            )
        prazo_txt = "—"
        if not vazio(c.get("Data_Vencimento")) and not vazio(c.get("Data_Emissao")):
            prazo = (pd.Timestamp(c["Data_Vencimento"]) - pd.Timestamp(c["Data_Emissao"])).days / 365.25
            prazo_txt = f"prazo de {num_br(prazo, 1)} anos"
        tx_em = c["Taxa_aa"] * 100 if not vazio(c.get("Taxa_aa")) else np.nan
        kpis_html([
            ("Valor da emissão", brl(c.get("Valor_Total_RS")), f"{num_br(c.get('Quantidade'))} CRA de {brl(c.get('Valor_Unitario_RS'))}"),
            ("Remuneração", taxa_txt(tx_em, indexador_de(c.get("Indexador"))), "na emissão"),
            ("Emissão", data_br(c.get("Data_Emissao")), prazo_txt),
            ("Vencimento", data_br(c.get("Data_Vencimento")), sit or ""),
            ("Nos fundos da base", brl(pos["Valor"].sum()), f"{pos['Fundo'].nunique()} fundo(s)"),
            ("Classe", c.get("Classe") or "—", f"série {c.get('Serie', '—')}"),
        ])
        campos_html([
            ("Securitizadora", c.get("Securitizadora")),
            ("Emissão", f"{c.get('Numero_Emissao', '—')} emissão, série {c.get('Serie', '—')}"),
            ("Lastro", c.get("Lastro_Identificacao") or c.get("Tipo_Lastro")),
            ("Produto", f"{c.get('Produto')}, {num_br(c.get('Sacas_60kg'))} sacas" if not vazio(c.get("Produto")) else "—"),
            ("Safras", c.get("Safras")),
            ("Remuneração", c.get("Remuneracao_Texto")),
            ("Agente fiduciário", c.get("Agente_Fiduciario")),
            ("Coordenador líder", c.get("Coordenador_Lider")),
            ("Custodiante", c.get("Custodiante")),
            ("Escriturador", c.get("Escriturador")),
            ("Auditor", c.get("Auditor")),
            ("Fonte", c.get("Fonte")),
        ])
        flx = docs["Fluxo"][docs["Fluxo"]["Codigo_IF"] == cod].sort_values("Parcela") if "Codigo_IF" in docs["Fluxo"].columns else pd.DataFrame()
        if len(flx):
            saldo, am, sal = 1.0, [], []
            for p in flx["Pct_Amortizacao"].fillna(0):
                a_ = saldo * float(p)
                saldo -= a_
                am.append(a_ * 100)
                sal.append(saldo * 100)
            flx = flx.assign(Amort=am, Saldo=sal)
            fig = go.Figure()
            fig.add_bar(x=flx["Data_Pagamento"], y=flx["Amort"], name="Amortização", marker_color=GOLD)
            fig.add_scatter(x=flx["Data_Pagamento"], y=flx["Saldo"], name="Saldo previsto", mode="lines", line=dict(color=INK, width=2, shape="hv"))
            fig.update_yaxes(ticksuffix="%", range=[0, 112], title=None)
            st.plotly_chart(estilo(fig, 280), use_container_width=True)
        gar = docs["Garantias"][docs["Garantias"]["Codigo_IF"] == cod] if "Codigo_IF" in docs["Garantias"].columns else pd.DataFrame()
        if len(gar):
            st.markdown('<div class="figt" style="margin-top:14px">Garantias</div>', unsafe_allow_html=True)
            tabela(gar[["Tipo_Garantia", "Descricao", "Garantidores"]].rename(columns={"Tipo_Garantia": "Garantia", "Descricao": "Descrição"}))
        prt = docs["Partes"][docs["Partes"]["Codigo_IF"] == cod] if "Codigo_IF" in docs["Partes"].columns else pd.DataFrame()
        if len(prt):
            st.markdown('<div class="figt" style="margin-top:14px">Partes</div>', unsafe_allow_html=True)
            tabela(pd.DataFrame({
                "Papel": prt["Papel"],
                "Nome": prt["Nome"],
                "CPF/CNPJ": prt["CPF_CNPJ"].map(mascara),
                "Local": [f"{m}/{u}" if not vazio(m) else "—" for m, u in zip(prt["Municipio"], prt["UF"])],
            }))

    if len(pos):
        st.markdown('<div class="figt" style="margin-top:14px">Posição nos fundos</div>', unsafe_allow_html=True)
        tabela(
            pd.DataFrame({
                "Fundo": pos["Fundo"],
                "Valor": (pos["Valor"] / 1e3).round(0),
                "% do PL": pos["PctPL"].round(2),
                "Taxa informada": [taxa_txt(t, i) for t, i in zip(pos["Taxa"], pos["Indexador"])],
            }),
            column_config={
                "Valor": st.column_config.NumberColumn("Valor (R$ mil)", format="localized"),
                "% do PL": st.column_config.NumberColumn(format="%.2f%%"),
            },
        )


def tabela_nav(dfv, destinos, chave, df_base=None, docs=None, **kw):
    ev = st.dataframe(
        dfv,
        hide_index=True,
        use_container_width=True,
        on_select="rerun",
        selection_mode="single-row",
        key=f"nav_{chave}",
        **kw,
    )
    rows = ev.selection.rows if ev and ev.selection else []
    if rows and rows[0] < len(destinos) and destinos[rows[0]]:
        dest = destinos[rows[0]]
        if dest.get("v") == "cra" and dest.get("id"):
            dialog_cra(dest["id"], df_base, docs)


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
    df_all, _ = preparar(ler_planilha(conteudo))
    fundos_info = ler_fundos(conteudo)
    docs = ler_docs(conteudo)
except FileNotFoundError:
    st.error(f"Não encontrei o arquivo {ARQUIVO} no repositório. Confira o nome do arquivo ou envie a planilha pela barra lateral.")
    st.stop()
except Exception as e:
    st.error(f"Não foi possível ler a planilha: {e}")
    st.stop()

if df_all.empty:
    st.warning("A planilha não tem linhas com Fundo, Ativo e Valor preenchidos.")
    st.stop()

with st.sidebar:
    st.markdown("### Filtros")
    fundos_disp = sorted(df_all["Fundo"].unique())
    fundos = st.multiselect("Fundos", fundos_disp, default=fundos_disp)
    idx_disp = [i for i in ["CDI+", "IPCA+", "%CDI", "Pré"] if i in set(df_all["Indexador"])] + sorted(
        set(df_all["Indexador"]) - {"CDI+", "IPCA+", "%CDI", "Pré"}
    )
    idxs = st.multiselect("Indexador", idx_disp, default=idx_disp)
    inst_disp = sorted(df_all["Instrumento"].unique())
    insts = st.multiselect("Instrumento", inst_disp, default=inst_disp)
    segs = []
    if (df_all["Segmento"] != "").any():
        seg_disp = sorted(s for s in df_all["Segmento"].unique() if s)
        segs = st.multiselect("Segmento", seg_disp, default=seg_disp)
    busca = st.text_input("Buscar ativo, devedor ou código")
    compacto = st.toggle("Modo celular (tabelas e gráficos enxutos)", value=_detectar_celular())

df = df_all[df_all["Fundo"].isin(fundos) & df_all["Indexador"].isin(idxs) & df_all["Instrumento"].isin(insts)]
if segs:
    df = df[df["Segmento"].isin(segs) | (df["Segmento"] == "")]
if busca:
    nb = norm(busca)
    df = df[
        df["Ativo"].map(norm).str.contains(nb, regex=False)
        | df["Devedor"].map(norm).str.contains(nb, regex=False)
        | df["Codigo"].map(norm).str.contains(nb, regex=False)
    ]

tem_seg = (df["Segmento"] != "").any()
tem_venc = df["Vencimento"].notna().any() or df["Duration"].notna().any()
_todos_fundos = sorted(df_all["Fundo"].unique())
CORES_FUNDO = {f: PALETA_FUNDOS[i % len(PALETA_FUNDOS)] for i, f in enumerate(_todos_fundos)}
GESTORA = dict(zip(fundos_info["Fundo"], fundos_info["Gestora"])) if len(fundos_info) else {}
for _f, _g in df_all[df_all["Gestora"] != ""].
