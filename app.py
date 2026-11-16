"""Monitor de Crédito — leitura de carteiras e fichas de emissão."""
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
GOLD, INK, MUTED, LINE = "#2F4F9A", "#16181B", "#6A6F76", "#E6E8EB"
COR_CAPA = "#0F2A4A"
PALETA = ["#1F4E8C", "#C2410C", "#16181B", "#6B8CC2", "#8C939C", "#D9A47A", "#3F6E5A", "#7D5BA6"]

PREFIXOS = [
    ("cprf", "CPR-F"), ("cpr", "CPR-F"), ("cra", "CRA"), ("cri", "CRI"),
    ("debenture", "Debênture"), ("fidc", "Cotas de FIDC"), ("fiagro", "Cotas de Fiagro"),
    ("cdca", "CDCA"), ("nc", "Nota comercial"), ("notacomercial", "Nota comercial"),
]
COLUNAS = {
    "fundo": ["fundo", "carteira", "veiculo", "ticker"],
    "ativo": ["ativo", "nomedoativo", "papel", "operacao"],
    "codigo": ["codigoativo", "codigo", "cetip", "codigob3", "isin"],
    "valor": ["valor", "valorrs", "posicao", "saldo", "financeiro"],
    "instrumento": ["tipoativo", "instrumento", "tipo"],
    "devedor": ["devedor"],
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
    "gestora": ["gestora", "gestor"],
    "base": ["mesref", "database", "datadebase", "base", "mes", "referencia"],
    "pl": ["plrs", "pl", "plrmilhoes", "plrsmilhoes", "patrimonioliquido", "patrimonioliquidors", "patrimonio"],
}

st.markdown(
    f"""<style>
    .block-container {{ padding-top: 2rem; max-width: 1240px; }}
    .capa {{ background: {COR_CAPA}; color: #fff; padding: 32px 36px; margin-bottom: 20px; }}
    .tg-t {{ font-size: 36px; font-weight: 800; line-height: 1.08; margin: 6px 0 8px; }}
    .tg-d {{ font-size: 16px; color: rgba(255,255,255,0.88); margin: 0 0 8px; }}
    .tg-m {{ font-size: 13px; color: rgba(255,255,255,0.72); }}
    .kpis {{ display: grid; grid-template-columns: repeat(6, minmax(0, 1fr)); border-top: 1px solid {INK}; border-bottom: 1px solid {LINE}; margin-bottom: 20px; }}
    .kpi {{ padding: 10px 10px 10px 0; min-width: 0; }}
    .kpi + .kpi {{ padding-left: 10px; border-left: 1px solid {LINE}; }}
    .kpi .l {{ font-size: 12px; color: {MUTED}; }}
    .kpi .v {{ font-size: 19px; font-weight: 700; color: {INK}; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
    .kpi .n {{ font-size: 11px; color: {MUTED}; }}
    .campos {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 0 18px; }}
    .campo {{ padding: 7px 0; border-bottom: 1px solid {LINE}; }}
    .campo .l {{ font-size: 11px; color: {MUTED}; }}
    .campo .v {{ font-size: 13.5px; font-weight: 600; }}
    @media (max-width: 900px) {{ .kpis {{ grid-template-columns: repeat(2, 1fr); }} .campos {{ grid-template-columns: 1fr; }} }}
    </style>""",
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


def limpar_texto(s) -> str:
    if vazio(s):
        return ""
    txt = str(s).strip()
    return "" if txt.lower() in ("nan", "none", "nat") else txt


def num_br(v, dec=0) -> str:
    if vazio(v):
        return "—"
    try:
        val = float(v)
    except (TypeError, ValueError):
        return "—"
    return "—" if np.isnan(val) else f"{val:,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")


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
    d = re.sub(r"(\s+(I{1,3}|IV|V|VI{0,3}|IX|X|\d+[ªa]?\\s*S(érie)?|\\d+S|S[eê]nior|Mezanino|Sub(ordinada)?))+$", "", d, flags=re.I)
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
    out = [{
        por: g, "Ativos": len(x), "Volume": x["Valor"].sum(),
        "Mínimo": x["Taxa"].min(), "Média ponderada": media_pond(x),
        "Mediana": x["Taxa"].median(), "Máximo": x["Taxa"].max(),
    } for g, x in sub.groupby(por)]
    return pd.DataFrame(out).sort_values("Volume", ascending=False).reset_index(drop=True)


def operacoes(d: pd.DataFrame) -> pd.DataFrame:
    x = d.copy()
    x["Chave"] = np.where(x["Codigo"].str.len() > 3, x["Codigo"].str.upper(), x["Ativo"].map(norm))
    linhas = []
    for k, g in x.groupby("Chave", sort=False):
        idx = g.groupby("Indexador")["Valor"].sum().idxmax()
        gi = g[g["Indexador"] == idx]
        linhas.append({
            "Chave": k, "Ativo": g.loc[g["Valor"].idxmax(), "Ativo"],
            "Devedor": g["Devedor"].iloc[0], "Codigo": g["Codigo"].iloc[0],
            "Instrumento": g["Instrumento"].iloc[0], "Indexador": idx,
            "Taxa": media_pond(gi), "Volume": g["Valor"].sum(),
            "Nº fundos": int(g["Fundo"].nunique()),
            "Fundos": ",
