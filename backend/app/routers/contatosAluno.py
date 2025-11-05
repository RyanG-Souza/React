from flask import Blueprint, request, jsonify
from app.db.session import get_scoped_db_session
from app.crud.aluno import post_aluno_contato

# Cria um 'Blueprint'. Pense nisso como um mini-app
bp = Blueprint('contatos', __name__, url_prefix='/contato')


@bp.route('', methods=['POST'])  # Acessível em GET /verificar?cpf=...&data=...
def contato_aluno():
    """
    Endpoint para verificar aluno por CPF e Data de Nascimento.
    """
    # Pega os parâmetros da URL (query parameters)
    # Pega os parâmetros da URL (query parameters)
    client_id = request.headers.get('X-Client-ID')

    if not client_id:
        return jsonify({"erro": "Header 'X-Client-ID' é obrigatório."}), 400
    # Inicializa a sessão para garantir que ela exista no finally
    cliente_db_session = None
    dados_post = request.get_json()

    # Acessa os campos
    cpf = dados_post.get('cpf')
    data_nascimento = dados_post.get('data')

    # Validação simples
    if not cpf or not data_nascimento:
        return jsonify({"erro": "CPF e data de nascimento são obrigatórios"}), 400

    try:
        try:
            cliente_db_session = get_scoped_db_session(client_id)
        except ValueError as e:
            # Captura a exceção de cliente não mapeado
            return jsonify({"erro": str(e)}), 404

        # Chama a função do CRUD
        aluno_info = post_aluno_contato(
            db=cliente_db_session,
            cpf=cpf,
            data_nascimento=data_nascimento
        )

        if aluno_info:
            # Converte o resultado (que pode ter tipos de dados do DB) para um dicionário
            # Isso é necessário para o jsonify funcionar corretamente
            resultado_dict = dict(aluno_info)
            return jsonify(resultado_dict), 200
        else:
            return jsonify({"mensagem": "Aluno não encontrado"}), 404

    except Exception as e:
        # Log do erro seria ideal aqui
        print(f"Erro na rota /verificar: {e}")
        return jsonify({"erro": "Ocorreu um erro interno"}), 500
    finally:
        # 5. REMOVER A SESSÃO
        if cliente_db_session:
            cliente_db_session.remove()
