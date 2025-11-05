# Imports normais
from sqlalchemy.orm import Session, aliased
from sqlalchemy import select, and_, text, or_
from typing import Dict, Any
from app.db.models import Aluno, Matricula, Turma, Escola, Responsavel, Municipio, Parametros, Periodos
from datetime import datetime
import traceback


def get_aluno_info(db: Session, cpf: int, data_nascimento: str):
    # 1) validação inicial
    try:
        cpf_int = (cpf)
        data_obj = datetime.strptime(data_nascimento, '%d/%m/%Y').date()
    except (ValueError, TypeError):
        print(
            f"ERRO: CPF ('{cpf}') ou Data de Nascimento ('{data_nascimento}') em formato inválido.")
        return None

    parametro_desejado = 'PERIODO'

    # helper para compilar SQL com binds literais (pode falhar para alguns dialects)
    def try_compile(stmt):
        try:
            return str(stmt.compile(compile_kwargs={"literal_binds": True}))
        except Exception as ce:
            return f"(não foi possível compilar a query para exibição: {ce})"

    # ---- tentativa 1: obter periodo atual ----
    sub_periodo_atual_stmt = select(Parametros.valor).where(
        Parametros.parametro == parametro_desejado)
    print("DEBUG: Subquery periodo atual SQL:",
          try_compile(sub_periodo_atual_stmt))

    try:
        periodo_atual_valor = db.execute(
            sub_periodo_atual_stmt).scalar_one_or_none()
    except Exception as e:
        print("ERRO ao executar sub_periodo_atual_stmt:")
        traceback.print_exc()
        # Também mostre tipos de coluna conhecidos no modelo (útil para detectar mismatch)
        try:
            print("Tipo Python declarado para Parametros.valor:",
                  getattr(Parametros, 'valor').type)
            print("Tipo Python declarado para Parametros.parametro:",
                  getattr(Parametros, 'parametro').type)
        except Exception:
            pass
        return None

    if periodo_atual_valor is None:
        print(
            f"Parâmetro '{parametro_desejado}' não encontrado na tabela AAC_PARAMETROS.")
        return None

    # ---- tentativa 2: obter proximo periodo ----
    sub_periodo_prox_stmt = select(Periodos.referencial).where(
        Periodos.periodo_anterior == periodo_atual_valor)
    print("DEBUG: Subquery periodo proximo SQL:",
          try_compile(sub_periodo_prox_stmt))
    print("DEBUG: Valor periodo_atual_valor (repr/type):",
          repr(periodo_atual_valor), type(periodo_atual_valor))

    try:
        periodo_prox_valor = db.execute(
            sub_periodo_prox_stmt).scalar_one_or_none()
    except Exception as e:
        print(
            "ERRO ao executar sub_periodo_prox_stmt (provavelmente aqui está o problema):")
        traceback.print_exc()
        # Exiba info adicional para diagnóstico
        try:
            print("Tipo Python declarado para Periodos.referencial:",
                  getattr(Periodos, 'referencial').type)
            print("Tipo Python declarado para Periodos.periodo_anterior:",
                  getattr(Periodos, 'periodo_anterior').type)
        except Exception:
            pass
        return None

    if periodo_prox_valor is None:
        print(
            f"Não foi encontrado um período posterior para o período de referência '{periodo_atual_valor}'.")
        return None

    # DEBUG final antes da query complexa:
    print("DEBUG: valores finais obtidos:")
    print("  periodo_atual_valor:", repr(
        periodo_atual_valor), type(periodo_atual_valor))
    print("  periodo_prox_valor :", repr(
        periodo_prox_valor), type(periodo_prox_valor))
    print("  cpf_int:", cpf_int, type(cpf_int))
    print("  data_obj:", data_obj, type(data_obj))

    # forçar conversão prudente (se fizer sentido para seu dominio)
    try:
        periodo_atual_valor_int = int(periodo_atual_valor)
    except Exception:
        periodo_atual_valor_int = None

    try:
        periodo_prox_valor_int = int(periodo_prox_valor)
    except Exception:
        periodo_prox_valor_int = None

    if periodo_atual_valor_int is not None:
        periodo_atual_valor = periodo_atual_valor_int
    if periodo_prox_valor_int is not None:
        periodo_prox_valor = periodo_prox_valor_int

    # --- construir query principal (igual à sua) ---
    m26 = aliased(Matricula, name='m26')
    t26 = aliased(Turma, name='t26')

    query_complexa = select(
        Aluno.nome,
        Matricula.rm,
        Escola.nome_escola.label('escola'),
        Turma.nome.label('turmaAtual'),
        Aluno.foto,
        t26.nome.label('turmaProx')
    ).distinct().select_from(
        Matricula
    ).join(
        Turma, Turma.REFERENCIAL == Matricula.ref_turma
    ).join(
        Aluno, Aluno.A000 == Matricula.ref_aluno
    ).join(
        Escola, Escola.E000 == Turma.ref_escola
    ).join(
        m26,
        and_(
            m26.ref_aluno == Aluno.A000,
            m26.referencial > Matricula.referencial
        ),
        isouter=True
    ).join(
        t26,
        t26.REFERENCIAL == m26.ref_turma,
        isouter=True
    ).where(
        Aluno.dt_nasc == data_obj,
        Aluno.cpf == cpf_int,
        Turma.periodo == periodo_atual_valor,
        or_(t26.periodo == periodo_prox_valor, t26.periodo == None)
    ).order_by(
        Matricula.referencial.desc(),
        Aluno.nome
    )

    print("DEBUG: Query complexa SQL:", try_compile(query_complexa))

    try:
        result = db.execute(query_complexa)
        aluno_row = result.mappings().first()

        if aluno_row:
            print("--- SUCESSO: Aluno encontrado! ---")
            print(">>> Colunas disponíveis no resultado:", aluno_row.keys())
            return aluno_row
        else:
            print("--- FALHA: Aluno não encontrado para os critérios fornecidos. ---")
            return None

    except Exception:
        print("ERRO AO EXECUTAR A QUERY COMPLEXA:")
        traceback.print_exc()
        return None


