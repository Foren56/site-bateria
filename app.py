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
    <title>Unipower Dashboard - Monitoramento Remoto</title>
    <style>
        :root {
            --bg-main: #0f172a;
            --bg-card: #1e293b;
            --text-main: #f8fafc;
            --text-muted: #94a3b8;
            --accent: #10b981;
            --border: #334155;
        }
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
            font-family: 'Segoe UI', system-ui, sans-serif;
            background-color: var(--bg-main);
            color: var(--text-main);
            padding: 20px;
            line-height: 1.5;
        }
        .container { max-width: 1200px; margin: 0 auto; }
        header {
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            align-items: center;
            padding-bottom: 20px;
            border-bottom: 1px solid var(--border);
            margin-bottom: 24px;
            gap: 15px;
        }
        h1 { font-size: 1.5rem; font-weight: 600; color: var(--accent); }
        .status-badge {
            padding: 6px 14px;
            border-radius: 999px;
            font-size: 0.875rem;
            font-weight: 600;
            background: #334155;
        }
        .status-ok { background: rgba(16, 185, 129, 0.2); color: #34d399; border: 1px solid #10b981; }
        .status-err { background: rgba(239, 68, 68, 0.2); color: #f87171; border: 1px solid #ef4444; }
        .grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
            gap: 16px;
            margin-bottom: 24px;
        }
        .card {
            background: var(--bg-card);
            border: 1px solid var(--border);
            border-radius: 12px;
            padding: 20px;
        }
        .card-label { font-size: 0.875rem; color: var(--text-muted); margin-bottom: 8px; }
        .card-value { font-size: 1.75rem; font-weight: 700; }
        .card-sub { font-size: 0.8rem; color: var(--text-muted); margin-top: 6px; }
        .charts-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
            gap: 20px;
        }
        .chart-card {
            background: var(--bg-card);
            border: 1px solid var(--border);
            border-radius: 12px;
            padding: 16px;
        }
        .chart-header {
            display: flex;
            justify-content: space-between;
            margin-bottom: 12px;
            font-weight: 600;
            font-size: 0.95rem;
        }
        canvas { width: 100%; height: 180px; background: #0f172a; border-radius: 8px; }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <div>
                <h1>Unipower Bateria — Telemetria</h1>
                <p style="color: var(--text-muted); font-size: 0.85rem;">Monitoramento Remoto via Nuvem</p>
            </div>
            <div id="statusBadge" class="status-badge">Conectando...</div>
        </header>

        <div class="grid">
            <div class="card">
                <div class="card-label">Estado de Carga (SOC)</div>
                <div class="card-value" id="valSoc">-- %</div>
                <div class="card-sub">Saúde (SOH): <span id="valSoh">-- %</span></div>
            </div>
            <div class="card">
                <div class="card-label">Tensão Total</div>
                <div class="card-value" id="valTensao">-- V</div>
                <div class="card-sub">Limite Carga: <span id="valLimV">-- V</span></div>
            </div>
            <div class="card">
                <div class="card-label">Corrente</div>
                <div class="card-value" id="valCorrente">-- A</div>
                <div class="card-sub" id="statusCorrente">Aguardando...</div>
            </div>
            <div class="card">
                <div class="card-label">Temperatura</div>
                <div class="card-value" id="valTemp">-- °C</div>
                <div class="card-sub">Flags/Alm: <span id="valFlags">0 / 0</span></div>
            </div>
            <div class="card">
                <div class="card-label">Corrente limite de carga / descarga</div>
                <div class="card-value" style="font-size: 1.35rem;" id="valLimA">-- A / -- A</div>
                <div class="card-sub">Proteções: <span id="valProt">0 / 0</span></div>
            </div>
        </div>
                <div class="charts-grid">
            <div class="chart-card">
                <div class="chart-header"><span style="color: #38bdf8;">Tensão (V)</span><span id="lblV">-- V</span></div>
                <canvas id="cTensao" width="500" height="180"></canvas>
            </div>
            <div class="chart-card">
                <div class="chart-header"><span style="color: #fbbf24;">Corrente (A)</span><span id="lblI">-- A</span></div>
                <canvas id="cCorrente" width="500" height="180"></canvas>
            </div>
            <div class="chart-card">
                <div class="chart-header"><span style="color: #34d399;">Carga - SOC (%)</span><span id="lblSoc">-- %</span></div>
                <canvas id="cSoc" width="500" height="180"></canvas>
            </div>
            <div class="chart-card">
                <div class="chart-header"><span style="color: #f87171;">Temperatura (°C)</span><span id="lblTemp">-- °C</span></div>
                <canvas id="cTemp" width="500" height="180"></canvas>
            </div>
        </div>
    </div>

    <script>
        const MAX_PTS = 60;
        const hist = { v: [], i: [], soc: [], t: [] };

        function drawChart(id, arr, color, minF = null, maxF = null) {
            const cvs = document.getElementById(id);
            const ctx = cvs.getContext('2d');
            const w = cvs.width, h = cvs.height, pad = 32;
            ctx.clearRect(0, 0, w, h);
            if (arr.length < 2) return;

            let min = minF !== null ? minF : Math.min(...arr);
            let max = maxF !== null ? maxF : Math.max(...arr);
            if (min === max) { min -= 1; max += 1; }
            const margin = (max - min) * 0.1;
            if (minF === null) min -= margin;
            if (maxF === null) max += margin;

            ctx.strokeStyle = '#1e293b';
            ctx.fillStyle = '#64748b';
            ctx.font = '11px sans-serif';
            for (let j = 0; j <= 4; j++) {
                const y = pad + (j * (h - 2 * pad) / 4);
                const val = max - (j * (max - min) / 4);
                ctx.beginPath();
                ctx.moveTo(pad + 8, y);
                ctx.lineTo(w - 10, y);
                ctx.stroke();
                ctx.fillText(val.toFixed(1), 4, y + 4);
            }

            ctx.strokeStyle = color;
            ctx.lineWidth = 2.5;
            ctx.beginPath();
            const stepX = (w - pad - 18) / (MAX_PTS - 1);
            arr.forEach((v, idx) => {
                const x = pad + 8 + idx * stepX;
                const y = h - pad - ((v - min) / (max - min)) * (h - 2 * pad);
                if (idx === 0) ctx.moveTo(x, y);
                else ctx.lineTo(x, y);
            });
            ctx.stroke();
        }

        setInterval(() => {
            fetch('/dados')
                .then(r => r.json())
                .then(d => {
                    const badge = document.getElementById('statusBadge');
                    badge.innerText = d.status || 'Erro';
                    badge.className = 'status-badge ' + (d.status === 'ok' ? 'status-ok' : 'status-err');

                    if (d.soc !== undefined && d.status === 'ok') {
                        document.getElementById('valSoc').innerText = d.soc + ' %';
                        document.getElementById('valSoh').innerText = d.soh + ' %';
                        document.getElementById('valTensao').innerText = d.tensao.toFixed(2) + ' V';
                        document.getElementById('valLimV').innerText = d.limiteCargaV.toFixed(1) + ' V';
                        document.getElementById('valCorrente').innerText = d.corrente.toFixed(1) + ' A';
                        document.getElementById('statusCorrente').innerText = d.corrente > 0 ? 'Carregando' : (d.corrente < 0 ? 'Descarregando' : 'Em repouso');
                        document.getElementById('valTemp').innerText = d.temperatura.toFixed(1) + ' °C';
                        document.getElementById('valFlags').innerText = (d.flags || 0) + ' / ' + (d.alm1 || 0);
                        document.getElementById('valLimA').innerText = d.limiteCargaA.toFixed(1) + ' A / ' + d.limiteDescargaA.toFixed(1) + ' A';
                        document.getElementById('valProt').innerText = (d.prot1 || 0) + ' / ' + (d.prot2 || 0);

                        document.getElementById('lblV').innerText = d.tensao.toFixed(2) + ' V';
                        document.getElementById('lblI').innerText = d.corrente.toFixed(1) + ' A';
                        document.getElementById('lblSoc').innerText = d.soc + ' %';
                        document.getElementById('lblTemp').innerText = d.temperatura.toFixed(1) + ' °C';

                        hist.v.push(d.tensao);
                        hist.i.push(d.corrente);
                        hist.soc.push(d.soc);
                        hist.t.push(d.temperatura);

                        if (hist.v.length > MAX_PTS) {
                            hist.v.shift(); hist.i.shift(); hist.soc.shift(); hist.t.shift();
                        }

                        drawChart('cTensao', hist.v, '#38bdf8');
                        drawChart('cCorrente', hist.i, '#fbbf24');
                        drawChart('cSoc', hist.soc, '#34d399', 0, 100);
                        drawChart('cTemp', hist.t, '#f87171');
                    }
                });
        }, 2000);
    </script>
</body>
</html>
"""

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)

