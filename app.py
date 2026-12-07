from flask import Flask, request, jsonify

app = Flask(__name__)

# Guarda o último dado enviado pelo notebook/mini PC
ultimo_dado = {"status": "aguardando_notebook"}

# Rota que recebe os dados do seu Notebook (via POST)
@app.route('/atualizar', methods=['POST'])
def atualizar():
    global ultimo_dado
    dados = request.get_json(silent=True)
    if dados:
        ultimo_dado = dados
        return jsonify({"mensagem": "Recebido com sucesso"}), 200
    return jsonify({"erro": "JSON invalido"}), 400

# Rota que o seu celular acessa para ler os dados
@app.route('/dados')
def dados():
    return jsonify(ultimo_dado)

# Página principal com os 4 gráficos (que abre no celular)
@app.route('/')
def index():
    return """
    <!DOCTYPE html>
    <html lang="pt-BR">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Monitoramento Bateria - Remoto</title>
        <style>
            body { font-family: 'Segoe UI', Arial, sans-serif; background: #121212; color: #e0e0e0; margin: 0; padding: 15px; }
            h1 { text-align: center; color: #4CAF50; font-size: 1.5em; margin-bottom: 5px; }
            .status-bar { text-align: center; margin-bottom: 20px; }
            .badge { padding: 5px 14px; border-radius: 12px; font-weight: bold; background: #333; }
            .ok { background: #1b5e20; color: #a5d6a7; }
            .erro { background: #b71c1c; color: #ffcdd2; }
            
            .grid-cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 10px; max-width: 1000px; margin: 0 auto 20px auto; }
            .card { background: #1e1e1e; padding: 12px; border-radius: 10px; text-align: center; border: 1px solid #333; }
            .card-titulo { font-size: 0.85em; color: #aaa; margin-bottom: 4px; }
            .card-valor { font-size: 1.5em; font-weight: bold; color: #fff; }
            
            .grid-graficos { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 15px; max-width: 1000px; margin: 0 auto; }
            .grafico-box { background: #1e1e1e; padding: 12px; border-radius: 10px; border: 1px solid #333; }
            .grafico-header { display: flex; justify-content: space-between; margin-bottom: 8px; font-weight: bold; }
            canvas { width: 100%; height: 180px; background: #181818; border-radius: 6px; }
        </style>
    </head>
    <body>
        <h1>Monitoramento Bateria</h1>
        <div class="status-bar">Status: <span id="status" class="badge">Conectando...</span></div>

        <div class="grid-cards">
            <div class="card"><div class="card-titulo">Carga (SOC)</div><div class="card-valor" id="soc">-- %</div></div>
            <div class="card"><div class="card-titulo">Saúde (SOH)</div><div class="card-valor" id="soh">-- %</div></div>
            <div class="card"><div class="card-titulo">Tensão</div><div class="card-valor" id="tensao">-- V</div></div>
            <div class="card"><div class="card-titulo">Corrente</div><div class="card-valor" id="corrente">-- A</div></div>
            <div class="card"><div class="card-titulo">Temperatura</div><div class="card-valor" id="temp">-- °C</div></div>
            <div class="card"><div class="card-titulo">Lim. Carga</div><div class="card-valor" id="limCarga" style="font-size: 1.1em;">-- V / -- A</div></div>
        </div>

        <div class="grid-graficos">
            <div class="grafico-box">
                <div class="grafico-header"><span style="color: #42a5f5;">Tensão (V)</span><span id="v-atual">-- V</span></div>
                <canvas id="chartTensao" width="500" height="200"></canvas>
            </div>
            <div class="grafico-box">
                <div class="grafico-header"><span style="color: #ffa726;">Corrente (A)</span><span id="i-atual">-- A</span></div>
                <canvas id="chartCorrente" width="500" height="200"></canvas>
            </div>
            <div class="grafico-box">
                <div class="grafico-header"><span style="color: #66bb6a;">Carga - SOC (%)</span><span id="soc-atual">-- %</span></div>
                <canvas id="chartSoc" width="500" height="200"></canvas>
            </div>
            <div class="grafico-box">
                <div class="grafico-header"><span style="color: #ef5350;">Temperatura (°C)</span><span id="t-atual">-- °C</span></div>
                <canvas id="chartTemp" width="500" height="200"></canvas>
            </div>
        </div>

        <script>
            const MAX_PONTOS = 60;
            const historico = { tensao: [], corrente: [], soc: [], temp: [] };

            function desenharGrafico(canvasId, dados, cor, minFixo = null, maxFixo = null) {
                const canvas = document.getElementById(canvasId);
                const ctx = canvas.getContext('2d');
                const w = canvas.width;
                const h = canvas.height;
                const pad = 30;

                ctx.clearRect(0, 0, w, h);
                if (dados.length < 2) return;

                let min = minFixo !== null ? minFixo : Math.min(...dados);
                let max = maxFixo !== null ? maxFixo : Math.max(...dados);
                if (min === max) { min -= 1; max += 1; }
                const margem = (max - min) * 0.1;
                if (minFixo === null) min -= margem;
                if (maxFixo === null) max += margem;

                ctx.strokeStyle = '#2c2c2c';
                ctx.fillStyle = '#888';
                ctx.font = '11px Arial';
                ctx.lineWidth = 1;

                for (let i = 0; i <= 4; i++) {
                    const y = pad + (i * (h - 2 * pad) / 4);
                    const val = max - (i * (max - min) / 4);
                    ctx.beginPath();
                    ctx.moveTo(pad + 10, y);
                    ctx.lineTo(w - 10, y);
                    ctx.stroke();
                    ctx.fillText(val.toFixed(1), 5, y + 4);
                }

                ctx.strokeStyle = cor;
                ctx.lineWidth = 2.5;
                ctx.beginPath();

                const passoX = (w - pad - 20) / (MAX_PONTOS - 1);
                dados.forEach((valor, index) => {
                    const x = pad + 10 + (index * passoX);
                    const y = h - pad - ((valor - min) / (max - min)) * (h - 2 * pad);
                    if (index === 0) ctx.moveTo(x, y);
                    else ctx.lineTo(x, y);
                });
                ctx.stroke();
            }

            // Busca os dados na nuvem a cada 2 segundos
            setInterval(() => {
                fetch('/dados')
                    .then(r => r.json())
                    .then(d => {
                        const badge = document.getElementById('status');
                        badge.innerText = d.status || "Erro";
                        badge.className = "badge " + (d.status === "ok" ? "ok" : "erro");

                        if (d.soc !== undefined && d.status === "ok") {
                            document.getElementById('soc').innerText = d.soc + " %";
                            document.getElementById('soh').innerText = d.soh + " %";
                            document.getElementById('tensao').innerText = d.tensao.toFixed(2) + " V";
                            document.getElementById('corrente').innerText = d.corrente.toFixed(1) + " A";
                            document.getElementById('temp').innerText = d.temperatura.toFixed(1) + " °C";
                            document.getElementById('limCarga').innerText = d.limiteCargaV + "V / " + d.limiteCargaA + "A";

                            document.getElementById('v-atual').innerText = d.tensao.toFixed(2) + " V";
                            document.getElementById('i-atual').innerText = d.corrente.toFixed(1) + " A";
                            document.getElementById('soc-atual').innerText = d.soc + " %";
                            document.getElementById('t-atual').innerText = d.temperatura.toFixed(1) + " °C";

                            historico.tensao.push(d.tensao);
                            historico.corrente.push(d.corrente);
                            historico.soc.push(d.soc);
                            historico.temp.push(d.temperatura);

                            if (historico.tensao.length > MAX_PONTOS) {
                                historico.tensao.shift();
                                historico.corrente.shift();
                                historico.soc.shift();
                                historico.temp.shift();
                            }

                            desenharGrafico('chartTensao', historico.tensao, '#42a5f5');
                            desenharGrafico('chartCorrente', historico.corrente, '#ffa726');
                            desenharGrafico('chartSoc', historico.soc, '#66bb6a', 0, 100);
                            desenharGrafico('chartTemp', historico.temp, '#ef5350');
                        }
                    });
            }, 2000);
        </script>
    </body>
    </html>
    """

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)