def get_aluno_info2(db: Session, cpf: str, data_nascimento: str):
    """
    Busca os dados de matrícula de um aluno, tratando a foto (BLOB)
    codificando-a para Base64.
    """
    try:
        cpf_str = str(cpf)
        data_obj = datetime.strptime(data_nascimento, '%d/%m/%Y').date()
    except (ValueError, TypeError):
        print(
            f"ERRO: CPF ('{cpf}') ou Data de Nascimento ('{data_nascimento}') em formato inválido.")
        return None

    # A consulta SQL permanece a mesma, pois está sintaticamente correta.
    sql_query = text("""
        SELECT DISTINCT
            a."A001" AS NOME,
            m."RM" AS RM,
            e."E001" AS ESCOLA,
            t."NOME" AS TURMAATUAL,
            a."A095" AS FOTO,
            t26."NOME" AS TURMAPROX
        FROM "ACAD_MATRICULAS" m
        JOIN "ACAD_TURMAS" t ON t."REFERENCIAL" = m."REF_TURMA"
        JOIN "ACAD_ALUNOS" a ON a."A000" = m."REF_ALUNO"
        JOIN "ACAD_ESCOLAS" e ON e."E000" = t."REF_ESCOLA"
        LEFT JOIN "ACAD_MATRICULAS" AS m26 ON m26."REF_ALUNO" = a."A000" AND m26."REFERENCIAL" > m."REFERENCIAL"
        LEFT JOIN "ACAD_TURMAS" t26 ON t26."REFERENCIAL" = m26."REF_TURMA"
        WHERE a."A004" = :data_nasc
          AND a."A003" = :cpf
          AND t."REF_PERIODO" = (SELECT VALOR FROM "AAC_PARAMETROS" WHERE "PARAMETRO" = 'PERIODO')
          AND t26."REF_PERIODO" = (
              SELECT p."REFERENCIAL"
              FROM "ACAD_PERIODOS" p
              WHERE p."REF_PERIODO_ANTERIOR" = (SELECT VALOR FROM "AAC_PARAMETROS" WHERE "PARAMETRO" = 'PERIODO')
          )
        ORDER BY m."REFERENCIAL" DESC, a."A001"
    """)

    try:
        result = db.execute(sql_query, {"cpf": cpf_str, "data_nasc": data_obj})
        aluno_row = result.mappings().first()

        if aluno_row:
            print("--- SUCESSO: Aluno encontrado! ---")

            # --- !! LINHA DE DEPURAÇÃO ADICIONADA !! ---
            # Esta linha irá imprimir a lista de nomes de colunas que o banco realmente retornou.
            print(">>> Colunas disponíveis no resultado:", aluno_row.keys())

            aluno_formatado = {
                "foto": aluno_row['foto'],
                "nome": aluno_row['nome'],
                "escola": aluno_row['escola'],
                "turmaAtual": aluno_row['turmaatual'],
                "turmaSeguinte": aluno_row['turmaprox']
            }
            return aluno_formatado
        else:
            print("--- FALHA: Aluno não encontrado para os critérios fornecidos. ---")
            return None

    except Exception as e:
        print("---------------------------------")
        print(f"ERRO AO PROCESSAR O RESULTADO DA CONSULTA:")
        traceback.print_exc()
        print("---------------------------------")
        return None


