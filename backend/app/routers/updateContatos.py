from flask import Blueprint, request, jsonify
from app.db.session import get_scoped_db_session
from app.crud.aluno import put_aluno_contato
import traceback  # <-- ADICIONE ISSO AQUI
# Cria um 'Blueprint'. Pense nisso como um mini-app
bp = Blueprint('atualizar', __name__, url_prefix='/atualizar_contato')


@bp.route('', methods=['PUT'])  # <-- ADICIONE 'OPTIONS' AQUI
def atualiza_aluno():
    # Pega os parâmetros da URL (query parameters)
    client_id = request.headers.get('X-Client-ID')

    if not client_id:
        return jsonify({"erro": "Header 'X-Client-ID' é obrigatório."}), 400
    dados_post = request.get_json()

    # Acessa os campos
    cpf = dados_post.get('cpf')
    formulario = dados_post.get('formulario')
    data_nascimento = dados_post.get('data')
    # Inicializa a sessão para garantir que ela exista no finally
    cliente_db_session = None
    # Validação simples
    if not cpf or not data_nascimento:
        return jsonify({"erro": "CPF e data de nascimento são obrigatórios"}), 400

    try:
        # 3. CRIAR A SESSÃO ESPECÍFICA DO CLIENTE
        try:
            cliente_db_session = get_scoped_db_session(client_id)
        except ValueError as e:
            # Captura a exceção de cliente não mapeado
            return jsonify({"erro": str(e)}), 404

        # Chama a função do CRUD
        aluno_info = put_aluno_contato(
            db=cliente_db_session,
            formulario=formulario,
            cpf=cpf,
            data_nascimento=data_nascimento
        )

        if aluno_info:
            resultado_dict = dict(aluno_info)
            return jsonify(resultado_dict), 200
        else:
            return jsonify({"erro": "Contato não alterado"}), 404

    except Exception as e:
        # Log do erro seria ideal aqui
        print("---------------------------------")
        print(f"ERRO CRÍTICO NA ROTA /atualizar-contato:")
        traceback.print_exc()  # <-- Isso irá imprimir o stack trace COMPLETO
        print("---------------------------------")
        return jsonify({"erro": "Ocorreu um erro interno"}), 500
    finally:
        # 5. REMOVER A SESSÃO
        if cliente_db_session:
            cliente_db_session.remove()
