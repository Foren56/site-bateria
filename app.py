from flask import Flask, request, jsonify
from datetime import datetime, timezone, timedelta

app = Flask(__name__)

# Guarda o estado atual e o histórico recente (últimos 60 pontos por bateria) no servidor
estado_servidor = {
    "status": "aguardando_notebook",
    "baterias": [],
    "historico": {}
}

# Fuso horário de Brasília/MS (-4h ou -3h, ajustado para horário local)
FUSO_BR = timezone(timedelta(hours=-4))

@app.route('/atualizar', methods=['POST'])
def atualizar():
    global estado_servidor
    dados = request.get_json(silent=True)
    if dados:
        if "baterias" not in dados and "soc" in dados:
            dados["id"] = 1
            lista_bats = [dados]
            status_atual = dados.get("status", "ok")
        else:
            lista_bats = dados.get("baterias", [])
            status_atual = dados.get("status", "ok")

        estado_servidor["status"] = status_atual
        estado_servidor["baterias"] = lista_bats

        hora_agora = datetime.now(FUSO_BR).strftime("%H:%M:%S")

        if status_atual == "ok":
            for idx, b in enumerate(lista_bats):
                bat_id = str(b.get("id", idx + 1))
                if bat_id not in estado_servidor["historico"]:
                    estado_servidor["historico"][bat_id] = []

                ponto = {
                    "hora": hora_agora,
                    "soc": b.get("soc", 0),
                    "soh": b.get("soh", 0),
                    "tensao": b.get("tensao", 0),
                    "corrente": b.get("corrente", 0),
                    "temperatura": b.get("temperatura", 0),
                    "potencia": round(b.get("tensao", 0) * b.get("corrente", 0), 1)
                }

                estado_servidor["historico"][bat_id].append(ponto)
                if len(estado_servidor["historico"][bat_id]) > 900:
                    estado_servidor["historico"][bat_id].pop(0)

        return jsonify({"mensagem": "Recebido"}), 200
    return jsonify({"erro": "JSON invalido"}), 400

@app.route('/dados')
def dados():
    return jsonify(estado_servidor)