def post_aluno_contato(db: Session, cpf: int, data_nascimento: str):
    try:
        # MUDANÇA PRINCIPAL: Converta o CPF para inteiro.
        # Não precisamos mais do cast()
        cpf_int = int(cpf)
        data_obj = datetime.strptime(data_nascimento, '%d/%m/%Y').date()
    except (ValueError, TypeError):
        # Lida com CPF inválido ou data inválida
        print("CPF ou Data de nascimento inválidos.")
        return None

    # A query original, agora com os tipos corretos e sem o cast()

    # A sua consulta em SQLAlchemy:
    Mae = aliased(Responsavel, name='m')
    Pai = aliased(Responsavel, name='p')

    # A sua consulta em SQLAlchemy:
    query = select(
        Aluno.cep.label('cep'),
        Aluno.rua.label('logradouro'),
        Aluno.numero.label('numero'),
        Aluno.bairro.label('bairro'),
        Aluno.complemento.label('complemento'),
        Municipio.nome_municipio.label('cidade'),
        Municipio.uf.label('estado'),
        Aluno.tel_residencial.label('residencial'),
        Aluno.tel_celular.label('celular'),
        Aluno.email.label('email'),
        Pai.nome_responsavel.label('nomePai'),
        Pai.cpf.label('cpfPai'),
        Pai.telefone.label('telefonePai'),
        Mae.nome_responsavel.label('nomeMae'),
        Mae.cpf.label('cpfMae'),
        Mae.telefone.label('telefoneMae')
    ).select_from(
        Matricula
    ).join(
        Aluno, Matricula.ref_aluno == Aluno.A000
    ).join(
        Turma, Matricula.ref_turma == Turma.REFERENCIAL
    ).join(
        Escola, Turma.ref_escola == Escola.E000
    ).outerjoin(
        Mae, Aluno.ref_mae == Mae.R000
    ).outerjoin(
        Pai, Aluno.ref_pai == Pai.R000
        # CORREÇÃO CRÍTICA: Especifique a condição de join para Municipio
    ).outerjoin(
        Municipio, and_(
            Aluno.codigo_municipio == Municipio.codigo_municipio,
            Aluno.uf_municipio == Municipio.uf
        )
    ).where(
        and_(
            Aluno.dt_nasc == data_obj,
            Aluno.cpf == cpf_int
        )
    ).order_by(
        Turma.REFERENCIAL, Aluno.nome
    )

    try:
        result = db.execute(query)
        aluno = result.mappings().first()

        if aluno:
            print("--- SUCESSO: Aluno encontrado! ---")
        else:
            print("--- FALHA: Aluno não encontrado. ---")

        return aluno

    except Exception as e:
        print("---------------------------------")
        print(f"ERRO AO EXECUTAR QUERY FINAL:")
        traceback.print_exc()
        print("---------------------------------")
        return None


