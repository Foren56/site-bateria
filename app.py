import os
from flask import Flask, request, jsonify, send_from_directory

app = Flask(__name__)

ultimo_dado = {"status": "aguardando_notebook"}


# Recebe os dados enviados pelo notebook
@app.route('/atualizar', methods=['POST'])
def atualizar():
    global ultimo_dado

    dados = request.get_json(silent=True)

    if isinstance(dados, dict) and dados:
        ultimo_dado = dados

        return jsonify({
            "mensagem": "Recebido com sucesso"
        }), 200

    return jsonify({
        "erro": "JSON invalido"
    }), 400


# Disponibiliza os dados para o HTML
@app.route('/dados', methods=['GET'])
def dados():
    return jsonify(ultimo_dado)


# Carrega a interface do site
@app.route('/')
def index():
    return send_from_directory(
        app.root_path,
        'unipower_remoto.html'
    )


# Inicializa o servidor
if __name__ == '__main__':
    porta = int(os.environ.get("PORT", 10000))

    app.run(
        host='0.0.0.0',
        port=porta
    )
