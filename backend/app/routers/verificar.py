from flask import Blueprint, request, jsonify
from app.db.session import get_scoped_db_session
from app.crud.aluno import get_aluno_info
import base64
# Cria um 'Blueprint'. Pense nisso como um mini-app
bp = Blueprint('verificar', __name__, url_prefix='/verificar')


@bp.route('', methods=['GET'])  # Acessível em GET /verificar?cpf=...&data=...
def verificar_aluno():
    """
    Endpoint para verificar aluno por CPF e Data de Nascimento. 
    """
    # Pega os parâmetros da URL (query parameters)
    client_id = request.headers.get('X-Client-ID')

    if not client_id:
        return jsonify({"erro": "Header 'X-Client-ID' é obrigatório."}), 400
    # Inicializa a sessão para garantir que ela exista no finally
    cliente_db_session = None
    # Pega os parâmetros da URL (query parameters)
    cpf = request.args.get('cpf')
    data_nascimento = request.args.get('data')  # ex: ?data=2000-10-25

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
        aluno_info = get_aluno_info(
            db=cliente_db_session,
            cpf=cpf,
            data_nascimento=data_nascimento
        )

        # Se aluno_info é o resultado mapeado/dicionário:
        if aluno_info:
            resultado_dict = dict(aluno_info)

            # --- Passo de conversão ---
            if 'foto' in resultado_dict and resultado_dict['foto'] is not None:
                # 1. Certifique-se de que é um objeto binário (BlobReader é um leitor de bytes)
                blob_data = resultado_dict['foto'].read() if hasattr(
                    resultado_dict['foto'], 'read') else resultado_dict['foto']

                # 2. Converte os bytes para uma string Base64
                base64_encoded_data = base64.b64encode(
                    blob_data).decode('utf-8')

                # 3. Substitui o BlobReader/bytes pela string Base64 no dicionário
                resultado_dict['foto'] = base64_encoded_data
            # -------------------------

            return jsonify(resultado_dict), 200
        else:
            return jsonify({"erro": "Aluno não encontrado"}), 404

    except Exception as e:
        # Log do erro seria ideal aqui
        print(f"Erro na rota /verificar: {e}")
        return jsonify({"erro": "Ocorreu um erro interno"}), 500
    finally:
        # 5. REMOVER A SESSÃO
        if cliente_db_session:
            cliente_db_session.remove()
