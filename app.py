<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Monitor de Crédito — TeraAg</title>
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;1,6..72,400&family=Schibsted+Grotesk:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
<style>
  :root {
    --bg: #ffffff;
    --surface: #f7f8fa;
    --surface-2: #eff2f5;
    --ink: #16181b;
    --muted: #6a6f76;
    --line: #e6e8eb;
    --line-strong: #16181b;
    --capa: #0f2a4a;
    --accent-blue: #1f4e8c;
    --accent-orange: #c2410c;
    --red: #a32020;
    --red-bg: #fbeaea;
    --red-border: #f1c9c9;
    --amber-bg: #fff3d6;
    --amber-border: #f0dda8;
    --amber-ink: #7a4f00;
    --green-bg: #e5f2ea;
    --green-border: #c5e1cf;
    --green-ink: #1f5a3d;
    --font-sans: 'Schibsted Grotesk', 'Segoe UI', system-ui, -apple-system, sans-serif;
    --font-serif: 'Newsreader', Georgia, serif;
  }

  * { box-sizing: border-box; }
  html, body {
    margin: 0;
    padding: 0;
    background: var(--bg);
    color: var(--ink);
    font-family: var(--font-sans);
    font-size: 14px;
    line-height: 1.45;
    -webkit-font-smoothing: antialiased;
  }

  .shell {
    max-width: 1280px;
    margin: 0 auto;
    padding: 28px 24px 64px;
  }

  /* Capa institucional */
  .capa {
    background: var(--capa);
    color: #ffffff;
    padding: 40px 44px 36px;
    margin-bottom: 24px;
  }
  .capa-top {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 20px;
    flex-wrap: wrap;
  }
  .kick {
    font-size: 13px;
    font-weight: 600;
    letter-spacing: 0.02em;
    color: rgba(255, 255, 255, 0.75);
  }
  .kick b { color: #ffffff; }
  .capa h1 {
    font-size: 42px;
    font-weight: 800;
    letter-spacing: -0.03em;
    line-height: 1.06;
    margin: 10px 0 12px;
  }
  .capa p.sub {
    font-family: var(--font-serif);
    font-size: 20px;
    line-height: 1.45;
    color: rgba(255, 255, 255, 0.9);
    margin: 0 0 16px;
    max-width: 760px;
  }
  .capa .meta {
    font-size: 13px;
    color: rgba(255, 255, 255, 0.72);
  }
  .capa-actions {
    display: flex;
    gap: 10px;
    align-items: center;
    flex-wrap: wrap;
  }
  .btn {
    appearance: none;
    border: 1px solid var(--line);
    background: #ffffff;
    color: var(--ink);
    font-family: var(--font-sans);
    font-size: 13px;
    font-weight: 600;
    padding: 8px 14px;
    border-radius: 6px;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    gap: 6px;
    transition: background 0.12s ease, border-color 0.12s ease;
  }
  .btn:hover { background: var(--surface); border-color: #c7ccd2; }
  .btn.primary {
    background: var(--accent-blue);
    border-color: var(--accent-blue);
    color: #ffffff;
  }
  .btn.primary:hover { background: #183e71; }
  .btn.capa-btn {
    background: rgba(255, 255, 255, 0.12);
    border-color: rgba(255, 255, 255, 0.28);
    color: #ffffff;
  }
  .btn.capa-btn:hover { background: rgba(255, 255, 255, 0.2); }

  /* Alerta de evento de crédito */
  .alerta {
    background: #fafafb;
    border: 1px solid var(--line);
    border-left: 3px solid var(--red);
    padding: 12px 16px;
    margin-bottom: 20px;
    font-size: 14px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    flex-wrap: wrap;
  }
  .alerta a { color: var(--ink); font-weight: 600; text-decoration: underline; cursor: pointer; }

  /* Barra de filtros */
  .filter-bar {
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 8px;
    padding: 14px 16px;
    margin-bottom: 24px;
    display: grid;
    grid-template-columns: repeat(5, minmax(0, 1fr));
    gap: 12px;
    align-items: end;
  }
  @media (max-width: 980px) {
    .filter-bar { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  }
  @media (max-width: 560px) {
    .filter-bar { grid-template-columns: 1fr; }
    .capa { padding: 24px 20px; }
    .capa h1 { font-size: 30px; }
  }
  .field label {
    display: block;
    font-size: 12px;
    font-weight: 600;
    color: var(--muted);
    margin-bottom: 5px;
  }
  .field input, .field select {
    width: 100%;
    border: 1px solid var(--line);
    background: #ffffff;
    color: var(--ink);
    font-family: var(--font-sans);
    font-size: 13px;
    padding: 7px 10px;
    border-radius: 6px;
  }
  .multi-box {
    border: 1px solid var(--line);
    background: #ffffff;
    border-radius: 6px;
    padding: 6px 8px;
    max-height: 92px;
    overflow-y: auto;
    display: flex;
    flex-wrap: wrap;
    gap: 4px 10px;
  }
  .multi-box label {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    font-size: 12px;
    font-weight: 500;
    color: var(--ink);
    margin: 0;
    cursor: pointer;
  }

  /* KPIs */
  .kpis {
    display: grid;
    grid-template-columns: repeat(6, minmax(0, 1fr));
    border-top: 1px solid var(--line-strong);
    border-bottom: 1px solid var(--line);
    margin-bottom: 20px;
  }
  @media (max-width: 1024px) {
    .kpis { grid-template-columns: repeat(3, minmax(0, 1fr)); }
  }
  @media (max-width: 580px) {
    .kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  }
  .kpi {
    padding: 14px 14px 14px 0;
    min-width: 0;
  }
  .kpi + .kpi { padding-left: 14px; border-left: 1px solid var(--line); }
  @media (max-width: 1024px) {
    .kpi:nth-child(3n+1) { padding-left: 0; border-left: 0; }
  }
  .kpi .l { font-size: 12px; color: var(--muted); }
  .kpi .v {
    font-size: 22px;
    font-weight: 700;
    color: var(--ink);
    font-variant-numeric: tabular-nums;
    margin: 2px 0;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .kpi .v.alert { color: var(--red); }
  .kpi .n { font-size: 11.5px; color: var(--muted); }

  .lead {
    font-family: var(--font-serif);
    font-size: 19px;
    line-height: 1.65;
    color: #2c3036;
    max-width: 820px;
    margin: 0 0 24px;
  }

  /* Abas */
  .tabs {
    display: flex;
    gap: 4px;
    border-bottom: 1px solid var(--line);
    margin-bottom: 24px;
    overflow-x: auto;
  }
  .tab {
    appearance: none;
    background: none;
    border: 0;
    border-bottom: 2px solid transparent;
    padding: 10px 16px;
    font-family: var(--font-sans);
    font-size: 14px;
    font-weight: 600;
    color: var(--muted);
    cursor: pointer;
    white-space: nowrap;
  }
  .tab:hover { color: var(--ink); }
  .tab.active {
    color: var(--ink);
    border-bottom-color: var(--accent-blue);
  }
  .tab .cnt {
    font-size: 11px;
    background: var(--surface-2);
    color: var(--muted);
    padding: 1px 6px;
    border-radius: 999px;
    margin-left: 6px;
    font-variant-numeric: tabular-nums;
  }

  /* Seções e gráficos */
  .grid-2 {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 24px;
    margin-bottom: 28px;
  }
  @media (max-width: 900px) {
    .grid-2 { grid-template-columns: 1fr; }
  }
  .card {
    border: 1px solid var(--line);
    border-radius: 8px;
    padding: 18px 20px;
    background: #ffffff;
  }
  .fig-num { font-size: 11.5px; font-weight: 700; color: var(--muted); text-transform: uppercase; letter-spacing: 0.04em; }
  .fig-title { font-size: 18px; font-weight: 700; color: var(--ink); margin: 2px 0 4px; }
  .fig-sub { font-family: var(--font-serif); font-size: 15px; color: #4a5057; margin: 0 0 12px; }
  .fig-src { font-size: 11.5px; color: var(--muted); margin-top: 10px; }

  .h2 {
    font-size: 23px;
    font-weight: 700;
    color: var(--ink);
    letter-spacing: -0.015em;
    margin: 32px 0 8px;
    padding-top: 22px;
    border-top: 1px solid var(--line);
  }
  .note {
    font-family: var(--font-serif);
    font-size: 16.5px;
    color: #3a3e44;
    line-height: 1.55;
    max-width: 820px;
    margin: 0 0 14px;
  }

  /* Tabelas */
  .tbl-wrap {
    border-top: 1px solid var(--line-strong);
    border-bottom: 1px solid var(--line);
    overflow-x: auto;
    background: #ffffff;
  }
  table {
    width: 100%;
    border-collapse: collapse;
    font-size: 13px;
    font-variant-numeric: tabular-nums;
  }
  th {
    text-align: left;
    font-size: 11.5px;
    font-weight: 700;
    color: var(--muted);
    padding: 9px 10px;
    border-bottom: 1px solid var(--line);
    cursor: pointer;
    user-select: none;
    white-space: nowrap;
  }
  th:hover { color: var(--ink); }
  th.num, td.num { text-align: right; }
  td {
    padding: 8px 10px;
    border-bottom: 1px solid var(--line);
    vertical-align: middle;
  }
  tr.clickable { cursor: pointer; }
  tr.clickable:hover { background: var(--surface); }

  .bdg {
    display: inline-block;
    font-size: 11.5px;
    font-weight: 600;
    padding: 2px 8px;
    border: 1px solid var(--line);
    border-radius: 999px;
    color: var(--ink);
    background: #ffffff;
    white-space: nowrap;
  }
  .bdg.hi { background: var(--red-bg); border-color: var(--red-border); color: var(--red); }
  .bdg.md { background: var(--amber-bg); border-color: var(--amber-border); color: var(--amber-ink); }
  .bdg.lo { background: var(--green-bg); border-color: var(--green-border); color: var(--green-ink); }
  .link-inline { color: var(--accent-blue); font-weight: 600; text-decoration: none; cursor: pointer; }
  .link-inline:hover { text-decoration: underline; }

  /* Cards de pesquisa */
  .op-card {
    border: 1px solid var(--line);
    border-radius: 8px;
    padding: 16px 18px;
    margin-bottom: 14px;
  }
  .op-head {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 12px;
    flex-wrap: wrap;
    margin-bottom: 10px;
  }
  .op-title { font-size: 18px; font-weight: 700; margin: 2px 0; }
  .op-sub { font-size: 12.5px; color: var(--muted); }
  .badges { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 6px; }

  /* Drawer / Modal de ficha detalhada */
  .modal-backdrop {
    position: fixed;
    inset: 0;
    background: rgba(12, 18, 26, 0.55);
    z-index: 900;
    display: none;
    justify-content: flex-end;
  }
  .modal-backdrop.open { display: flex; }
  .drawer {
    width: min(760px, 100vw);
    height: 100vh;
    background: #ffffff;
    overflow-y: auto;
    padding: 28px 32px 48px;
    box-shadow: -8px 0 32px rgba(0,0,0,0.18);
  }
  .drawer-head {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 12px;
    padding-bottom: 14px;
    border-bottom: 1px solid var(--line);
    margin-bottom: 18px;
  }
  .campos {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 0 24px;
    margin-bottom: 18px;
  }
  @media (max-width: 600px) { .campos { grid-template-columns: 1fr; } }
  .campo { padding: 8px 0; border-bottom: 1px solid var(--line); }
  .campo .l { font-size: 11.5px; color: var(--muted); }
  .campo .v { font-size: 14px; font-weight: 600; color: var(--ink); }

  /* Modal de importação */
  .center-modal {
    margin: auto;
    width: min(680px, 94vw);
    background: #ffffff;
    border-radius: 10px;
    padding: 24px 28px;
    max-height: 90vh;
    overflow-y: auto;
  }
  textarea.json-in {
    width: 100%;
    height: 180px;
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 12px;
    border: 1px solid var(--line);
    border-radius: 6px;
    padding: 10px;
    margin: 8px 0 12px;
  }
</style>
</head>
<body>
<div class="shell">
  <header class="capa">
    <div class="capa-top">
      <div>
        <div class="kick"><b>Crédito privado agro</b> · TeraAg</div>
        <h1>Monitor de Crédito</h1>
        <p class="sub">Taxas, volumes, concentração por devedor e lastro de emissões em Fiagros e FIDCs — em um só lugar.</p>
        <div class="meta" id="capa-meta">Carregando base...</div>
      </div>
      <div class="capa-actions">
        <button class="btn capa-btn" id="btn-abrir-import">Carregar JSON / Planilha</button>
        <button class="btn primary" id="btn-export-csv">Exportar CSV (pt-BR)</button>
      </div>
    </div>
  </header>

  <div id="alerta-credito" class="alerta" style="display:none;"></div>

  <section class="filter-bar" aria-label="Filtros da carteira">
    <div class="field">
      <label>Fundos</label>
      <div class="multi-box" id="f-fundos"></div>
    </div>
    <div class="field">
      <label>Indexador</label>
      <div class="multi-box" id="f-idxs"></div>
    </div>
    <div class="field">
      <label>Instrumento</label>
      <div class="multi-box" id="f-insts"></div>
    </div>
    <div class="field">
      <label for="f-seg">Segmento</label>
      <select id="f-seg"><option value="">Todos os segmentos</option></select>
    </div>
    <div class="field">
      <label for="f-busca">Buscar ativo, devedor ou código</label>
      <input id="f-busca" type="search" placeholder="Ex.: Cooxupé, CRA0220079D..." />
    </div>
  </section>

  <section class="kpis" id="kpis"></section>
  <p class="lead" id="lead"></p>

  <nav class="tabs" role="tablist">
    <button class="tab active" data-tab="visao">Visão geral</button>
    <button class="tab" data-tab="taxas">Taxas</button>
    <button class="tab" data-tab="concentracao">Concentração</button>
    <button class="tab" data-tab="fundos">Fundos</button>
    <button class="tab" data-tab="pesquisa">Pesquisa</button>
    <button class="tab" data-tab="carteira">Carteira <span class="cnt" id="cnt-carteira">0</span></button>
  </nav>

  <main id="tab-visao">
    <div class="grid-2">
      <div class="card">
        <div class="fig-num">Figura 1</div>
        <div class="fig-title" id="fig1-title">Volume por fundo</div>
        <div class="fig-sub">Volume em carteira (R$ milhões) e participação no total filtrado</div>
        <div id="chart-vol-fundo"></div>
        <div class="fig-src">Fonte: carteiras informadas nos relatórios de gestão dos fundos.</div>
      </div>
      <div class="card">
        <div class="fig-num">Figura 2</div>
        <div class="fig-title" id="fig2-title">Composição por instrumento</div>
        <div class="fig-sub">Participação percentual por instrumento dentro de cada fundo</div>
        <div id="chart-comp-inst"></div>
        <div class="fig-src">Fonte: carteiras informadas nos relatórios de gestão dos fundos.</div>
      </div>
    </div>

    <h2 class="h2">Principais operações</h2>
    <p class="note">Cada operação reúne o mesmo ativo em todos os fundos filtrados (pelo código IF; sem código, pelo nome normalizado). Volume é a soma das posições; taxa é a média ponderada pelo volume.</p>

    <div style="display:flex; gap:14px; align-items:center; flex-wrap:wrap; margin-bottom:14px;">
      <label style="font-size:12.5px; font-weight:600; color:var(--muted);">Indexador dos rankings de taxa:</label>
      <div id="idx-rank-pills" style="display:flex; gap:6px; flex-wrap:wrap;"></div>
      <label style="font-size:12.5px; font-weight:600; color:var(--muted); margin-left:auto;">Top:</label>
      <select id="top-n" style="border:1px solid var(--line); border-radius:6px; padding:5px 8px; font-size:13px;">
        <option value="5">5</option>
        <option value="10" selected>10</option>
        <option value="15">15</option>
        <option value="20">20</option>
      </select>
    </div>

    <div class="card" style="margin-bottom:20px;">
      <div class="fig-title">Maiores operações por volume</div>
      <div class="fig-sub">Clique em uma linha para abrir a ficha detalhada da operação e do termo de securitização</div>
      <div class="tbl-wrap" id="tbl-top-vol"></div>
    </div>

    <div class="grid-2">
      <div class="card">
        <div class="fig-title" id="lbl-maior-taxa">Maiores taxas</div>
        <div class="fig-sub">Maior remuneração ponderada por volume</div>
        <div class="tbl-wrap" id="tbl-maior-taxa"></div>
      </div>
      <div class="card">
        <div class="fig-title" id="lbl-menor-taxa">Menores taxas</div>
        <div class="fig-sub">Menor remuneração ponderada por volume</div>
        <div class="tbl-wrap" id="tbl-menor-taxa"></div>
      </div>
    </div>

    <div class="card">
      <div class="fig-num">Figura 3</div>
      <div class="fig-title">Volume × Taxa das operações</div>
      <div class="fig-sub">Tamanho proporcional ao volume em carteira; linha tracejada indica a mediana da taxa</div>
      <div id="chart-scatter-ops"></div>
      <div class="fig-src">Fonte: carteiras informadas nos relatórios de gestão dos fundos.</div>
    </div>
  </main>

  <main id="tab-taxas" style="display:none;">
    <div style="display:flex; gap:8px; flex-wrap:wrap; margin-bottom:16px;" id="taxas-idx-pills"></div>
    <div class="grid-2">
      <div class="card">
        <div class="fig-num">Figura 4</div>
        <div class="fig-title">Dispersão das taxas por fundo</div>
        <div class="fig-sub">Cada círculo representa um ativo; barra vertical marca a média ponderada</div>
        <div id="chart-strip-fundos"></div>
        <div class="fig-src">Fonte: carteiras informadas nos relatórios de gestão dos fundos.</div>
      </div>
      <div class="card">
        <div class="fig-num">Figura 5</div>
        <div class="fig-title">Volume por faixa de taxa (0,5 p.p.)</div>
        <div class="fig-sub">Concentração de saldo financeiro por faixa de remuneração</div>
        <div id="chart-hist-faixas"></div>
        <div class="fig-src">Fonte: carteiras informadas nos relatórios de gestão dos fundos.</div>
      </div>
    </div>

    <h2 class="h2">Tabela de dispersão por grupo</h2>
    <div style="display:flex; gap:8px; margin-bottom:12px;" id="disp-group-pills"></div>
    <div class="tbl-wrap" id="tbl-dispersao"></div>
  </main>

  <main id="tab-concentracao" style="display:none;">
    <div class="grid-2">
      <div class="card">
        <div class="fig-num">Figura 6</div>
        <div class="fig-title">Maiores devedores</div>
        <div class="fig-sub">Soma de todas as séries e fundos filtrados (R$ milhões)</div>
        <div id="chart-top-devedores"></div>
        <div class="fig-src">Fonte: carteiras informadas nos relatórios de gestão dos fundos.</div>
      </div>
      <div class="card">
        <div class="fig-num">Figura 7</div>
        <div class="fig-title">Curva de concentração acumulada</div>
        <div class="fig-sub">Participação acumulada do maior para o menor devedor</div>
        <div id="chart-curva-conc"></div>
        <div class="fig-src">Fonte: carteiras informadas nos relatórios de gestão dos fundos.</div>
      </div>
    </div>

    <h2 class="h2">Mesmo devedor em fundos diferentes</h2>
    <p class="note">Diferenças de taxa para o mesmo devedor refletem séries, datas de aquisição, indexadores ou garantias distintas.</p>
    <div class="tbl-wrap" id="tbl-cruzados"></div>
  </main>

  <main id="tab-fundos" style="display:none;">
    <div class="kpis" id="kpis-fundos"></div>
    <div class="tbl-wrap" id="tbl-fundos" style="margin-bottom:20px;"></div>
    <div id="detalhe-fundo-box"></div>
  </main>

  <main id="tab-pesquisa" style="display:none;">
    <p class="note">Busque por código IF ou nome do devedor. Cada cartão reúne o mesmo ativo nos fundos filtrados e destaca a dispersão de taxas em bps.</p>
    <div style="display:flex; gap:8px; flex-wrap:wrap; margin-bottom:14px;" id="pesquisa-sugestoes"></div>
    <div id="pesquisa-resultados"></div>
  </main>

  <main id="tab-carteira" style="display:none;">
    <div class="tbl-wrap" id="tbl-carteira-completa"></div>
  </main>
</div>

<!-- Drawer de Ficha (CRA / Devedor) -->
<div class="modal-backdrop" id="drawer-backdrop">
  <div class="drawer" role="dialog" aria-modal="true" aria-labelledby="drawer-title">
    <div class="drawer-head">
      <div>
        <div class="sc-id" id="drawer-kick">Ficha</div>
        <div class="fig-title" id="drawer-title" style="font-size:24px;">—</div>
        <div class="fig-sub" id="drawer-sub">—</div>
      </div>
      <button class="btn" id="btn-fechar-drawer">Fechar ✕</button>
    </div>
    <div id="drawer-body"></div>
  </div>
</div>

<!-- Modal de Carga de Dados JSON -->
<div class="modal-backdrop" id="import-backdrop">
  <div class="center-modal" role="dialog" aria-modal="true">
    <div class="drawer-head" style="margin-bottom:12px;">
      <div>
        <div class="fig-title">Carregar dados do Monitor</div>
        <div class="fig-sub">Cole um JSON no formato { carteira: [...], fundos: [...], docs: { CRA: [...], Fluxo: [...], Partes: [...], Garantias: [...], Imoveis: [...], Despesas: [...] } }</div>
      </div>
      <button class="btn" id="btn-fechar-import">Fechar ✕</button>
    </div>
    <input type="file" id="file-json" accept=".json" style="margin-bottom:10px;" />
    <textarea class="json-in" id="json-text" placeholder='{"carteira":[...],"fundos":[...],"docs":{...}}'></textarea>
    <div style="display:flex; gap:10px; justify-content:flex-end;">
      <button class="btn" id="btn-restaurar-sample">Restaurar amostra</button>
      <button class="btn primary" id="btn-aplicar-json">Aplicar dados</button>
    </div>
  </div>
</div>

<script>
(function() {
  // Base amostral estruturada no exato formato de colunas da planilha (Carteira, Fundos, CRA, Fluxo, Partes, Garantias, Imoveis, Despesas)
  const DEFAULT_DATA = {
    fundos: [
      { Fundo: "KNCA11", Nome: "Kinea Crédito Agro", Gestora: "Kinea (Itaú)", Base: "2026-09", PL: 2164500000, Caixa: 14.0 },
      { Fundo: "VGIA11", Nome: "Valora CRA Fiagro", Gestora: "Valora Gestão de Investimentos", Base: "2026-08", PL: 1020000000, Caixa: 15.96 },
      { Fundo: "SNAG11", Nome: "Suno Agro", Gestora: "Suno Asset", Base: "2026-09", PL: 892700000, Caixa: 4.5 },
      { Fundo: "RZAG11", Nome: "Riza Agro", Gestora: "Riza Asset", Base: "2026-09", PL: 662080000, Caixa: 21.09 },
      { Fundo: "AZQA11", Nome: "AZ Quest Luna Fiagro", Gestora: "AZ Quest", Base: "2026-09", PL: 537910000, Caixa: 8.71 },
      { Fundo: "VCRA11", Nome: "Vectis Datagro Crédito Agro", Gestora: "Vectis Capital Solutions", Base: "2026-09", PL: 463100000, Caixa: 3.8 }
    ],
    carteira: [
      { Fundo: "KNCA11", Ativo: "CRA Citrosuco Sr", Codigo_Ativo: "5638424SN2", Devedor: "Citrosuco", Instrumento: "Cotas de FIDC", Indexador: "IPCA+", Cupom: 8.00, Segmento: "Citros", Vencimento: "2031-06-15", Duration: 3.1, Rating: "AA", Mes: "2026-09", Valor: 200700000, Pct_PL: 9.3, LTV: 62 },
      { Fundo: "KNCA11", Ativo: "CPR-F Cooxupé", Codigo_Ativo: "26I06955859", Devedor: "Cooxupé", Instrumento: "CPR-F", Indexador: "CDI+", Cupom: 1.20, Segmento: "Cooperativa", Vencimento: "2031-09-15", Duration: 2.8, Rating: "AA+", Mes: "2026-09", Valor: 110200000, Pct_PL: 5.1, LTV: 55 },
      { Fundo: "KNCA11", Ativo: "CRA Cocal", Codigo_Ativo: "CRA022007KI", Devedor: "Cocal", Instrumento: "CRA", Indexador: "IPCA+", Cupom: 10.65, Segmento: "Sucroenergético", Vencimento: "2030-08-15", Duration: 2.6, Rating: "AA-", Mes: "2026-09", Valor: 110200000, Pct_PL: 5.1, LTV: 68 },
      { Fundo: "KNCA11", Ativo: "CRA Grupo Durli", Codigo_Ativo: "CRA02400D4A", Devedor: "Grupo Durli", Instrumento: "CRA", Indexador: "CDI+", Cupom: 2.87, Segmento: "Proteína Animal", Vencimento: "2030-07-15", Duration: 2.5, Rating: "A+", Mes: "2026-09", Valor: 106700000, Pct_PL: 4.9, LTV: 60 },
      { Fundo: "KNCA11", Ativo: "CRA Cooxupé 2027", Codigo_Ativo: "CRA024007K9", Devedor: "Cooxupé", Instrumento: "CRA", Indexador: "CDI+", Cupom: 1.20, Segmento: "Cooperativa", Vencimento: "2027-07-16", Duration: 1.9, Rating: "AA+", Mes: "2026-09", Valor: 64000000, Pct_PL: 3.0, LTV: 52 },
      { Fundo: "VGIA11", Ativo: "CRA Fiagril VI", Codigo_Ativo: "CRA02400E76", Devedor: "Fiagril", Instrumento: "CRA", Indexador: "CDI+", Cupom: 3.80, Segmento: "Distribuidora", Vencimento: "2029-10-05", Duration: 1.3, Rating: "A", Mes: "2026-08", Valor: 99055355.7, Pct_PL: 9.71, LTV: 70 },
      { Fundo: "VGIA11", Ativo: "CRA Fortaleza do Guaporé", Codigo_Ativo: "CRA026005EH", Devedor: "Fortaleza do Guaporé", Instrumento: "CRA", Indexador: "CDI+", Cupom: 3.70, Segmento: "Produtor", Vencimento: "2034-06-28", Duration: 3.5, Rating: "A", Mes: "2026-08", Valor: 70600984.65, Pct_PL: 6.92, LTV: 58 },
      { Fundo: "VGIA11", Ativo: "CRA Languiru", Codigo_Ativo: "CRA0220040H", Devedor: "Languiru", Instrumento: "CRA", Indexador: "CDI+", Cupom: 6.75, Segmento: "Cooperativa", Vencimento: "2026-05-08", Duration: 0.0, Rating: "D", Mes: "2026-08", Valor: 61742978.66, Pct_PL: 6.05, LTV: 78 },
      { Fundo: "VGIA11", Ativo: "CPR-F Alexandre Rizzi", Codigo_Ativo: "25F01993316", Devedor: "Alexandre Rizzi", Instrumento: "CPR-F", Indexador: "CDI+", Cupom: 4.00, Segmento: "Produtor", Vencimento: "2031-06-26", Duration: 2.1, Rating: "A-", Mes: "2026-08", Valor: 35146842.98, Pct_PL: 3.45, LTV: 61 },
      { Fundo: "VGIA11", Ativo: "CRA Irmãos Walker", Codigo_Ativo: "CRA025008NG", Devedor: "Irmãos Walker", Instrumento: "CRA", Indexador: "CDI+", Cupom: 5.00, Segmento: "Produtor", Vencimento: "2031-11-28", Duration: 2.7, Rating: "A-", Mes: "2026-08", Valor: 34614593.48, Pct_PL: 3.39, LTV: 64 },
      { Fundo: "VGIA11", Ativo: "CRA Cooxupé 2027", Codigo_Ativo: "CRA024007K9", Devedor: "Cooxupé", Instrumento: "CRA", Indexador: "CDI+", Cupom: 0.90, Segmento: "Cooperativa", Vencimento: "2027-07-16", Duration: 1.9, Rating: "AA+", Mes: "2026-08", Valor: 10338919.24, Pct_PL: 1.01, LTV: 52 },
      { Fundo: "SNAG11", Ativo: "CRA Boa Safra Pulverizado", Codigo_Ativo: "CRA02500BS1", Devedor: "Boa Safra", Instrumento: "CRA", Indexador: "CDI+", Cupom: 3.00, Segmento: "Sementes", Vencimento: "2042-07-15", Duration: 5.82, Rating: "AA-", Mes: "2026-09", Valor: 308249310, Pct_PL: 34.53, LTV: 65 },
      { Fundo: "SNAG11", Ativo: "CRA BRF 2030", Codigo_Ativo: "CRA020002H1", Devedor: "BRF", Instrumento: "CRA", Indexador: "IPCA+", Cupom: 12.65, Segmento: "Proteína Animal", Vencimento: "2030-07-15", Duration: 2.53, Rating: "AA+", Mes: "2026-09", Valor: 6873790, Pct_PL: 0.77, LTV: 50 },
      { Fundo: "RZAG11", Ativo: "CRA KPS Agropecuária", Codigo_Ativo: "CRA0210041H", Devedor: "KPS Agropecuária", Instrumento: "CRA", Indexador: "CDI+", Cupom: 4.50, Segmento: "Produtor", Vencimento: "2031-11-15", Duration: 3.4, Rating: "A", Mes: "2026-09", Valor: 89150000, Pct_PL: 13.7, LTV: 63 },
      { Fundo: "RZAG11", Ativo: "CRA Grupo Uniggel", Codigo_Ativo: "CRA02300N5D", Devedor: "Grupo Uniggel", Instrumento: "CRA", Indexador: "CDI+", Cupom: 4.15, Segmento: "Distribuidora", Vencimento: "2026-03-20", Duration: 0.0, Rating: "D", Mes: "2026-09", Valor: 42750000, Pct_PL: 6.6, LTV: 75 },
      { Fundo: "AZQA11", Ativo: "CRA Expocaccer", Codigo_Ativo: "CRA025007K9", Devedor: "Expocaccer", Instrumento: "CRA", Indexador: "CDI+", Cupom: 3.00, Segmento: "Cooperativa", Vencimento: "2030-11-22", Duration: 2.5, Rating: "A-", Mes: "2026-09", Valor: 38160000, Pct_PL: 7.09, LTV: 57 },
      { Fundo: "AZQA11", Ativo: "CRA Cooxupé 2027", Codigo_Ativo: "CRA024007K9", Devedor: "Cooxupé", Instrumento: "CRA", Indexador: "CDI+", Cupom: 0.90, Segmento: "Cooperativa", Vencimento: "2027-07-16", Duration: 1.9, Rating: "AA+", Mes: "2026-09", Valor: 11000000, Pct_PL: 2.05, LTV: 52 },
      { Fundo: "VCRA11", Ativo: "CRA BB Fuels", Codigo_Ativo: "CRA0220033C", Devedor: "BB Fuels", Instrumento: "CRA", Indexador: "CDI+", Cupom: 6.50, Segmento: "Sucroenergético", Vencimento: "2028-11-10", Duration: 1.9, Rating: "A-", Mes: "2026-09", Valor: 59800000, Pct_PL: 12.91, LTV: 67 },
      { Fundo: "VCRA11", Ativo: "CRA BRF 2030", Codigo_Ativo: "CRA020002H1", Devedor: "BRF", Instrumento: "CRA", Indexador: "IPCA+", Cupom: 11.64, Segmento: "Proteína Animal", Vencimento: "2030-07-15", Duration: 2.5, Rating: "AA+", Mes: "2026-09", Valor: 9900000, Pct_PL: 2.14, LTV: 50 }
    ],
    docs: {
      CRA: [
        {
          Codigo_IF: "CRA0220040H",
          Nome_Ativo: "CRA Languiru Série Única",
          Securitizadora: "Opea Securitizadora",
          Devedor: "Languiru",
          Grupo_Economico: "Cooperativa Languiru Ltda.",
          Numero_Emissao: "14",
          Serie: "1",
          Classe: "Sênior",
          Indexador: "CDI+",
          Taxa_aa: 0.0675,
          Data_Emissao: "2022-05-10",
          Data_Vencimento: "2026-05-08",
          Situacao: "Vencido e não pago — execução de garantias em curso",
          Fonte_Situacao: "Relatório de Gestão VGIA11 (ago/2026)",
          Valor_Total_RS: 120000000,
          Quantidade: 120000,
          Valor_Unitario_RS: 1000,
          Tipo_Lastro: "CPR Financeira",
          Produto: "Soja / Proteína Animal",
          Sacas_60kg: 450000,
          Agente_Fiduciario: "Oliveira Trust DTVM",
          Coordenador_Lider: "BTG Pactual",
          Custodiante: "Oliveira Trust",
          Escriturador: "Oliveira Trust",
          Auditor: "EY"
        },
        {
          Codigo_IF: "CRA024007K9",
          Nome_Ativo: "CRA Cooxupé 2027",
          Securitizadora: "Eco Securitizadora",
          Devedor: "Cooxupé",
          Grupo_Economico: "Cooperativa Regional de Cafeicultores em Guaxupé",
          Numero_Emissao: "185",
          Serie: "1",
          Classe: "Sênior",
          Indexador: "CDI+",
          Taxa_aa: 0.012,
          Data_Emissao: "2024-07-16",
          Data_Vencimento: "2027-07-16",
          Situacao: "Adimplente",
          Fonte_Situacao: "Termo de Securitização / B3",
          Valor_Total_RS: 250000000,
          Quantidade: 250000,
          Valor_Unitario_RS: 1000,
          Tipo_Lastro: "CPR Financeira",
          Produto: "Café Arábica",
          Sacas_60kg: 800000,
          Agente_Fiduciario: "Oliveira Trust DTVM",
          Coordenador_Lider: "XP Investimentos",
          Custodiante: "Oliveira Trust",
          Escriturador: "Oliveira Trust",
          Auditor: "PwC"
        }
      ],
      Fluxo: [
        { Codigo_IF: "CRA024007K9", Parcela: 1, Data_Pagamento: "2025-07-16", Pct_Amortizacao: 0.30, Fonte: "Termo de Securitização" },
        { Codigo_IF: "CRA024007K9", Parcela: 2, Data_Pagamento: "2026-07-16", Pct_Amortizacao: 0.35, Fonte: "Termo de Securitização" },
        { Codigo_IF: "CRA024007K9", Parcela: 3, Data_Pagamento: "2027-07-16", Pct_Amortizacao: 1.00, Fonte: "Termo de Securitização" }
      ],
      Partes: [
        { Codigo_IF: "CRA024007K9", Papel: "Devedora", Nome: "Cooxupé", Tipo_Pessoa: "PJ", CPF_CNPJ: "20.032.353/0001-33", Municipio: "Guaxupé", UF: "MG" },
        { Codigo_IF: "CRA024007K9", Papel: "Avalista", Nome: "Carlos Alberto Paulino da Costa", Tipo_Pessoa: "PF", CPF_CNPJ: "123.456.789-00", Municipio: "Guaxupé", UF: "MG" }
      ],
      Garantias: [
        { Codigo_IF: "CRA024007K9", Tipo_Garantia: "Cessão Fiduciária", Descricao: "Recebíveis de contratos de exportação de café", Garantidores: "Cooxupé" }
      ],
      Imoveis: [
        { Codigo_IF: "CRA024007K9", Matricula: "48.912", Cartorio: "1º RI Guaxupé", Municipio_Comarca: "Guaxupé", UF: "MG", Lavoura: "S", Alienado_Fiduciariamente: "N" }
      ],
      Despesas: [
        { Codigo_IF: "CRA024007K9", Tipo: "Anual", Valor_RS: 85000 },
        { Codigo_IF: "CRA024007K9", Tipo: "Flat", Valor_RS: 320000 }
      ]
    }
  };

  let state = {
    data: structuredClone(DEFAULT_DATA),
    selectedFundos: new Set(DEFAULT_DATA.fundos.map(f => f.Fundo)),
    selectedIdxs: new Set(["CDI+", "IPCA+", "%CDI", "Pré"]),
    selectedInsts: new Set(["CRA", "CPR-F", "CRI", "Debênture", "Cotas de FIDC", "Cotas de Fiagro", "Nota comercial", "CDCA", "Outros"]),
    seg: "",
    busca: "",
    tab: "visao",
    idxRank: "CDI+",
    topN: 10,
    taxasIdx: "CDI+",
    dispGroup: "Fundo",
    selectedFundoDetalhe: "KNCA11",
    sort: { key: "Valor", dir: -1 }
  };

  const norm = s => (s || "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().replace(/[^a-z0-9]/g, "");
  const numBr = (v, dec = 0) => {
    if (v === null || v === undefined || Number.isNaN(Number(v))) return "—";
    return Number(v).toLocaleString("pt-BR", { minimumFractionDigits: dec, maximumFractionDigits: dec });
  };
  const brl = v => {
    if (v === null || v === undefined || Number.isNaN(Number(v))) return "—";
    const a = Math.abs(Number(v));
    if (a >= 1e9) return `R$ ${numBr(v / 1e9, 2)} bi`;
    if (a >= 1e6) return `R$ ${numBr(v / 1e6, 1)} mi`;
    if (a >= 1e3) return `R$ ${numBr(v / 1e3, 0)} mil`;
    return `R$ ${numBr(v, 0)}`;
  };
  const taxaTxt = (v, idx = "CDI+") => {
    if (v === null || v === undefined || Number.isNaN(Number(v))) return "—";
    if (idx === "CDI+") return `CDI + ${numBr(v, 2)}%`;
    if (idx === "IPCA+") return `IPCA + ${numBr(v, 2)}%`;
    if (idx === "%CDI") return `${numBr(v, 1)}% do CDI`;
    if (idx === "Pré") return `${numBr(v, 2)}% a.a.`;
    return `${numBr(v, 2)}%`;
  };
  const mascara = doc => {
    if (!doc) return "—";
    const m = String(doc).match(/^(\d{3})\.(\d{3})\.(\d{3})-(\d{2})$/);
    return m ? `***.${m[2]}.${m[3]}-**` : String(doc);
  };
  const dataBr = d => {
    if (!d) return "—";
    const p = String(d).slice(0, 10).split("-");
    return p.length === 3 ? `${p[2]}/${p[1]}/${p[0]}` : String(d);
  };

  function getFiltered() {
    const qn = norm(state.busca.trim());
    return state.data.carteira.filter(r => {
      if (!state.selectedFundos.has(r.Fundo)) return false;
      if (!state.selectedIdxs.has(r.Indexador)) return false;
      if (!state.selectedInsts.has(r.Instrumento)) return false;
      if (state.seg && r.Segmento !== state.seg) return false;
      if (qn) {
        const hit = norm(r.Ativo).includes(qn) || norm(r.Devedor).includes(qn) || norm(r.Codigo_Ativo).includes(qn);
        if (!hit) return false;
      }
      return true;
    });
  }

  function mediaPond(rows) {
    const valid = rows.filter(r => r.Cupom !== null && r.Cupom !== undefined && !Number.isNaN(Number(r.Cupom)) && Number(r.Valor) > 0);
    const den = valid.reduce((s, r) => s + Number(r.Valor), 0);
    if (!den) return null;
    return valid.reduce((s, r) => s + Number(r.Cupom) * Number(r.Valor), 0) / den;
  }

  function getOperacoes(rows) {
    const map = new Map();
    for (const r of rows) {
      const chave = (r.Codigo_Ativo && r.Codigo_Ativo.length > 3) ? r.Codigo_Ativo.toUpperCase() : norm(r.Ativo);
      if (!map.has(chave)) map.set(chave, []);
      map.get(chave).push(r);
    }
    const out = [];
    for (const [chave, grp] of map.entries()) {
      const vol = grp.reduce((s, r) => s + Number(r.Valor), 0);
      const idx = grp[0].Indexador;
      const taxa = mediaPond(grp);
      const fundos = [...new Set(grp.map(r => r.Fundo))].sort();
      const taxasIdx = grp.filter(r => r.Indexador === idx && r.Cupom != null).map(r => Number(r.Cupom));
      const bps = taxasIdx.length > 1 ? (Math.max(...taxasIdx) - Math.min(...taxasIdx)) * 100 : null;
      out.push({
        chave,
        ativo: grp[0].Ativo,
        devedor: grp[0].Devedor,
        codigo: grp[0].Codigo_Ativo || "—",
        instrumento: grp[0].Instrumento,
        indexador: idx,
        taxa,
        bps,
        volume: vol,
        nFundos: fundos.length,
        fundos: fundos.join(", "),
        rows: grp
      });
    }
    return out;
  }

  function initFilters() {
    const allFundos = [...new Set(state.data.carteira.map(r => r.Fundo))].sort();
    state.selectedFundos = new Set(allFundos);
    const fBox = document.getElementById("f-fundos");
    fBox.innerHTML = allFundos.map(f => `<label><input type="checkbox" value="${f}" checked /> ${f}</label>`).join("");
    fBox.onchange = e => {
      if (e.target.type !== "checkbox") return;
      e.target.checked ? state.selectedFundos.add(e.target.value) : state.selectedFundos.delete(e.target.value);
      renderAll();
    };

    const allIdxs = [...new Set(state.data.carteira.map(r => r.Indexador))];
    state.selectedIdxs = new Set(allIdxs);
    const iBox = document.getElementById("f-idxs");
    iBox.innerHTML = allIdxs.map(i => `<label><input type="checkbox" value="${i}" checked /> ${i}</label>`).join("");
    iBox.onchange = e => {
      if (e.target.type !== "checkbox") return;
      e.target.checked ? state.selectedIdxs.add(e.target.value) : state.selectedIdxs.delete(e.target.value);
      renderAll();
    };

    const allInsts = [...new Set(state.data.carteira.map(r => r.Instrumento))];
    state.selectedInsts = new Set(allInsts);
    const insBox = document.getElementById("f-insts");
    insBox.innerHTML = allInsts.map(i => `<label><input type="checkbox" value="${i}" checked /> ${i}</label>`).join("");
    insBox.onchange = e => {
      if (e.target.type !== "checkbox") return;
      e.target.checked ? state.selectedInsts.add(e.target.value) : state.selectedInsts.delete(e.target.value);
      renderAll();
    };

    const segs = [...new Set(state.data.carteira.map(r => r.Segmento).filter(Boolean))].sort();
    const selSeg = document.getElementById("f-seg");
    selSeg.innerHTML = `<option value="">Todos os segmentos</option>` + segs.map(s => `<option value="${s}">${s}</option>`).join("");
    selSeg.onchange = () => { state.seg = selSeg.value; renderAll(); };

    const inpBusca = document.getElementById("f-busca");
    inpBusca.oninput = () => { state.busca = inpBusca.value; renderAll(); };
  }

  function renderAll() {
    const rows = getFiltered();
    const total = rows.reduce((s, r) => s + Number(r.Valor), 0);
    document.getElementById("cnt-carteira").textContent = rows.length;
    document.getElementById("capa-meta").textContent = `${state.data.fundos.length} fundos e ${state.data.carteira.length} ativos na base carregada`;

    // Alerta de eventos de crédito a partir da aba CRA
    const vencidos = (state.data.docs.CRA || []).filter(c => /vencido/i.test(c.Situacao || ""));
    const alertaEl = document.getElementById("alerta-credito");
    if (vencidos.length) {
      const links = vencidos.map(c => `<a data-cra="${c.Codigo_IF}">${c.Nome_Ativo || c.Codigo_IF} (${c.Devedor})</a>`).join("; ");
      alertaEl.style.display = "flex";
      alertaEl.innerHTML = `<div><b>Evento de crédito:</b> ${links} consta(m) como vencido(s) nos documentos da emissão.</div>`;
      alertaEl.querySelectorAll("a[data-cra]").forEach(a => { a.onclick = () => abrirFichaCRA(a.dataset.cra); });
    } else {
      alertaEl.style.display = "none";
    }

    // KPIs
    const cdi = rows.filter(r => r.Indexador === "CDI+");
    const ipca = rows.filter(r => r.Indexador === "IPCA+");
    const devMap = new Map();
    for (const r of rows) devMap.set(r.Devedor, (devMap.get(r.Devedor) || 0) + Number(r.Valor));
    const devsSorted = [...devMap.entries()].sort((a, b) => b[1] - a[1]);
    const top10 = total ? devsSorted.slice(0, 10).reduce((s, x) => s + x[1], 0) / total * 100 : 0;
    const maiorDev = devsSorted[0] ? `${devsSorted[0][0]} (${numBr(devsSorted[0][1] / total * 100, 1)}%)` : "—";

    const fundoDevedores = new Map();
    for (const r of rows) {
      if (!fundoDevedores.has(r.Devedor)) fundoDevedores.set(r.Devedor, new Set());
      fundoDevedores.get(r.Devedor).add(r.Fundo);
    }
    const nCruz = [...fundoDevedores.values()].filter(s => s.size > 1).length;

    document.getElementById("kpis").innerHTML = [
      ["Volume em carteira", brl(total), `${new Set(rows.map(r => r.Fundo)).size} fundo(s)`],
      ["Ativos", String(rows.length), `${devsSorted.length} devedores`],
      ["Taxa média CDI+", taxaTxt(mediaPond(cdi), "CDI+"), `${cdi.length} ativos`],
      ["Taxa média IPCA+", taxaTxt(mediaPond(ipca), "IPCA+"), `${ipca.length} ativos`],
      ["10 maiores devedores", `${numBr(top10, 1)}%`, `Líder: ${maiorDev}`],
      ["Devedores cruzados", String(nCruz), "em mais de um fundo"]
    ].map(([l, v, n]) => `<div class="kpi"><div class="l">${l}</div><div class="v">${v}</div><div class="n">${n}</div></div>`).join("");

    document.getElementById("lead").textContent =
      `Os ${new Set(rows.map(r => r.Fundo)).size} fundo(s) filtrados somam ${brl(total)} em ${rows.length} posições de ${devsSorted.length} devedores. ` +
      (cdi.length ? `Em CDI+, a taxa média ponderada é ${taxaTxt(mediaPond(cdi), "CDI+")}. ` : "") +
      `${nCruz} devedor(es) aparecem em mais de um fundo.`;

    renderVisao(rows, total);
    renderTaxas(rows);
    renderConcentracao(rows, total, devsSorted, top10);
    renderFundos(rows, total);
    renderPesquisa(rows);
    renderCarteiraCompleta(rows, total);
  }

  function svgBarH(containerId, items, colorFn) {
    const el = document.getElementById(containerId);
    if (!items.length) { el.innerHTML = `<div class="note">Sem dados para o filtro atual.</div>`; return; }
    const maxVal = Math.max(...items.map(i => i.value), 1);
    const rowH = 34;
    const h = items.length * rowH + 16;
    const labelW = 140;
    const rightW = 150;
    const barMaxW = 360;
    const svgW = labelW + barMaxW + rightW;

    const rowsSvg = items.map((it, idx) => {
      const y = idx * rowH + 8;
      const w = Math.max(2, (it.value / maxVal) * barMaxW);
      const fill = colorFn(it, idx);
      return `
        <text x="0" y="${y + 18}" font-size="12.5" font-weight="600" fill="#16181b">${it.label}</text>
        <rect x="${labelW}" y="${y + 5}" width="${w}" height="20" rx="3" fill="${fill}" />
        <text x="${labelW + w + 8}" y="${y + 19}" font-size="12" fill="#4a5057">${it.tag}</text>
      `;
    }).join("");

    el.innerHTML = `<svg viewBox="0 0 ${svgW} ${h}" style="width:100%; height:auto; display:block;">${rowsSvg}</svg>`;
  }

  function renderVisao(rows, total) {
    const byFundo = new Map();
    for (const r of rows) byFundo.set(r.Fundo, (byFundo.get(r.Fundo) || 0) + Number(r.Valor));
    const fSorted = [...byFundo.entries()].sort((a, b) => b[1] - a[1]);
    const cores = ["#1f4e8c", "#c2410c", "#16181b", "#6b8cc2", "#3f6e5a", "#7d5ba6"];
    svgBarH(
      "chart-vol-fundo",
      fSorted.map(([f, v]) => ({
        label: f,
        value: v,
        tag: `R$ ${numBr(v / 1e6, 1)} mi (${numBr(total ? v / total * 100 : 0, 0)}%)`
      })),
      (_, idx) => cores[idx % cores.length]
    );

    const byInst = new Map();
    for (const r of rows) byInst.set(r.Instrumento, (byInst.get(r.Instrumento) || 0) + Number(r.Valor));
    const iSorted = [...byInst.entries()].sort((a, b) => b[1] - a[1]);
    svgBarH(
      "chart-comp-inst",
      iSorted.map(([ins, v]) => ({
        label: ins,
        value: v,
        tag: `R$ ${numBr(v / 1e6, 1)} mi (${numBr(total ? v / total * 100 : 0, 1)}%)`
      })),
      () => "#16181b"
    );

    const ops = getOperacoes(rows);
    const topVol = [...ops].sort((a, b) => b.volume - a.volume).slice(0, state.topN);
    document.getElementById("tbl-top-vol").innerHTML = `
      <table>
        <thead><tr><th>#</th><th>Operação</th><th>Código</th><th>Fundos</th><th>Indexador</th><th class="num">Taxa méd.</th><th class="num">Volume (R$ mil)</th><th class="num">% Total</th></tr></thead>
        <tbody>
          ${topVol.map((o, i) => `
            <tr class="clickable" data-cod="${o.codigo}">
              <td>${i + 1}</td>
              <td><b>${o.ativo}</b></td>
              <td>${o.codigo}</td>
              <td>${o.fundos}</td>
              <td><span class="bdg">${o.indexador}</span></td>
              <td class="num">${taxaTxt(o.taxa, o.indexador)}</td>
              <td class="num">${numBr(o.volume / 1e3, 0)}</td>
              <td class="num">${numBr(total ? o.volume / total * 100 : 0, 2)}%</td>
            </tr>
          `).join("")}
        </tbody>
      </table>
    `;

    // Pills de indexador para ranking de taxas
    const idxsDisp = [...new Set(ops.map(o => o.indexador))];
    if (!idxsDisp.includes(state.idxRank) && idxsDisp.length) state.idxRank = idxsDisp[0];
    const pillsEl = document.getElementById("idx-rank-pills");
    pillsEl.innerHTML = idxsDisp.map(ix =>
      `<button class="btn ${state.idxRank === ix ? "primary" : ""}" data-ix="${ix}">${ix}</button>`
    ).join("");
    pillsEl.querySelectorAll("button").forEach(b => {
      b.onclick = () => { state.idxRank = b.dataset.ix; renderVisao(rows, total); };
    });

    const baseIdx = ops.filter(o => o.indexador === state.idxRank && o.taxa !== null);
    const maiores = [...baseIdx].sort((a, b) => b.taxa - a.taxa).slice(0, state.topN);
    const menores = [...baseIdx].sort((a, b) => a.taxa - b.taxa).slice(0, state.topN);

    document.getElementById("lbl-maior-taxa").textContent = `Maiores taxas em ${state.idxRank}`;
    document.getElementById("lbl-menor-taxa").textContent = `Menores taxas em ${state.idxRank}`;

    const renderMiniRank = (lista) => `
      <table>
        <thead><tr><th>#</th><th>Operação</th><th>Fundo(s)</th><th class="num">Taxa</th><th class="num">R$ mil</th></tr></thead>
        <tbody>
          ${lista.map((o, i) => `
            <tr class="clickable" data-cod="${o.codigo}">
              <td>${i + 1}</td>
              <td><b>${o.ativo}</b></td>
              <td>${o.fundos}</td>
              <td class="num"><b>${taxaTxt(o.taxa, o.indexador)}</b></td>
              <td class="num">${numBr(o.volume / 1e3, 0)}</td>
            </tr>
          `).join("")}
        </tbody>
      </table>
    `;
    document.getElementById("tbl-maior-taxa").innerHTML = renderMiniRank(maiores);
    document.getElementById("tbl-menor-taxa").innerHTML = renderMiniRank(menores);

    document.querySelectorAll("#tab-visao tr.clickable[data-cod]").forEach(tr => {
      tr.onclick = () => abrirFichaCRA(tr.dataset.cod);
    });

    // Scatter SVG Volume x Taxa
    const scEl = document.getElementById("chart-scatter-ops");
    if (!baseIdx.length) {
      scEl.innerHTML = `<div class="note">Sem operações com taxa para ${state.idxRank}.</div>`;
    } else {
      const taxasSorted = [...baseIdx].map(o => o.taxa).sort((a, b) => a - b);
      const med = taxasSorted[Math.floor(taxasSorted.length / 2)];
      const minX = Math.min(...taxasSorted) * 0.9;
      const maxX = Math.max(...taxasSorted) * 1.1 || 1;
      const maxY = Math.max(...baseIdx.map(o => o.volume / 1e6), 1);
      const W = 820, H = 300, padL = 60, padB = 38, padT = 18, padR = 24;
      const xPos = x => padL + ((x - minX) / (maxX - minX || 1)) * (W - padL - padR);
      const yPos = y => H - padB - (y / maxY) * (H - padT - padB);
      const medX = xPos(med);

      const dots = baseIdx.map(o => {
        const cx = xPos(o.taxa);
        const cy = yPos(o.volume / 1e6);
        const r = Math.max(5, Math.min(18, Math.sqrt(o.volume / 1e6) * 1.6));
        return `<g>
          <circle cx="${cx}" cy="${cy}" r="${r}" fill="#1f4e8c" fill-opacity="0.65" stroke="#ffffff" stroke-width="1" />
          <text x="${cx}" y="${cy - r - 3}" font-size="10.5" text-anchor="middle" fill="#16181b">${o.devedor}</text>
        </g>`;
      }).join("");

      scEl.innerHTML = `
        <svg viewBox="0 0 ${W} ${H}" style="width:100%; height:auto; display:block;">
          <line x1="${padL}" y1="${H - padB}" x2="${W - padR}" y2="${H - padB}" stroke="#d5d9df" />
          <line x1="${padL}" y1="${padT}" x2="${padL}" y2="${H - padB}" stroke="#d5d9df" />
          <line x1="${medX}" y1="${padT}" x2="${medX}" y2="${H - padB}" stroke="#6a6f76" stroke-dasharray="4 4" />
          <text x="${medX + 5}" y="${padT + 12}" font-size="11" fill="#6a6f76">Mediana: ${numBr(med, 2)}%</text>
          <text x="${padL - 8}" y="${padT + 10}" font-size="11" text-anchor="end" fill="#6a6f76">R$ ${numBr(maxY, 0)} mi</text>
          <text x="${W / 2}" y="${H - 8}" font-size="11.5" text-anchor="middle" fill="#6a6f76">Taxa (${state.idxRank})</text>
          ${dots}
        </svg>
      `;
    }
  }

  function renderTaxas(rows) {
    const idxs = [...new Set(rows.filter(r => r.Cupom != null).map(r => r.Indexador))];
    if (!idxs.includes(state.taxasIdx) && idxs.length) state.taxasIdx = idxs[0];
    const pills = document.getElementById("taxas-idx-pills");
    pills.innerHTML = idxs.map(ix => `<button class="btn ${state.taxasIdx === ix ? "primary" : ""}" data-tx="${ix}">${ix}</button>`).join("");
    pills.querySelectorAll("button").forEach(b => { b.onclick = () => { state.taxasIdx = b.dataset.tx; renderTaxas(rows); }; });

    const d = rows.filter(r => r.Indexador === state.taxasIdx && r.Cupom != null);
    const byF = new Map();
    for (const r of d) {
      if (!byF.has(r.Fundo)) byF.set(r.Fundo, []);
      byF.get(r.Fundo).push(r);
    }
    svgBarH(
      "chart-strip-fundos",
      [...byF.entries()].map(([f, arr]) => ({
        label: f,
        value: mediaPond(arr) || 0,
        tag: `Média pond.: ${taxaTxt(mediaPond(arr), state.taxasIdx)} (${arr.length} ativos)`
      })).sort((a, b) => b.value - a.value),
      () => "#1f4e8c"
    );

    // Faixas de 0,5 p.p.
    const bins = new Map();
    for (const r of d) {
      const lo = Math.floor(Number(r.Cupom) * 2) / 2;
      const key = `${numBr(lo, 1)}% a ${numBr(lo + 0.5, 1)}%`;
      bins.set(key, (bins.get(key) || 0) + Number(r.Valor));
    }
    svgBarH(
      "chart-hist-faixas",
      [...bins.entries()].map(([faixa, vol]) => ({
        label: faixa,
        value: vol,
        tag: `R$ ${numBr(vol / 1e6, 1)} mi`
      })),
      () => "#c2410c"
    );

    const grupos = ["Fundo", "Instrumento", "Segmento"];
    const gPills = document.getElementById("disp-group-pills");
    gPills.innerHTML = grupos.map(g => `<button class="btn ${state.dispGroup === g ? "primary" : ""}" data-grp="${g}">${g}</button>`).join("");
    gPills.querySelectorAll("button").forEach(b => { b.onclick = () => { state.dispGroup = b.dataset.grp; renderTaxas(rows); }; });

    const grpMap = new Map();
    for (const r of d) {
      const k = r[state.dispGroup] || "—";
      if (!grpMap.has(k)) grpMap.set(k, []);
      grpMap.get(k).push(r);
    }
    const dispRows = [...grpMap.entries()].map(([k, arr]) => {
      const tx = arr.map(a => Number(a.Cupom)).sort((a, b) => a - b);
      return {
        grupo: k,
        qtd: arr.length,
        vol: arr.reduce((s, a) => s + Number(a.Valor), 0),
        min: tx[0],
        medPond: mediaPond(arr),
        mediana: tx[Math.floor(tx.length / 2)],
        max: tx[tx.length - 1]
      };
    }).sort((a, b) => b.vol - a.vol);

    document.getElementById("tbl-dispersao").innerHTML = `
      <table>
        <thead><tr><th>${state.dispGroup}</th><th class="num">Ativos</th><th class="num">Volume (R$ mil)</th><th class="num">Mínimo</th><th class="num">Média pond.</th><th class="num">Mediana</th><th class="num">Máximo</th></tr></thead>
        <tbody>
          ${dispRows.map(r => `
            <tr>
              <td><b>${r.grupo}</b></td>
              <td class="num">${r.qtd}</td>
              <td class="num">${numBr(r.vol / 1e3, 0)}</td>
              <td class="num">${numBr(r.min, 2)}%</td>
              <td class="num"><b>${numBr(r.medPond, 2)}%</b></td>
              <td class="num">${numBr(r.mediana, 2)}%</td>
              <td class="num">${numBr(r.max, 2)}%</td>
            </tr>
          `).join("")}
        </tbody>
      </table>
    `;
  }

  function renderConcentracao(rows, total, devsSorted, top10) {
    svgBarH(
      "chart-top-devedores",
      devsSorted.slice(0, 12).map(([dev, vol]) => ({
        label: dev,
        value: vol,
        tag: `R$ ${numBr(vol / 1e6, 1)} mi (${numBr(total ? vol / total * 100 : 0, 1)}%)`
      })),
      () => "#16181b"
    );

    let acc = 0;
    const curva = devsSorted.slice(0, 15).map(([dev, vol], idx) => {
      acc += vol;
      return {
        label: `${idx + 1}º ${dev}`,
        value: total ? acc / total * 100 : 0,
        tag: `${numBr(total ? acc / total * 100 : 0, 1)}% acumulado`
      };
    });
    svgBarH("chart-curva-conc", curva, () => "#1f4e8c");

    // Devedores cruzados entre fundos
    const byDev = new Map();
    for (const r of rows) {
      if (!byDev.has(r.Devedor)) byDev.set(r.Devedor, []);
      byDev.get(r.Devedor).push(r);
    }
    const cruz = [...byDev.entries()]
      .filter(([, arr]) => new Set(arr.map(a => a.Fundo)).size > 1)
      .map(([dev, arr]) => {
        const fundos = [...new Set(arr.map(a => a.Fundo))].sort();
        const cods = [...new Set(arr.map(a => a.Codigo_Ativo).filter(Boolean))];
        const vol = arr.reduce((s, a) => s + Number(a.Valor), 0);
        const cdiTx = arr.filter(a => a.Indexador === "CDI+" && a.Cupom != null).map(a => Number(a.Cupom));
        const minTx = cdiTx.length ? Math.min(...cdiTx) : null;
        const maxTx = cdiTx.length ? Math.max(...cdiTx) : null;
        const bps = cdiTx.length > 1 ? (maxTx - minTx) * 100 : null;
        return { dev, cods: cods.join(", "), fundos: fundos.join(", "), vol, minTx, maxTx, bps };
      })
      .sort((a, b) => b.vol - a.vol);

    document.getElementById("tbl-cruzados").innerHTML = `
      <table>
        <thead><tr><th>Devedor</th><th>Códigos IF</th><th>Fundos</th><th class="num">Volume (R$ mil)</th><th class="num">Mín CDI+</th><th class="num">Máx CDI+</th><th class="num">Spread (bps)</th></tr></thead>
        <tbody>
          ${cruz.map(c => {
            const cls = c.bps == null ? "" : (c.bps >= 200 ? "hi" : (c.bps >= 50 ? "md" : "lo"));
            return `
              <tr>
                <td><a class="link-inline" data-dev="${c.dev}">${c.dev}</a></td>
                <td>${c.cods || "—"}</td>
                <td>${c.fundos}</td>
                <td class="num">${numBr(c.vol / 1e3, 0)}</td>
                <td class="num">${c.minTx != null ? `${numBr(c.minTx, 2)}%` : "—"}</td>
                <td class="num">${c.maxTx != null ? `${numBr(c.maxTx, 2)}%` : "—"}</td>
                <td class="num">${c.bps != null ? `<span class="bdg ${cls}">${numBr(c.bps, 0)} bps</span>` : "—"}</td>
              </tr>
            `;
          }).join("")}
        </tbody>
      </table>
    `;
    document.querySelectorAll("#tbl-cruzados a[data-dev]").forEach(a => {
      a.onclick = () => abrirFichaDevedor(a.dataset.dev);
    });
  }

  function renderFundos(rows, total) {
    const fInfoMap = new Map(state.data.fundos.map(f => [f.Fundo, f]));
    const byF = new Map();
    for (const r of rows) {
      if (!byF.has(r.Fundo)) byF.set(r.Fundo, []);
      byF.get(r.Fundo).push(r);
    }
    const resumo = [...byF.entries()].map(([f, arr]) => {
      const info = fInfoMap.get(f) || {};
      const vol = arr.reduce((s, a) => s + Number(a.Valor), 0);
      const cdi = arr.filter(a => a.Indexador === "CDI+");
      const devMap = new Map();
      for (const a of arr) devMap.set(a.Devedor, (devMap.get(a.Devedor) || 0) + Number(a.Valor));
      const devs = [...devMap.entries()].sort((a, b) => b[1] - a[1]);
      const hhiVal = devs.reduce((s, [, v]) => s + Math.pow(v / vol, 2), 0) * 10000;
      return {
        fundo: f,
        gestora: info.Gestora || arr[0].Gestora || "—",
        base: info.Base || arr[0].Mes || "—",
        pl: info.PL || null,
        vol,
        pctVol: total ? vol / total * 100 : 0,
        pctPl: info.PL ? vol / info.PL * 100 : null,
        nAtivos: arr.length,
        nDevs: devs.length,
        taxaMed: mediaPond(cdi),
        top5: devs.slice(0, 5).reduce((s, x) => s + x[1], 0) / vol * 100,
        hhi: hhiVal
      };
    }).sort((a, b) => b.vol - a.vol);

    const plSum = resumo.reduce((s, r) => s + (r.pl || 0), 0);
    document.getElementById("kpis-fundos").innerHTML = [
      ["Volume filtrado", brl(total), `${resumo.length} fundos`],
      ["PL somado", plSum ? brl(plSum) : "—", "aba Fundos"],
      ["Alocação crédito / PL", plSum ? `${numBr(total / plSum * 100, 1)}%` : "—", "média agregada"],
      ["Maior carteira", resumo[0] ? resumo[0].fundo : "—", resumo[0] ? brl(resumo[0].vol) : "—"],
      ["Gestoras", String(new Set(resumo.map(r => r.gestora)).size), "na seleção"],
      ["HHI médio", resumo.length ? numBr(resumo.reduce((s, r) => s + r.hhi, 0) / resumo.length, 0) : "—", "concentração por devedor"]
    ].map(([l, v, n]) => `<div class="kpi"><div class="l">${l}</div><div class="v">${v}</div><div class="n">${n}</div></div>`).join("");

    document.getElementById("tbl-fundos").innerHTML = `
      <table>
        <thead><tr><th>Fundo</th><th>Gestora</th><th>Data-base</th><th class="num">PL (R$ mil)</th><th class="num">Carteira (R$ mil)</th><th class="num">% PL</th><th class="num">Ativos</th><th class="num">Taxa CDI+</th><th class="num">Top 5 Dev.</th><th class="num">HHI</th></tr></thead>
        <tbody>
          ${resumo.map(r => `
            <tr class="clickable" data-fundo="${r.fundo}">
              <td><b>${r.fundo}</b></td>
              <td>${r.gestora}</td>
              <td>${r.base}</td>
              <td class="num">${r.pl ? numBr(r.pl / 1e3, 0) : "—"}</td>
              <td class="num">${numBr(r.vol / 1e3, 0)}</td>
              <td class="num">${r.pctPl != null ? `${numBr(r.pctPl, 1)}%` : "—"}</td>
              <td class="num">${r.nAtivos}</td>
              <td class="num">${taxaTxt(r.taxaMed, "CDI+")}</td>
              <td class="num">${numBr(r.top5, 1)}%</td>
              <td class="num">${numBr(r.hhi, 0)}</td>
            </tr>
          `).join("")}
        </tbody>
      </table>
    `;
    document.querySelectorAll("#tbl-fundos tr.clickable[data-fundo]").forEach(tr => {
      tr.onclick = () => { state.selectedFundoDetalhe = tr.dataset.fundo; renderDetalheFundo(rows); };
    });
    renderDetalheFundo(rows);
  }

  function renderDetalheFundo(rows) {
    const f = state.selectedFundoDetalhe;
    const subRows = rows.filter(r => r.Fundo === f).sort((a, b) => Number(b.Valor) - Number(a.Valor));
    const box = document.getElementById("detalhe-fundo-box");
    if (!subRows.length) { box.innerHTML = ""; return; }
    const totF = subRows.reduce((s, r) => s + Number(r.Valor), 0);
    box.innerHTML = `
      <div class="card">
        <div class="fig-title">Carteira detalhada — ${f}</div>
        <div class="fig-sub">${subRows.length} ativos · ${brl(totF)} em carteira. Clique em um ativo para abrir a ficha.</div>
        <div class="tbl-wrap">
          <table>
            <thead><tr><th>Ativo</th><th>Código</th><th>Devedor</th><th>Instrumento</th><th>Taxa</th><th class="num">Valor (R$ mil)</th><th class="num">% Carteira</th></tr></thead>
            <tbody>
              ${subRows.map(r => `
                <tr class="clickable" data-cod="${r.Codigo_Ativo}">
                  <td><b>${r.Ativo}</b></td>
                  <td>${r.Codigo_Ativo || "—"}</td>
                  <td>${r.Devedor}</td>
                  <td>${r.Instrumento}</td>
                  <td>${taxaTxt(r.Cupom, r.Indexador)}</td>
                  <td class="num">${numBr(r.Valor / 1e3, 0)}</td>
                  <td class="num">${numBr(totF ? r.Valor / totF * 100 : 0, 2)}%</td>
                </tr>
              `).join("")}
            </tbody>
          </table>
        </div>
      </div>
    `;
    box.querySelectorAll("tr.clickable[data-cod]").forEach(tr => {
      tr.onclick = () => abrirFichaCRA(tr.dataset.cod);
    });
  }

  function renderPesquisa(rows) {
    const ops = getOperacoes(rows);
    const sug = [...new Set(ops.filter(o => o.nFundos > 1).sort((a, b) => b.volume - a.volume).map(o => o.devedor))].slice(0, 6);
    const sugEl = document.getElementById("pesquisa-sugestoes");
    sugEl.innerHTML = `<span style="font-size:12px; color:var(--muted); align-self:center;">Atalhos:</span>` +
      sug.map(s => `<button class="btn" data-sug="${s}">${s}</button>`).join("");
    sugEl.querySelectorAll("button").forEach(b => {
      b.onclick = () => {
        document.getElementById("f-busca").value = b.dataset.sug;
        state.busca = b.dataset.sug;
        renderAll();
      };
    });

    const resEl = document.getElementById("pesquisa-resultados");
    if (!ops.length) {
      resEl.innerHTML = `<div class="note">Nenhuma operação encontrada para o filtro atual.</div>`;
      return;
    }
    resEl.innerHTML = ops.slice(0, 20).map(o => {
      const bdgBps = o.bps != null
        ? `<span class="bdg ${o.bps >= 200 ? "hi" : (o.bps >= 50 ? "md" : "lo")}">${numBr(o.bps, 0)} bps entre fundos</span>`
        : "";
      return `
        <article class="op-card">
          <div class="op-head">
            <div>
              <div class="op-sub">${o.codigo} · Devedor: <a class="link-inline" data-dev="${o.devedor}">${o.devedor}</a></div>
              <div class="op-title">${o.ativo}</div>
              <div class="badges">
                <span class="bdg">${o.instrumento}</span>
                <span class="bdg">${o.indexador}</span>
                <span class="bdg">${o.nFundos} fundo(s)</span>
                <span class="bdg">${taxaTxt(o.taxa, o.indexador)} média</span>
                ${bdgBps}
              </div>
            </div>
            <div style="display:flex; gap:8px;">
              <button class="btn" data-cra="${o.codigo}">Ficha da operação ›</button>
              <button class="btn" data-dev="${o.devedor}">Ficha do devedor ›</button>
            </div>
          </div>
          <div class="tbl-wrap">
            <table>
              <thead><tr><th>Fundo</th><th>Gestora</th><th>Taxa</th><th>Vencimento</th><th class="num">Valor (R$ mil)</th><th class="num">% PL</th></tr></thead>
              <tbody>
                ${o.rows.map(r => `
                  <tr>
                    <td><b>${r.Fundo}</b></td>
                    <td>${r.Gestora || "—"}</td>
                    <td>${taxaTxt(r.Cupom, r.Indexador)}</td>
                    <td>${dataBr(r.Vencimento)}</td>
                    <td class="num">${numBr(r.Valor / 1e3, 0)}</td>
                    <td class="num">${r.Pct_PL != null ? `${numBr(r.Pct_PL, 2)}%` : "—"}</td>
                  </tr>
                `).join("")}
              </tbody>
            </table>
          </div>
        </article>
      `;
    }).join("");

    resEl.querySelectorAll("[data-cra]").forEach(el => { el.onclick = () => abrirFichaCRA(el.dataset.cra); });
    resEl.querySelectorAll("[data-dev]").forEach(el => { el.onclick = () => abrirFichaDevedor(el.dataset.dev); });
  }

  function renderCarteiraCompleta(rows, total) {
    const el = document.getElementById("tbl-carteira-completa");
    const sorted = [...rows].sort((a, b) => {
      const k = state.sort.key;
      const va = a[k] ?? "";
      const vb = b[k] ?? "";
      if (typeof va === "number" && typeof vb === "number") return (va - vb) * state.sort.dir;
      return String(va).localeCompare(String(vb), "pt-BR") * state.sort.dir;
    });
    const cols = [
      ["Fundo", "Fundo", false],
      ["Ativo", "Ativo", false],
      ["Codigo_Ativo", "Código IF", false],
      ["Devedor", "Devedor", false],
      ["Instrumento", "Instrumento", false],
      ["Indexador", "Index.", false],
      ["Cupom", "Taxa", true],
      ["Vencimento", "Vencimento", false],
      ["Duration", "Duration", true],
      ["Rating", "Rating", false],
      ["Valor", "Valor (R$ mil)", true],
      ["Pct_PL", "% PL", true]
    ];
    el.innerHTML = `
      <table>
        <thead>
          <tr>
            ${cols.map(([k, lbl, num]) => `<th class="${num ? "num" : ""}" data-sort="${k}">${lbl} ${state.sort.key === k ? (state.sort.dir > 0 ? "↑" : "↓") : ""}</th>`).join("")}
          </tr>
        </thead>
        <tbody>
          ${sorted.map(r => `
            <tr class="clickable" data-cod="${r.Codigo_Ativo}">
              <td><b>${r.Fundo}</b></td>
              <td>${r.Ativo}</td>
              <td>${r.Codigo_Ativo || "—"}</td>
              <td>${r.Devedor}</td>
              <td>${r.Instrumento}</td>
              <td><span class="bdg">${r.Indexador}</span></td>
              <td class="num">${taxaTxt(r.Cupom, r.Indexador)}</td>
              <td>${dataBr(r.Vencimento)}</td>
              <td class="num">${r.Duration != null ? numBr(r.Duration, 2) : "—"}</td>
              <td>${r.Rating || "—"}</td>
              <td class="num">${numBr(r.Valor / 1e3, 0)}</td>
              <td class="num">${r.Pct_PL != null ? `${numBr(r.Pct_PL, 2)}%` : "—"}</td>
            </tr>
          `).join("")}
        </tbody>
      </table>
    `;
    el.querySelectorAll("th[data-sort]").forEach(th => {
      th.onclick = () => {
        const k = th.dataset.sort;
        if (state.sort.key === k) state.sort.dir *= -1;
        else { state.sort.key = k; state.sort.dir = -1; }
        renderCarteiraCompleta(rows, total);
      };
    });
    el.querySelectorAll("tr.clickable[data-cod]").forEach(tr => {
      tr.onclick = () => abrirFichaCRA(tr.dataset.cod);
    });
  }

  // Fichas em camadas (CRA e Devedor)
  const backdrop = document.getElementById("drawer-backdrop");
  document.getElementById("btn-fechar-drawer").onclick = () => backdrop.classList.remove("open");
  backdrop.onclick = e => { if (e.target === backdrop) backdrop.classList.remove("open"); };

  function abrirFichaCRA(cod) {
    const pos = state.data.carteira.filter(r => r.Codigo_Ativo === cod);
    const cra = (state.data.docs.CRA || []).find(c => c.Codigo_IF === cod);
    if (!pos.length && !cra) return;

    const nome = (cra && cra.Nome_Ativo) || (pos[0] && pos[0].Ativo) || cod;
    document.getElementById("drawer-kick").textContent = `Ficha da Operação · ${cod}`;
    document.getElementById("drawer-title").textContent = nome;
    document.getElementById("drawer-sub").textContent = cra
      ? `${cra.Securitizadora || "—"} · Devedor: ${cra.Devedor || "—"} (${cra.Grupo_Economico || "—"})`
      : `${pos.length} posição(ões) em ${new Set(pos.map(p => p.Fundo)).size} fundo(s)`;

    let html = "";
    if (cra) {
      if (/vencido/i.test(cra.Situacao || "")) {
        html += `<div class="alerta"><b>${cra.Situacao}.</b> Vencimento: ${dataBr(cra.Data_Vencimento)} · Fonte: ${cra.Fonte_Situacao || "—"}</div>`;
      }
      html += `<div class="campos">` + [
        ["Securitizadora", cra.Securitizadora],
        ["Emissão / Série", `${cra.Numero_Emissao || "—"} / ${cra.Serie || "—"}`],
        ["Classe", cra.Classe],
        ["Valor da emissão", brl(cra.Valor_Total_RS)],
        ["Remuneração emissão", cra.Taxa_aa != null ? taxaTxt(cra.Taxa_aa * 100, cra.Indexador) : "—"],
        ["Emissão / Vencimento", `${dataBr(cra.Data_Emissao)} → ${dataBr(cra.Data_Vencimento)}`],
        ["Tipo de lastro", cra.Tipo_Lastro],
        ["Produto / Volume físico", cra.Produto ? `${cra.Produto} (${numBr(cra.Sacas_60kg, 0)} sc)` : "—"],
        ["Agente fiduciário", cra.Agente_Fiduciario],
        ["Coordenador líder", cra.Coordenador_Lider],
        ["Custodiante / Escriturador", `${cra.Custodiante || "—"} / ${cra.Escriturador || "—"}`],
        ["Auditor", cra.Auditor]
      ].map(([l, v]) => `<div class="campo"><div class="l">${l}</div><div class="v">${v || "—"}</div></div>`).join("") + `</div>`;
    }

    if (pos.length) {
      html += `<div class="fig-title" style="margin-top:12px;">Posições nos fundos</div><div class="tbl-wrap"><table>
        <thead><tr><th>Fundo</th><th>Taxa</th><th class="num">Valor (R$ mil)</th><th class="num">% PL</th><th class="num">LTV</th></tr></thead>
        <tbody>${pos.map(p => `<tr>
          <td><b>${p.Fundo}</b></td>
          <td>${taxaTxt(p.Cupom, p.Indexador)}</td>
          <td class="num">${numBr(p.Valor / 1e3, 0)}</td>
          <td class="num">${p.Pct_PL != null ? `${numBr(p.Pct_PL, 2)}%` : "—"}</td>
          <td class="num">${p.LTV != null ? `${numBr(p.LTV, 0)}%` : "—"}</td>
        </tr>`).join("")}</tbody>
      </table></div>`;
    }

    const partes = (state.data.docs.Partes || []).filter(p => p.Codigo_IF === cod);
    if (partes.length) {
      html += `<div class="fig-title" style="margin-top:18px;">Partes envolvidas</div><div class="tbl-wrap"><table>
        <thead><tr><th>Papel</th><th>Nome</th><th>Tipo</th><th>CPF/CNPJ</th><th>Local</th></tr></thead>
        <tbody>${partes.map(p => `<tr>
          <td>${p.Papel}</td>
          <td><b>${p.Nome}</b></td>
          <td>${p.Tipo_Pessoa || "—"}</td>
          <td>${mascara(p.CPF_CNPJ)}</td>
          <td>${p.Municipio ? `${p.Municipio}/${p.UF}` : "—"}</td>
        </tr>`).join("")}</tbody>
      </table></div>`;
    }

    const garantias = (state.data.docs.Garantias || []).filter(g => g.Codigo_IF === cod);
    const imoveis = (state.data.docs.Imoveis || []).filter(im => im.Codigo_IF === cod);
    if (garantias.length || imoveis.length) {
      html += `<div class="fig-title" style="margin-top:18px;">Garantias e imóveis</div>`;
      if (garantias.length) {
        html += `<div class="tbl-wrap"><table><thead><tr><th>Tipo</th><th>Descrição</th><th>Garantidores</th></tr></thead><tbody>` +
          garantias.map(g => `<tr><td><b>${g.Tipo_Garantia}</b></td><td>${g.Descricao}</td><td>${g.Garantidores}</td></tr>`).join("") +
          `</tbody></table></div>`;
      }
      if (imoveis.length) {
        html += `<div class="tbl-wrap" style="margin-top:10px;"><table><thead><tr><th>Matrícula</th><th>Cartório</th><th>Comarca</th><th>Lavoura</th><th>AF</th></tr></thead><tbody>` +
          imoveis.map(im => `<tr><td>${im.Matricula}</td><td>${im.Cartorio}</td><td>${im.Municipio_Comarca}/${im.UF}</td><td>${im.Lavoura}</td><td>${im.Alienado_Fiduciariamente}</td></tr>`).join("") +
          `</tbody></table></div>`;
      }
    }

    const despesas = (state.data.docs.Despesas || []).filter(d => d.Codigo_IF === cod);
    if (despesas.length) {
      const anual = despesas.filter(d => d.Tipo === "Anual").reduce((s, d) => s + Number(d.Valor_RS || 0), 0);
      const flat = despesas.filter(d => d.Tipo === "Flat").reduce((s, d) => s + Number(d.Valor_RS || 0), 0);
      html += `<p class="note" style="margin-top:14px;"><b>Custo da estrutura:</b> ${brl(anual)}/ano e ${brl(flat)} flat na emissão.</p>`;
    }

    document.getElementById("drawer-body").innerHTML = html;
    backdrop.classList.add("open");
  }

  function abrirFichaDevedor(dev) {
    const ops = state.data.carteira.filter(r => r.Devedor === dev);
    if (!ops.length) return;
    document.getElementById("drawer-kick").textContent = "Ficha do Devedor";
    document.getElementById("drawer-title").textContent = dev;
    document.getElementById("drawer-sub").textContent = `${ops.length} posição(ões) em ${new Set(ops.map(o => o.Fundo)).size} fundo(s) · Total: ${brl(ops.reduce((s, o) => s + Number(o.Valor), 0))}`;

    document.getElementById("drawer-body").innerHTML = `
      <div class="fig-title">Exposição por fundo</div>
      <div class="tbl-wrap">
        <table>
          <thead><tr><th>Fundo</th><th>Ativo</th><th>Código</th><th>Taxa</th><th>Vencimento</th><th class="num">Valor (R$ mil)</th></tr></thead>
          <tbody>
            ${ops.map(o => `<tr class="clickable" data-cod="${o.Codigo_Ativo}">
              <td><b>${o.Fundo}</b></td>
              <td>${o.Ativo}</td>
              <td>${o.Codigo_Ativo || "—"}</td>
              <td>${taxaTxt(o.Cupom, o.Indexador)}</td>
              <td>${dataBr(o.Vencimento)}</td>
              <td class="num">${numBr(o.Valor / 1e3, 0)}</td>
            </tr>`).join("")}
          </tbody>
        </table>
      </div>
    `;
    document.querySelectorAll("#drawer-body tr.clickable[data-cod]").forEach(tr => {
      tr.onclick = () => abrirFichaCRA(tr.dataset.cod);
    });
    backdrop.classList.add("open");
  }

  // Navegação por abas
  document.querySelectorAll(".tab").forEach(btn => {
    btn.onclick = () => {
      document.querySelectorAll(".tab").forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      state.tab = btn.dataset.tab;
      ["visao", "taxas", "concentracao", "fundos", "pesquisa", "carteira"].forEach(t => {
        document.getElementById(`tab-${t}`).style.display = (t === state.tab) ? "block" : "none";
      });
    };
  });

  // Exportação CSV pt-BR
  document.getElementById("btn-export-csv").onclick = () => {
    const rows = getFiltered();
    if (!rows.length) return;
    const headers = Object.keys(rows[0]);
    const lines = [
      headers.join(";"),
      ...rows.map(r => headers.map(h => {
        const val = r[h] == null ? "" : String(r[h]).replace(/\./g, ",").replace(/;/g, ",");
        return `"${val}"`;
      }).join(";"))
    ];
    const blob = new Blob(["\uFEFF" + lines.join("\n")], { type: "text/csv;charset=utf-8;" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "carteiras_filtradas_teraag.csv";
    a.click();
  };

  // Modal de importação JSON
  const impBackdrop = document.getElementById("import-backdrop");
  document.getElementById("btn-abrir-import").onclick = () => {
    document.getElementById("json-text").value = JSON.stringify(state.data, null, 2);
    impBackdrop.classList.add("open");
  };
  document.getElementById("btn-fechar-import").onclick = () => impBackdrop.classList.remove("open");
  document.getElementById("btn-restaurar-sample").onclick = () => {
    state.data = structuredClone(DEFAULT_DATA);
    initFilters();
    renderAll();
    impBackdrop.classList.remove("open");
  };
  document.getElementById("btn-aplicar-json").onclick = () => {
    try {
      const parsed = JSON.parse(document.getElementById("json-text").value);
      if (!Array.isArray(parsed.carteira)) throw new Error("Campo 'carteira' obrigatório.");
      state.data = {
        fundos: Array.isArray(parsed.fundos) ? parsed.fundos : [],
        carteira: parsed.carteira,
        docs: parsed.docs || { CRA: [], Fluxo: [], Partes: [], Garantias: [], Imoveis: [], Despesas: [] }
      };
      initFilters();
      renderAll();
      impBackdrop.classList.remove("open");
    } catch (err) {
      alert("JSON inválido: " + err.message);
    }
  };
  document.getElementById("file-json").onchange = e => {
    const file = e.target.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = ev => { document.getElementById("json-text").value = ev.target.result; };
    reader.readAsText(file);
  };

  initFilters();
  renderAll();
})();
</script>
</body>
</html>