@app.route('/')
def index():
    return r"""
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>UNIPOWER - Multi-Baterias</title>
    <style>
        :root { --bg: #0b0f12; --card: #13191e; --bdr: #222b33; --txt: #f1f5f9; --mut: #8b98a5; --grn: #10b981; --ylw: #f59e0b; --red: #ef4444; }
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body { font-family: system-ui, sans-serif; background: var(--bg); color: var(--txt); padding: 18px; }
        .top { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 12px; margin-bottom: 16px; }
        .top h1 { font-size: 1.3rem; font-weight: 800; }
        .top p { font-size: 0.8rem; color: var(--mut); }
        .act { display: flex; align-items: center; gap: 10px; font-size: 0.85rem; }
        .dot { width: 8px; height: 8px; border-radius: 50%; background: #555; display: inline-block; margin-right: 5px; }
        .dot.on { background: var(--grn); box-shadow: 0 0 8px var(--grn); }
        .pill { padding: 6px 12px; border-radius: 6px; border: 1px solid var(--bdr); background: var(--card); color: var(--txt); font-weight: 600; cursor: pointer; }
        .pill.ok { background: rgba(16,185,129,0.15); border-color: var(--grn); color: var(--grn); }
        .pill.err { background: rgba(239,68,68,0.15); border-color: var(--red); color: var(--red); }
        .bats { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 16px; padding: 8px; background: var(--card); border-radius: 10px; border: 1px solid var(--bdr); }
        .b-btn { padding: 7px 14px; border-radius: 6px; border: 1px solid var(--bdr); background: var(--bg); color: var(--mut); font-weight: 700; cursor: pointer; font-size: 0.82rem; }
        .b-btn.active { background: var(--grn); color: #052e16; border-color: var(--grn); }
        .tabs { display: flex; gap: 20px; border-bottom: 1px solid var(--bdr); margin-bottom: 20px; }
        .tab { padding: 8px 4px; color: var(--mut); cursor: pointer; font-weight: 600; font-size: 0.9rem; border-bottom: 2px solid transparent; }
        .tab.active { color: #fff; border-bottom-color: var(--grn); }
        .g2 { display: grid; grid-template-columns: repeat(auto-fit, minmax(270px, 1fr)); gap: 14px; margin-bottom: 14px; }
        .g4 { display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 14px; margin-bottom: 14px; }
        .card { background: var(--card); border: 1px solid var(--bdr); border-radius: 12px; padding: 18px; display: flex; flex-direction: column; justify-content: space-between; }
        .ct { font-size: 0.85rem; color: var(--mut); }
        .cd { font-size: 0.78rem; color: var(--mut); margin-top: 8px; }
        .bw { display: flex; align-items: center; justify-content: center; gap: 20px; margin: 18px 0; }
        .bb { width: 140px; height: 66px; border: 2px solid #475569; border-radius: 10px; padding: 4px; position: relative; display: flex; align-items: center; }
        .bb::after { content: ''; position: absolute; right: -8px; width: 6px; height: 22px; background: #475569; border-radius: 0 4px 4px 0; }
        .bf { height: 100%; width: 0%; background: var(--ylw); border-radius: 6px; transition: 0.4s; }
        .bp { font-size: 1.9rem; font-weight: 800; }
        .sw { display: flex; justify-content: center; align-items: center; margin: 10px 0; position: relative; }
        .st { position: absolute; font-size: 1.4rem; font-weight: 800; }
        .bn { font-size: 1.75rem; font-weight: 800; margin-top: 12px; }
        .cbox { background: var(--card); border: 1px solid var(--bdr); border-radius: 12px; padding: 18px; }
        .ctop { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 10px; margin-bottom: 10px; }
        .mbtns { display: flex; flex-wrap: wrap; gap: 5px; background: var(--bg); padding: 4px; border-radius: 8px; border: 1px solid var(--bdr); }
        .mb { padding: 5px 10px; border: none; background: transparent; color: var(--mut); font-size: 0.8rem; font-weight: 600; border-radius: 6px; cursor: pointer; }
        .mb.active { background: var(--card); color: #fff; border: 1px solid var(--bdr); }
        canvas { width: 100%; height: 210px; display: block; margin-top: 8px; }
        .sec { display: none; }
        .sec.active { display: block; }
        table { width: 100%; border-collapse: collapse; font-size: 0.82rem; margin-top: 10px; }
        th, td { padding: 9px; text-align: left; border-bottom: 1px solid var(--bdr); }
        th { color: var(--mut); }
    </style>
</head>

<body>
    <div class="top">
        <div><h1>UNIPOWER</h1><p id="subTit">Monitoramento Multi-Baterias</p></div>
        <div class="act">
            <span><span class="dot" id="dot"></span><span id="txtL">Aguardando</span></span>
            <span class="pill" id="btnS">Conectando...</span>
            <button class="pill" onclick="document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen()">Tela cheia</button>
        </div>
    </div>

    <div class="bats" id="batList"><span style="color:var(--mut);font-size:0.85rem;">Aguardando baterias...</span></div>

    <div class="tabs">
        <div class="tab active" onclick="aba('geral',this)">Visão geral</div>
        <div class="tab" onclick="aba('hist',this)">Histórico</div>
        <div class="tab" onclick="aba('diag',this)">Diagnóstico</div>
    </div>

    <div id="aba-geral" class="sec active">
        <div class="g2">
            <div class="card">
                <div class="ct">Estado de carga · SOC</div>
                <div class="bw"><div class="bb"><div class="bf" id="bf"></div></div><div class="bp" id="vSoc">-- %</div></div>
                <div class="cd" style="text-align:center" id="dSoc">Δ 0.0 p.p. · anterior</div>
            </div>
            <div class="card">
                <div class="ct">Estado de saúde · SOH</div>
                <div class="sw">
                    <svg width="104" height="104">
                        <circle cx="52" cy="52" r="44" stroke="#222b33" stroke-width="8" fill="none"/>
                        <circle id="ring" cx="52" cy="52" r="44" stroke="#10b981" stroke-width="8" fill="none" stroke-dasharray="276" stroke-dashoffset="276" stroke-linecap="round" transform="rotate(-90 52 52)"/>
                    </svg>
                    <div class="st" id="vSoh">-- %</div>
                </div>
                <div class="cd" style="text-align:center" id="dSoh">Δ 0.0 p.p. · anterior</div>
            </div>
        </div>

        <div class="g4">
            <div class="card"><div class="ct" style="color:#60a5fa">⚡ Tensão</div><div class="bn" id="vV">-- V</div><div class="cd" id="dV">Δ 0.00 V · anterior</div></div>
            <div class="card"><div class="ct" style="color:#fbbf24">〰 Corrente</div><div class="bn" id="vI">-- A</div><div class="cd" id="dI">Δ 0.0 A · anterior</div></div>
            <div class="card"><div class="ct" style="color:#f87171">🌡 Temperatura</div><div class="bn" id="vT">-- °C</div><div class="cd" id="dT">Δ 0.0 °C · anterior</div></div>
            <div class="card"><div class="ct" style="color:#a78bfa">📈 Potência</div><div class="bn" id="vP">-- W</div><div class="cd" id="dP">Δ 0.0 W · anterior</div></div>
        </div>

        <div class="cbox">
            <div class="ctop">
                <div><div style="font-weight:700">Monitoramento em tempo real</div><div style="font-size:1.4rem;font-weight:800;color:#38bdf8" id="cVal">--</div></div>
                <div class="mbtns">
                    <button class="mb active" onclick="met('tensao',this)">Tensão</button>
                    <button class="mb" onclick="met('corrente',this)">Corrente</button>
                    <button class="mb" onclick="met('soc',this)">SOC</button>
                    <button class="mb" onclick="met('temperatura',this)">Temp</button>
                    <button class="mb" onclick="met('potencia',this)">Potência</button>
                </div>
            </div>
            <canvas id="cvs" width="900" height="210"></canvas>
        </div>
    </div>

    <div id="aba-hist" class="sec">
        <div style="display:flex;justify-content:space-between;margin-bottom:12px"><h3>Histórico da Bateria Selecionada</h3><button class="pill" onclick="csv()">Exportar CSV</button></div>
        <div class="card"><table><thead><tr><th>Hora</th><th>SOC</th><th>SOH</th><th>Tensão</th><th>Corrente</th><th>Potência</th><th>Temp</th></tr></thead><tbody id="tb"></tbody></table></div>
    </div>

    <div id="aba-diag" class="sec">
        <div class="g4">
            <div class="card"><div class="ct">Lim. Tensão Carga</div><div class="bn" id="limV">-- V</div></div>
            <div class="card"><div class="ct">Lim. Corrente Carga</div><div class="bn" id="limCA">-- A</div></div>
            <div class="card"><div class="ct">Lim. Corrente Descarga</div><div class="bn" id="limDA">-- A</div></div>
            <div class="card"><div class="ct">Flags / Prot / Alm</div><div class="bn" style="font-size:1.1rem" id="flg">0 | 0/0 | 0/0</div></div>
        </div>
    </div>
        <script>
        let batSel = 1, mAtual = 'tensao';
        let dadosCache = { baterias: [], historico: {} };

        function aba(n, el) {
            document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
            document.querySelectorAll('.sec').forEach(s => s.classList.remove('active'));
            el.classList.add('active'); document.getElementById('aba-' + n).classList.add('active');
            if (n === 'geral') draw();
        }

        function met(m, b) {
            mAtual = m;
            document.querySelectorAll('.mb').forEach(x => x.classList.remove('active'));
            b.classList.add('active'); draw();
        }

        function fD(a, b, d, u) {
            if (b === undefined) return `Δ ${(0).toFixed(d)} ${u} · anterior`;
            const df = a - b; return `Δ ${df > 0 ? '+' : ''}${df.toFixed(d)} ${u} · anterior`;
        }

        function draw() {
            const c = document.getElementById('cvs');
            const rect = c.getBoundingClientRect();
            if (rect.width === 0) return;

            // Ajusta resolução real da tela para letras 100% nítidas
            const dpr = window.devicePixelRatio || 1;
            c.width = rect.width * dpr;
            c.height = 230 * dpr;
            const ctx = c.getContext('2d');
            ctx.scale(dpr, dpr);

            const w = rect.width, h = 230;
            const padL = 52, padR = 16, padT = 16, padB = 28;
            ctx.clearRect(0, 0, w, h);

            const hList = dadosCache.historico[String(batSel)] || [];
            const cfg = {
                tensao: { c: '#38bdf8', u: 'V', d: 2 },
                corrente: { c: '#fbbf24', u: 'A', d: 1 },
                soc: { c: '#10b981', u: '%', d: 0 },
                temperatura: { c: '#f87171', u: '°C', d: 1 },
                potencia: { c: '#a78bfa', u: 'W', d: 1 }
            }[mAtual];

            const el = document.getElementById('cVal');
            el.style.color = cfg.c;
            if (hList.length > 0) el.innerText = `${hList[hList.length - 1][mAtual].toFixed(cfg.d)} ${cfg.u}`;
            if (hList.length < 2) return;

            const vals = hList.map(x => x[mAtual]);
            let min = Math.min(...vals), max = Math.max(...vals);
            if (min === max) { min -= 1; max += 1; }
            const mg = (max - min) * 0.15;
            min -= mg; max += mg;

            const plotW = w - padL - padR;
            const plotH = h - padT - padB;

            // Linhas horizontais e valores do eixo Y
            ctx.strokeStyle = '#1e293b';
            ctx.fillStyle = '#8b98a5';
            ctx.font = '11px system-ui, sans-serif';
            ctx.textAlign = 'right';
            ctx.lineWidth = 1;

            for (let i = 0; i <= 4; i++) {
                const y = padT + (i * plotH / 4);
                const val = max - (i * (max - min) / 4);
                ctx.beginPath();
                ctx.moveTo(padL, y);
                ctx.lineTo(w - padR, y);
                ctx.stroke();
                ctx.fillText(val.toFixed(cfg.d), padL - 8, y + 4);
            }

            // Janela de 30 minutos (900 pontos de 2s) com marcações a cada 5 min (150 pontos)
            const totalSlots = Math.max(900, hList.length);
            const sx = plotW / (totalSlots - 1);

            // Linhas verticais e horários a cada 5 minutos
            ctx.textAlign = 'center';
            for (let i = 0; i < hList.length; i++) {
                if (i % 150 === 0 || i === hList.length - 1) {
                    // Evita sobrepor o último horário se estiver muito perto da marca de 5 min
                    if (i === hList.length - 1 && (i % 150) < 45 && i > 0) continue;

                    const x = padL + i * sx;
                    ctx.strokeStyle = '#1e293b';
                    ctx.setLineDash([4, 4]);
                    ctx.beginPath();
                    ctx.moveTo(x, padT);
                    ctx.lineTo(x, h - padB);
                    ctx.stroke();
                    ctx.setLineDash([]);

                    // Mostra HH:MM no rodapé
                    const horaCurta = hList[i].hora.slice(0, 5);
                    ctx.fillText(horaCurta, x, h - 8);
                }
            }

            // Linha principal dos dados
            ctx.strokeStyle = cfg.c;
            ctx.lineWidth = 2.5;
            ctx.lineJoin = 'round';
            ctx.beginPath();
            vals.forEach((v, i) => {
                const x = padL + i * sx;
                const y = h - padB - ((v - min) / (max - min)) * plotH;
                i === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y);
            });
            ctx.stroke();
        }


        function renderBat() {
            const b = dadosCache.baterias.find((x, i) => (x.id || i + 1) === batSel);
            if (!b) return;
            const hList = dadosCache.historico[String(batSel)] || [];
            const ant = hList.length >= 2 ? hList[hList.length - 2] : undefined;
            const pot = b.tensao * b.corrente;

            document.getElementById('subTit').innerText = `Exibindo Bateria ${batSel}`;
            document.getElementById('vSoc').innerText = `${b.soc} %`;
            const bf = document.getElementById('bf');
            bf.style.width = `${Math.min(100, Math.max(0, b.soc))}%`;
            bf.style.background = b.soc <= 20 ? '#ef4444' : (b.soc <= 40 ? '#f59e0b' : '#10b981');
            document.getElementById('dSoc').innerText = fD(b.soc, ant?.soc, 1, 'p.p.');

            document.getElementById('vSoh').innerText = `${b.soh} %`;
            document.getElementById('ring').style.strokeDashoffset = 276 - (276 * Math.min(100, Math.max(0, b.soh)) / 100);
            document.getElementById('dSoh').innerText = fD(b.soh, ant?.soh, 1, 'p.p.');

            document.getElementById('vV').innerText = `${b.tensao.toFixed(2)} V`; document.getElementById('dV').innerText = fD(b.tensao, ant?.tensao, 2, 'V');
            document.getElementById('vI').innerText = `${b.corrente.toFixed(1)} A`; document.getElementById('dI').innerText = fD(b.corrente, ant?.corrente, 1, 'A');
            document.getElementById('vT').innerText = `${b.temperatura.toFixed(1)} °C`; document.getElementById('dT').innerText = fD(b.temperatura, ant?.temperatura, 1, '°C');
            document.getElementById('vP').innerText = `${pot.toFixed(1)} W`; document.getElementById('dP').innerText = fD(pot, ant?.potencia, 1, 'W');

            document.getElementById('limV').innerText = `${(b.limiteCargaV||0).toFixed(1)} V`;
            document.getElementById('limCA').innerText = `${(b.limiteCargaA||0).toFixed(1)} A`;
            document.getElementById('limDA').innerText = `${(b.limiteDescargaA||0).toFixed(1)} A`;
            document.getElementById('flg').innerText = `${b.flags||0} | ${b.prot1||0}/${b.prot2||0} | ${b.alm1||0}/${b.alm2||0}`;

            document.getElementById('tb').innerHTML = hList.slice().reverse().slice(0, 15).map(r =>
                `<tr><td>${r.hora}</td><td>${r.soc}%</td><td>${r.soh}%</td><td>${r.tensao.toFixed(2)}V</td><td>${r.corrente.toFixed(1)}A</td><td>${r.potencia.toFixed(1)}W</td><td>${r.temperatura.toFixed(1)}°C</td></tr>`
            ).join('');
            draw();
        }

        function csv() {
            const hList = dadosCache.historico[String(batSel)] || [];
            let c = "Hora,SOC,SOH,Tensao,Corrente,Potencia,Temp\n";
            hList.forEach(r => c += `${r.hora},${r.soc},${r.soh},${r.tensao},${r.corrente},${r.potencia.toFixed(1)},${r.temperatura}\n`);
            const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([c], {type:'text/csv'})); a.download = `bateria_${batSel}.csv`; a.click();
        }

        setInterval(() => {
            fetch('/dados').then(r => r.json()).then(res => {
                dadosCache = res;
                const btn = document.getElementById('btnS'), dot = document.getElementById('dot'), txt = document.getElementById('txtL');
                if (res.status === 'ok' && res.baterias && res.baterias.length > 0) {
                    btn.innerText = 'Conectado'; btn.className = 'pill ok'; dot.className = 'dot on'; txt.innerText = `${res.baterias.length} bateria(s)`;
                    const box = document.getElementById('batList'); box.innerHTML = '';

                    res.baterias.forEach((b, idx) => {
                        const id = b.id || (idx + 1);
                        const bt = document.createElement('button');
                        bt.className = 'b-btn' + (id === batSel ? ' active' : '');
                        bt.innerText = `Bateria ${id} (${b.soc}% · ${b.tensao.toFixed(1)}V)`;
                        bt.onclick = () => { batSel = id; renderBat(); };
                        box.appendChild(bt);
                    });
                    if (!res.baterias.some((x, i) => (x.id || i + 1) === batSel)) batSel = res.baterias[0].id || 1;
                    renderBat();
                } else {
                    btn.innerText = res.status || 'Aguardando'; btn.className = 'pill err'; dot.className = 'dot'; txt.innerText = 'Sem sinal';
                }
            });
        }, 2000);
    </script>
</body>
</html>
"""

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)

