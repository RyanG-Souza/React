from flask import Blueprint,  jsonify, request
from app.db.session import get_scoped_db_session
from app.crud.qse import get_qse_info

# Cria um 'Blueprint'. Pense nisso como um mini-app
bp = Blueprint('qse', __name__, url_prefix='/qse')


@bp.route('', methods=['POST'])  # Acessível em GET /verificar?cpf=...&data=...
def puxa_qse():
    client_id = request.headers.get('X-Client-ID')

    dados_post = request.get_json()

    # Acessa os campos
    cpf = dados_post.get('cpf')
    data_nascimento = dados_post.get('data')
    if not client_id:
        return jsonify({"erro": "Header 'X-Client-ID' é obrigatório."}), 400
    # Inicializa a sessão para garantir que ela exista no finally
    cliente_db_session = None
    try:
        try:
            cliente_db_session = get_scoped_db_session(client_id)
        except ValueError as e:
            # Captura a exceção de cliente não mapeado
            return jsonify({"erro": str(e)}), 404

        # Chama a função do CRUD
        qse_info = get_qse_info(db=cliente_db_session,
                                cpf=cpf, data_nascimento=data_nascimento)

        if qse_info:
            # Converte o resultado (que pode ter tipos de dados do DB) para um dicionário
            # Isso é necessário para o jsonify funcionar corretamente

            return jsonify(qse_info), 200
        else:
            return jsonify({"mensagem": "Erro: qse não encontrado"}), 404

    except Exception as e:
        # Log do erro seria ideal aqui
        print(f"Erro na rota /verificar: {e}")
        return jsonify({"erro": "Ocorreu um erro interno"}), 500
    finally:
        # 5. REMOVER A SESSÃO
        if cliente_db_session:
            cliente_db_session.remove()