# Importe 'Municipio' e 'Aluno' apenas para referência, pois estamos usando SQL puro
# from .models import Municipio, Aluno

def put_aluno_contato(db: Session, formulario: dict, cpf: int, data_nascimento: str) -> Dict[str, Any] | None:
    """
    Atualiza as informações de contato do Aluno e Responsáveis utilizando SQL puro (text()).
    """
    try:
        cpf_int = int(cpf)
        # Formata a data para 'YYYY-MM-DD' (padrão SQL/Firebird para comparação)
        data_obj_str = datetime.strptime(
            data_nascimento, '%d/%m/%Y').strftime('%Y-%m-%d')
    except (ValueError, TypeError):
        print("CPF ou Data de nascimento inválidos.")
        return None

    # --- 1. Busca do Código do Município (AAC_MUNICIPIOS) ---
    codigo_municipio = None
    uf_municipio = None

    cidade_front = formulario.get('cidade')
    estado_front = formulario.get('estado')

    # Use as colunas exatas da tabela AAC_MUNICIPIOS
    if cidade_front and estado_front:
        sql_municipio_select = """
            SELECT CODIGO_MUNICIPIO, UF
            FROM AAC_MUNICIPIOS
            WHERE NOME_MUNICIPIO = :cidade AND UF = :estado
        """
        params_municipio = {
            'cidade': cidade_front,
            'estado': estado_front
        }

        try:
            # Executa a busca. Se o erro de NoneType ocorria aqui, o uso de text() deve corrigir.
            municipio_result = db.execute(
                text(sql_municipio_select), params_municipio).fetchone()

            if municipio_result:
                # Os índices 0 e 1 correspondem ao SELECT
                codigo_municipio, uf_municipio = municipio_result
                print(
                    f"Aviso: Município {codigo_municipio}/{uf_municipio} encontrado.")
            else:
                print(
                    f"Aviso: Município {cidade_front}/{estado_front} não encontrado.")
        except Exception as e:
            print(f"Erro na busca do Município com SQL puro: {e}")
            db.rollback()
            return None

    # --- 2. Preparar os valores de UPDATE para o Aluno (ACAD_ALUNOS) ---

    # Dicionário de parâmetros para o UPDATE do aluno
    params_aluno_update = {
        # Endereço (Colunas A021, A022, A024, A025, A029)
        'p_cep': formulario.get('cep'),
        'p_rua': formulario.get('logradouro'),
        'p_numero': formulario.get('numero'),
        'p_bairro': formulario.get('bairro'),
        'p_complemento': formulario.get('complemento'),
        # Contato (Colunas A015, A017, A018)
        'p_tel_residencial': formulario.get('residencial'),
        'p_tel_celular': formulario.get('celular'),
        'p_email': formulario.get('email'),
        # Condição WHERE
        'p_cpf': cpf_int,
        'p_dt_nasc': data_obj_str
    }

    # Adicionar códigos de município se encontrados (Colunas A023, A030)
    if codigo_municipio and uf_municipio:
        params_aluno_update['p_codigo_municipio'] = codigo_municipio
        params_aluno_update['p_uf_municipio'] = uf_municipio
        update_municipio_fields = ", A023 = :p_codigo_municipio, A030 = :p_uf_municipio"
    else:
        update_municipio_fields = ""

    # Instrução UPDATE do Aluno (SQL puro)
    sql_aluno_update = f"""
        UPDATE ACAD_ALUNOS
        SET
            A024 = :p_cep,
            A021 = :p_rua,
            A022 = :p_numero,
            A025 = :p_bairro,
            A029 = :p_complemento,
            A015 = :p_tel_residencial,
            A017 = :p_tel_celular,
            A018 = :p_email
            {update_municipio_fields}
        WHERE
            A003 = :p_cpf AND A004 = CAST(:p_dt_nasc AS DATE);
    """

    # --- 3. Executar o UPDATE do Aluno ---
    try:
        # Execução do UPDATE (SQL puro)
        result = db.execute(text(sql_aluno_update), params_aluno_update)

        if result.rowcount == 0:
            print("--- FALHA: Aluno não encontrado para update. ---")
            return None

        print(f"--- SUCESSO: {result.rowcount} Aluno(s) atualizado(s). ---")

        # --- 4. Obter as IDs dos Responsáveis (A008, A009) ---
        sql_select_ids = """
            SELECT A008, A009
            FROM ACAD_ALUNOS
            WHERE A003 = :p_cpf AND A004 = CAST(:p_dt_nasc AS DATE);
        """
        params_select_ids = {'p_cpf': cpf_int, 'p_dt_nasc': data_obj_str}
        aluno_ids = db.execute(text(sql_select_ids),
                               params_select_ids).fetchone()

        if aluno_ids:
            ref_mae, ref_pai = aluno_ids

            # Parâmetros comuns para UPDATE Responsável (R001, R003, R005)
            params_mae = {
                'p_id': ref_mae,
                'p_nome': formulario.get('nomeMae'),
                'p_cpf': formulario.get('cpfMae'),
                'p_telefone': formulario.get('telefoneMae'),
            }
            params_pai = {
                'p_id': ref_pai,
                'p_nome': formulario.get('nomePai'),
                'p_cpf': formulario.get('cpfPai'),
                'p_telefone': formulario.get('telefonePai'),
            }

            sql_responsavel_update = """
                UPDATE ACAD_RESPONSAVEIS
                SET R001 = :p_nome, R003 = :p_cpf, R005 = :p_telefone
                WHERE R000 = :p_id;
            """

            # --- 5. Atualizar a Mãe ---
            if ref_mae is not None:
                db.execute(text(sql_responsavel_update), params_mae)
                print(f"--- SUCESSO: Mãe (ID: {ref_mae}) atualizada. ---")

            # --- 6. Atualizar o Pai ---
            if ref_pai is not None:
                db.execute(text(sql_responsavel_update), params_pai)
                print(f"--- SUCESSO: Pai (ID: {ref_pai}) atualizado. ---")

        # --- 7. Commit Final ---
        db.commit()

        return {"status": "Atualização de contato e responsáveis concluída com sucesso"}

    except Exception as e:
        # MUITO IMPORTANTE: Em caso de erro, desfaz as alterações.
        db.rollback()
        print("---------------------------------")
        print(f"ERRO AO EXECUTAR QUERY FINAL: {e}")
        traceback.print_exc()
        print("---------------------------------")
        return None


