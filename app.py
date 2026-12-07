from flask import Flask, request, jsonify

app = Flask(__name__)

ultimo_dado = {"status": "aguardando_notebook"}

@app.route('/atualizar', methods=['POST'])
def atualizar():
    global ultimo_dado
    dados = request.get_json(silent=True)
    if dados:
        ultimo_dado = dados
        return jsonify({"mensagem": "Recebido com sucesso"}), 200
    return jsonify({"erro": "JSON invalido"}), 400

@app.route('/dados')
def dados():
    return jsonify(ultimo_dado)

@app.route('/')
def index():
    return r"""
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>UNIPOWER - Sistema de monitoramento de baterias</title>
    <style>
        :root {
            --bg-body: #0b0f12; --bg-card: #13191e; --border: #222b33;
            --text-main: #f1f5f9; --text-muted: #8b98a5;
            --green: #10b981; --yellow: #f59e0b; --red: #ef4444;
        }
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body { font-family: 'Segoe UI', system-ui, sans-serif; background: var(--bg-body); color: var(--text-main); padding: 20px; }
        .topbar { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 15px; margin-bottom: 20px; }
        .brand h1 { font-size: 1.35rem; font-weight: 800; color: #fff; }
        .brand p { font-size: 0.8rem; color: var(--text-muted); }
        .top-actions { display: flex; align-items: center; gap: 12px; font-size: 0.85rem; }
        .dot-live { display: flex; align-items: center; gap: 6px; color: var(--text-muted); }
        .dot { width: 8px; height: 8px; border-radius: 50%; background: #555; }
        .dot.active { background: var(--green); box-shadow: 0 0 8px var(--green); }
        .btn-pill { padding: 6px 14px; border-radius: 6px; border: 1px solid var(--border); background: var(--bg-card); color: var(--text-main); font-weight: 600; cursor: pointer; }
        .btn-pill.connected { background: rgba(16, 185, 129, 0.15); border-color: var(--green); color: var(--green); }
        .btn-pill.disconnected { background: rgba(239, 68, 68, 0.15); border-color: var(--red); color: var(--red); }
        .tabs { display: flex; gap: 24px; border-bottom: 1px solid var(--border); margin-bottom: 24px; }
        .tab { padding: 10px 4px; color: var(--text-muted); cursor: pointer; font-weight: 600; font-size: 0.9rem; border-bottom: 2px solid transparent; }
        .tab.active { color: #fff; border-bottom-color: var(--green); }
        .section-header { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: flex-end; margin-bottom: 18px; gap: 10px; }
        .section-header h2 { font-size: 1.25rem; font-weight: 700; }
        .section-header p, .last-update { font-size: 0.82rem; color: var(--text-muted); }
        .grid-top { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 16px; margin-bottom: 16px; }
        .grid-mid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 16px; margin-bottom: 16px; }
        .card { background: var(--bg-card); border: 1px solid var(--border); border-radius: 12px; padding: 20px; display: flex; flex-direction: column; justify-content: space-between; }
        .card-title { font-size: 0.85rem; color: var(--text-muted); }
        .card-delta { font-size: 0.78rem; color: var(--text-muted); text-align: center; margin-top: 10px; }
        .card-delta.left { text-align: left; }
        .bat-wrapper { display: flex; align-items: center; justify-content: center; gap: 22px; margin: 20px 0; }
        .bat-body { width: 150px; height: 70px; border: 2px solid #475569; border-radius: 10px; padding: 5px; position: relative; display: flex; align-items: center; }
        .bat-body::after { content: ''; position: absolute; right: -8px; width: 6px; height: 24px; background: #475569; border-radius: 0 4px 4px 0; }
        .bat-fill { height: 100%; width: 0%; background: var(--yellow); border-radius: 6px; transition: width 0.5s, background 0.5s; }
        .bat-pct { font-size: 2rem; font-weight: 800; }
        .soh-wrapper { display: flex; justify-content: center; align-items: center; margin: 12px 0; position: relative; }
        .soh-text { position: absolute; font-size: 1.5rem; font-weight: 800; }
        .big-num { font-size: 1.85rem; font-weight: 800; margin-top: 14px; }
        .chart-box { background: var(--bg-card); border: 1px solid var(--border); border-radius: 12px; padding: 20px; }
        .chart-top { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 12px; margin-bottom: 12px; }
        .metric-btns { display: flex; flex-wrap: wrap; gap: 6px; background: var(--bg-body); padding: 4px; border-radius: 8px; border: 1px solid var(--border); }
        .m-btn { padding: 6px 12px; border: none; background: transparent; color: var(--text-muted); font-size: 0.82rem; font-weight: 600; border-radius: 6px; cursor: pointer; }
        .m-btn.active { background: var(--bg-card); color: #fff; border: 1px solid var(--border); }
        canvas { width: 100%; height: 220px; display: block; margin-top: 10px; }
        .view-section { display: none; }
        .view-section.active { display: block; }
        table { width: 100%; border-collapse: collapse; font-size: 0.85rem; margin-top: 10px; }
        th, td { padding: 10px; text-align: left; border-bottom: 1px solid var(--border); }
        th { color: var(--text-muted); }
    </style>
</head>
<body>
    <div class="topbar">
        <div class="brand"><h1>UNIPOWER</h1><p>Sistema de monitoramento de baterias</p></div>
        <div class="top-actions">
            <div class="dot-live"><span class="dot" id="dotLive"></span><span id="txtLive">Aguardando</span></div>
            <span class="btn-pill" id="btnStatus">Conectando...</span>
            <button class="btn-pill" onclick="toggleFull()">Tela cheia</button>
        </div>
    </div>

    <div class="tabs">
        <div class="tab active" onclick="mudarAba('geral', this)">Visão geral</div>
        <div class="tab" onclick="mudarAba('historico', this)">Histórico</div>
        <div class="tab" onclick="mudarAba('diagnostico', this)">Diagnóstico</div>
    </div>

    <div id="aba-geral" class="view-section active">
        <div class="section-header">
            <div><h2>Visão geral</h2><p>Medições da bateria em tempo real</p></div>
            <div class="last-update" id="txtUltima">Última leitura: --:--:--</div>
        </div>

        <div class="grid-top">
            <div class="card">
                <div class="card-title">Estado de carga · SOC</div>
                <div class="bat-wrapper">
                    <div class="bat-body"><div class="bat-fill" id="batFill"></div></div>
                    <div class="bat-pct" id="valSoc">-- %</div>
                </div>
                <div class="card-delta" id="deltaSoc">Δ 0.0 p.p. · anterior</div>
            </div>

            <div class="card">
                <div class="card-title">Estado de saúde · SOH</div>
                <div class="soh-wrapper">
                    <svg width="110" height="110">
                        <circle cx="55" cy="55" r="46" stroke="#222b33" stroke-width="9" fill="none"/>
                        <circle id="sohRing" cx="55" cy="55" r="46" stroke="#10b981" stroke-width="9" fill="none" stroke-dasharray="289" stroke-dashoffset="289" stroke-linecap="round" transform="rotate(-90 55 55)" style="transition: stroke-dashoffset 0.5s;"/>
                    </svg>
                    <div class="soh-text" id="valSoh">-- %</div>
                </div>
                <div class="card-delta" id="deltaSoh">Δ 0.0 p.p. · anterior</div>
            </div>
        </div>

        <div class="grid-mid">
            <div class="card"><div class="card-title" style="color: #60a5fa;">⚡ Tensão</div><div class="big-num" id="valTensao">-- V</div><div class="card-delta left" id="deltaTensao">Δ 0.00 V · anterior</div></div>
            <div class="card"><div class="card-title" style="color: #fbbf24;">〰 Corrente</div><div class="big-num" id="valCorrente">-- A</div><div class="card-delta left" id="deltaCorrente">Δ 0.0 A · anterior</div></div>
            <div class="card"><div class="card-title" style="color: #f87171;">🌡 Temperatura</div><div class="big-num" id="valTemp">-- °C</div><div class="card-delta left" id="deltaTemp">Δ 0.0 °C · anterior</div></div>
            <div class="card"><div class="card-title" style="color: #a78bfa;">📈 Potência (V × I)</div><div class="big-num" id="valPot">-- W</div><div class="card-delta left" id="deltaPot">Δ 0.0 W · anterior</div></div>
        </div>

        <div class="chart-box">
            <div class="chart-top">
                <div>
                    <div style="font-weight: 700;">Monitoramento em tempo real</div>
                    <div style="font-size: 1.5rem; font-weight: 800; color: #38bdf8; margin-top: 4px;" id="chartBigVal">--</div>
                </div>
                <div class="metric-btns">
                    <button class="m-btn active" onclick="selecionarMetrica('tensao', this)">Tensão</button>
                    <button class="m-btn" onclick="selecionarMetrica('corrente', this)">Corrente</button>
                    <button class="m-btn" onclick="selecionarMetrica('soc', this)">SOC</button>
                    <button class="m-btn" onclick="selecionarMetrica('temp', this)">Temperatura</button>
                    <button class="m-btn" onclick="selecionarMetrica('pot', this)">Potência</button>
                </div>
            </div>
            <canvas id="mainChart" width="1000" height="220"></canvas>
        </div>
    </div>

    <div id="aba-historico" class="view-section">
        <div class="section-header">
            <div><h2>Histórico de leituras</h2><p>Últimos registros recebidos nesta sessão</p></div>
            <button class="btn-pill" onclick="baixarCSV()">Exportar CSV</button>
        </div>
        <div class="card">
            <table><thead><tr><th>Hora</th><th>SOC</th><th>SOH</th><th>Tensão</th><th>Corrente</th><th>Potência</th><th>Temp</th></tr></thead><tbody id="tabelaHist"></tbody></table>
        </div>
    </div>

    <div id="aba-diagnostico" class="view-section">
        <div class="section-header"><div><h2>Diagnóstico BMS</h2><p>Limites operacionais e registradores</p></div></div>
        <div class="grid-mid">
            <div class="card"><div class="card-title">Limite Tensão Carga</div><div class="big-num" id="diagLimV">-- V</div></div>
            <div class="card"><div class="card-title">Limite Corrente Carga</div><div class="big-num" id="diagLimCA">-- A</div></div>
            <div class="card"><div class="card-title">Limite Corrente Descarga</div><div class="big-num" id="diagLimDA">-- A</div></div>
            <div class="card"><div class="card-title">Flags / Proteções / Alarmes</div><div class="big-num" style="font-size: 1.2rem;" id="diagFlags">0 | 0 / 0 | 0 / 0</div></div>
        </div>
    </div>
    <script>
        let anterior = null, metricaAtual = 'tensao', ultimaAtualizacaoTs = 0;
        const historico = [];

        function toggleFull() {
            if (!document.fullscreenElement) document.documentElement.requestFullscreen();
            else document.exitFullscreen();
        }

        function mudarAba(nome, el) {
            document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
            document.querySelectorAll('.view-section').forEach(s => s.classList.remove('active'));
            el.classList.add('active');
            document.getElementById('aba-' + nome).classList.add('active');
            if (nome === 'geral') desenharGrafico();
        }

        function selecionarMetrica(m, btn) {
            metricaAtual = m;
            document.querySelectorAll('.m-btn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            desenharGrafico();
        }

        function formatDelta(atual, ant, dec, unit) {
            if (ant === null) return `Δ ${(0).toFixed(dec)} ${unit} · anterior`;
            const diff = atual - ant;
            return `Δ ${diff > 0 ? '+' : ''}${diff.toFixed(dec)} ${unit} · anterior`;
        }

        function desenharGrafico() {
            const canvas = document.getElementById('mainChart');
            const ctx = canvas.getContext('2d');
            const w = canvas.width, h = canvas.height, pad = 35;
            ctx.clearRect(0, 0, w, h);

            const cfg = {
                tensao: { key: 'tensao', cor: '#38bdf8', unit: 'V', dec: 2 },
                corrente: { key: 'corrente', cor: '#fbbf24', unit: 'A', dec: 1 },
                soc: { key: 'soc', cor: '#10b981', unit: '%', dec: 0 },
                temp: { key: 'temperatura', cor: '#f87171', unit: '°C', dec: 1 },
                pot: { key: 'potencia', cor: '#a78bfa', unit: 'W', dec: 1 }
            }[metricaAtual];

            const bigEl = document.getElementById('chartBigVal');
            bigEl.style.color = cfg.cor;
            if (historico.length > 0) bigEl.innerText = `${historico[historico.length - 1][cfg.key].toFixed(cfg.dec)} ${cfg.unit}`;
            if (historico.length < 2) return;

            const vals = historico.map(item => item[cfg.key]);
            let min = Math.min(...vals), max = Math.max(...vals);
            if (min === max) { min -= 1; max += 1; }
            const margin = (max - min) * 0.15;
            min -= margin; max += margin;

            ctx.strokeStyle = '#1e293b'; ctx.fillStyle = '#64748b'; ctx.font = '12px sans-serif';
            for (let i = 0; i <= 4; i++) {
                const y = pad + (i * (h - 2 * pad) / 4);
                const val = max - (i * (max - min) / 4);
                ctx.beginPath(); ctx.moveTo(pad + 15, y); ctx.lineTo(w - 10, y); ctx.stroke();
                ctx.fillText(val.toFixed(cfg.dec), 5, y + 4);
            }

            ctx.strokeStyle = cfg.cor; ctx.lineWidth = 3; ctx.beginPath();
            const stepX = (w - pad - 25) / 59;
            vals.forEach((v, idx) => {
                const x = pad + 15 + idx * stepX;
                const y = h - pad - ((v - min) / (max - min)) * (h - 2 * pad);
                if (idx === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
            });
            ctx.stroke();
        }

        function baixarCSV() {
            let csv = "Hora,SOC(%),SOH(%),Tensao(V),Corrente(A),Potencia(W),Temperatura(C)\n";
            historico.forEach(r => csv += `${r.hora},${r.soc},${r.soh},${r.tensao},${r.corrente},${r.potencia.toFixed(1)},${r.temperatura}\n`);
            const a = document.createElement('a');
            a.href = URL.createObjectURL(new Blob([csv], { type: 'text/csv' }));
            a.download = 'unipower_bateria.csv'; a.click();
        }

        setInterval(() => {
            if (ultimaAtualizacaoTs > 0) {
                const seg = Math.floor((Date.now() - ultimaAtualizacaoTs) / 1000);
                document.getElementById('txtUltima').innerText = `Última leitura: ${new Date(ultimaAtualizacaoTs).toLocaleTimeString('pt-BR')} · há ${seg} s`;
            }
        }, 1000);

        setInterval(() => {
            fetch('/dados').then(r => r.json()).then(d => {
                const btn = document.getElementById('btnStatus'), dot = document.getElementById('dotLive'), txt = document.getElementById('txtLive');
                if (d.status === 'ok') {
                    btn.innerText = 'Conectado'; btn.className = 'btn-pill connected';
                    dot.className = 'dot active'; txt.innerText = 'Recebendo dados';
                    const pot = d.tensao * d.corrente;
                    ultimaAtualizacaoTs = Date.now();

                    document.getElementById('valSoc').innerText = `${d.soc} %`;
                    const fill = document.getElementById('batFill');
                    fill.style.width = `${Math.min(100, Math.max(0, d.soc))}%`;
                    fill.style.background = d.soc <= 20 ? '#ef4444' : (d.soc <= 40 ? '#f59e0b' : '#10b981');
                    document.getElementById('deltaSoc').innerText = formatDelta(d.soc, anterior ? anterior.soc : null, 1, 'p.p.');

                    document.getElementById('valSoh').innerText = `${d.soh} %`;
                    document.getElementById('sohRing').style.strokeDashoffset = 289 - (289 * Math.min(100, Math.max(0, d.soh)) / 100);
                    document.getElementById('deltaSoh').innerText = formatDelta(d.soh, anterior ? anterior.soh : null, 1, 'p.p.');

                    document.getElementById('valTensao').innerText = `${d.tensao.toFixed(2)} V`;
                    document.getElementById('deltaTensao').innerText = formatDelta(d.tensao, anterior ? anterior.tensao : null, 2, 'V');
                    document.getElementById('valCorrente').innerText = `${d.corrente.toFixed(1)} A`;
                    document.getElementById('deltaCorrente').innerText = formatDelta(d.corrente, anterior ? anterior.corrente : null, 1, 'A');
                    document.getElementById('valTemp').innerText = `${d.temperatura.toFixed(1)} °C`;
                    document.getElementById('deltaTemp').innerText = formatDelta(d.temperatura, anterior ? anterior.temperatura : null, 1, '°C');
                    document.getElementById('valPot').innerText = `${pot.toFixed(1)} W`;
                    document.getElementById('deltaPot').innerText = formatDelta(pot, anterior ? anterior.pot : null, 1, 'W');

                    document.getElementById('diagLimV').innerText = `${d.limiteCargaV.toFixed(1)} V`;
                    document.getElementById('diagLimCA').innerText = `${d.limiteCargaA.toFixed(1)} A`;
                    document.getElementById('diagLimDA').innerText = `${d.limiteDescargaA.toFixed(1)} A`;
                    document.getElementById('diagFlags').innerText = `${d.flags} | ${d.prot1}/${d.prot2} | ${d.alm1}/${d.alm2}`;

                    anterior = { soc: d.soc, soh: d.soh, tensao: d.tensao, corrente: d.corrente, temperatura: d.temperatura, pot: pot };
                    historico.push({ hora: new Date().toLocaleTimeString('pt-BR'), soc: d.soc, soh: d.soh, tensao: d.tensao, corrente: d.corrente, temperatura: d.temperatura, potencia: pot });
                    if (historico.length > 60) historico.shift();

                    document.getElementById('tabelaHist').innerHTML = historico.slice().reverse().slice(0, 15).map(r =>
                        `<tr><td>${r.hora}</td><td>${r.soc}%</td><td>${r.soh}%</td><td>${r.tensao.toFixed(2)}V</td><td>${r.corrente.toFixed(1)}A</td><td>${r.potencia.toFixed(1)}W</td><td>${r.temperatura.toFixed(1)}°C</td></tr>`
                    ).join('');
                    desenharGrafico();
                } else {
                    btn.innerText = d.status || 'Desconectado'; btn.className = 'btn-pill disconnected';
                    dot.className = 'dot'; txt.innerText = 'Sem sinal ativo';
                }
            });
        }, 2000);
    </script>
</body>
</html>
"""

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)