def put_aluno_qse(db: Session, formulario: dict, cpf: int, data_nascimento: str) -> Dict[str, Any] | None:
    """
    Função para inserir os dados do questionário socioeconômico no banco de dados.
    """
    cpf_int = int(cpf)

    data_obj_str = datetime.strptime(
        data_nascimento, '%d/%m/%Y').strftime('%Y-%m-%d')

    try:
        # --- 1. INSERT na tabela QSE_ALUNOS ---
        # Subquery para buscar o REF_ALUNO
        subquery_ref_aluno = f"""
            (SELECT A000 FROM ACAD_ALUNOS WHERE A003 = '{cpf_int}' AND A004 = '{data_obj_str}')
        """
        # Subquery para buscar o REF_PERIODO
        subquery_ref_periodo = """
            (SELECT REFERENCIAL FROM ACAD_PERIODOS p WHERE P.REF_PERIODO_ANTERIOR =(SELECT VALOR FROM AAC_PARAMETROS WHERE PARAMETRO = 'PERIODO'))
        """
        # Monta o INSERT para QSE_ALUNOS
        insert_qse_alunos_sql = text(f"""
            INSERT INTO QSE_ALUNOS (REF_ALUNO, PONTOS, NIVEL, REF_PERIODO)
            VALUES ({subquery_ref_aluno}, NULL,
                    NULL, {subquery_ref_periodo})
            RETURNING REFERENCIAL;
        """)
        # Executa o insert e obtém o referencial retornado
        result = db.execute(insert_qse_alunos_sql)
        ref_ponto_aluno = result.scalar_one()
        print(
            f"Inserido em QSE_ALUNOS com o referencial: {ref_ponto_aluno}")
        # --- 2. INSERTS na tabela QSE_VALOR_ALUNO ---
        # Processa qseGrau
        if 'qseGrau' in formulario:
            for grau in formulario['qseGrau']:
                if (grau['selecionado']):
                    ref_tipo_grau = grau['referencial']
                    # Subquery para buscar os pontos
                    subquery_pontos_grau = f"(SELECT VALOR FROM QSE_GRAUS WHERE REFERENCIAL = {ref_tipo_grau})"
                    insert_grau_sql = text(f"""
                        INSERT INTO QSE_VALOR_ALUNO (REF_PONTO_ALUNO, TIPO, REF_TIPO, PONTOS, VALOR)
                        VALUES ({ref_ponto_aluno}, 'G', {ref_tipo_grau},
                                {subquery_pontos_grau}, 1);
                    """)
                    db.execute(insert_grau_sql)
                    print(f"Inserido qseGrau para o ref_tipo: {ref_tipo_grau}")
        # Processa qsePonto
        if 'qsePonto' in formulario:
            for ponto in formulario['qsePonto']:
                ref_tipo_ponto = ponto['referencial']
                valor_selecionado = ponto['valor_selecionado']
                coluna_pontos = f"QT_{valor_selecionado}"
                # Subquery para buscar os pontos
                subquery_pontos_ponto = f"(SELECT {coluna_pontos} FROM QSE_PONTOS WHERE REFERENCIAL = {ref_tipo_ponto})"
                insert_ponto_sql = text(f"""
                    INSERT INTO QSE_VALOR_ALUNO (REF_PONTO_ALUNO, TIPO, REF_TIPO, PONTOS, VALOR)
                    VALUES ({ref_ponto_aluno}, 'V', {ref_tipo_ponto}, {
                    subquery_pontos_ponto}, {valor_selecionado});
                """)
                db.execute(insert_ponto_sql)
                print(
                    f"Inserido qsePonto para o ref_tipo: {ref_tipo_ponto}")
        # Processa qseServidor
        if 'qseServidor' in formulario:
            for servidor in formulario['qseServidor']:
                ref_tipo_servidor = servidor['referencial']
                checked = servidor['checked']
                coluna_pontos = 'VALOR_SIM' if checked else 'VALOR_NAO'
                valor = 1 if checked else 0  # Exemplo, ajuste se necessário
                # Subquery para buscar os pontos
                subquery_pontos_servidor = f"(SELECT {coluna_pontos} FROM QSE_SERVIDOR WHERE REFERENCIAL = {ref_tipo_servidor})"
                insert_servidor_sql = text(f"""
                    INSERT INTO QSE_VALOR_ALUNO (REF_PONTO_ALUNO, TIPO, REF_TIPO, PONTOS, VALOR)
                    VALUES ({ref_ponto_aluno}, 'S', {ref_tipo_servidor}, {
                    subquery_pontos_servidor}, {valor});
                """)
                db.execute(insert_servidor_sql)
                print(
                    f"Inserido qseServidor para o ref_tipo: {ref_tipo_servidor}")
        # Efetiva as transações no banco de dados
        db.commit()
        print("\nTodos os dados foram inseridos com sucesso!")
        return bool(1)
    except Exception as e:
        # Em caso de erro, desfaz as alterações
        db.rollback()
        print(f"\nOcorreu um erro: {e}")
        print("As transações foram revertidas (rollback).")
        return None
