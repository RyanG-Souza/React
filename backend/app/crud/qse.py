# Imports normais
from sqlalchemy.orm import Session, aliased
from sqlalchemy import select, text
from app.db.models import QseGraus, QsePontos, QseServidor, QseValorAluno, QseAluno, Aluno
from datetime import datetime
import traceback


def get_qse_info(db: Session, cpf: int, data_nascimento: str):
    cpf_int = int(cpf)
    # Formata a data para 'YYYY-MM-DD' (padrão SQL/Firebird para comparação)
    data_obj_str = datetime.strptime(
        data_nascimento, '%d/%m/%Y').strftime('%Y-%m-%d')

    sql_query = text("""
        SELECT
            q.NOME,q.REFERENCIAL,
            IIF(qv_aluno.REF_TIPO IS NOT NULL, true,false) AS selecionado
        FROM
            QSE_GRAUS q
        LEFT JOIN (
            SELECT
                qv.REF_TIPO
            FROM
                QSE_VALOR_ALUNO qv
            INNER JOIN
                qse_alunos qa ON qa.REFERENCIAL = qv.REF_PONTO_ALUNO
            INNER JOIN
                acad_alunos a ON a.A000 = qa.REF_ALUNO
            WHERE
                qv.TIPO = 'G'
                AND a.A003 = :cpf_param  -- Parâmetro para CPF
                AND a.A004 = :data_nasc_param -- Parâmetro para Data de Nascimento
        ) qv_aluno ON qv_aluno.REF_TIPO = q.REFERENCIAL
        ORDER BY
            q.REFERENCIAL
    """)
    try:
        result = db.execute(sql_query, {
            'cpf_param': cpf_int,
            'data_nasc_param': data_obj_str
        })
        qseGraus = result.mappings().all()
        if qseGraus:
            print("--- SUCESSO: qseGraus encontrado! ---")
            # ESSA É A LINHA CHAVE!
            qseGraus_dicts = [dict(row) for row in qseGraus]
        else:
            print("--- FALHA: qseGraus não encontrado. ---")
    except Exception as e:
        print("---------------------------------")
        print(f"ERRO AO EXECUTAR QUERY FINAL:")
        traceback.print_exc()
        print("---------------------------------")
        return None

    # A query original, agora com os tipos corretos e sem o cast()
    sql_query = text("""
        SELECT
            q.NOME,q.REFERENCIAL,
            IIF(qv_aluno.VALOR IS NOT NULL, qv_aluno.VALOR, 0) AS VALOR_SELECIONADO
        FROM
            QSE_PONTOS q
        LEFT JOIN (
            SELECT
                qv.REF_TIPO,
                qv.VALOR
            FROM
                QSE_VALOR_ALUNO qv
            INNER JOIN
                qse_alunos qa ON qa.REFERENCIAL = qv.REF_PONTO_ALUNO
            INNER JOIN
                acad_alunos a ON a.A000 = qa.REF_ALUNO
            WHERE
                qv.TIPO = 'V'
                AND a.A003 = :cpf_param  -- Parâmetro para CPF
                AND a.A004 = :data_nasc_param -- Parâmetro para Data de Nascimento
        ) qv_aluno ON qv_aluno.REF_TIPO = q.REFERENCIAL
        ORDER BY
            q.REFERENCIAL
    """)
    try:
        result = db.execute(sql_query, {
            'cpf_param': cpf_int,
            'data_nasc_param': data_obj_str
        })
        qsePonto = result.mappings().all()
        if qsePonto:
            print("--- SUCESSO: QsePontos encontrado! ---")
            # ESSA É A LINHA CHAVE!
            qsePonto_dicts = [dict(row) for row in qsePonto]
        else:
            print("--- FALHA: QsePontos não encontrado. ---")
    except Exception as e:
        print("---------------------------------")
        print(f"ERRO AO EXECUTAR QUERY FINAL:")
        traceback.print_exc()
        print("---------------------------------")
        return None

    sql_query = text("""
        SELECT
            q.NOME,q.REFERENCIAL,
            IIF(qv_aluno.VALOR IS NOT NULL, true, false) AS checked
        FROM
            QSE_SERVIDOR q
        LEFT JOIN (
            SELECT
                qv.REF_TIPO,
                qv.VALOR
            FROM
                QSE_VALOR_ALUNO qv
            INNER JOIN
                qse_alunos qa ON qa.REFERENCIAL = qv.REF_PONTO_ALUNO
            INNER JOIN
                acad_alunos a ON a.A000 = qa.REF_ALUNO
            WHERE
                qv.TIPO = 'V'
                AND a.A003 = :cpf_param  -- Parâmetro para CPF
                AND a.A004 = :data_nasc_param -- Parâmetro para Data de Nascimento
        ) qv_aluno ON qv_aluno.REF_TIPO = q.REFERENCIAL
        ORDER BY
            q.REFERENCIAL
    """)
    try:
        result = db.execute(sql_query, {
            'cpf_param': cpf_int,
            'data_nasc_param': data_obj_str
        })
        qseServidor = result.mappings().all()
        if qseServidor:
            print("--- SUCESSO: qseServidor encontrado! ---")
            # ESSA É A LINHA CHAVE!
            qseServidor_dicts = [dict(row) for row in qseServidor]
        else:
            print("--- FALHA: qseServidor não encontrado. ---")
    except Exception as e:
        print("---------------------------------")
        print(f"ERRO AO EXECUTAR QUERY FINAL:")
        traceback.print_exc()
        print("---------------------------------")
        return None

    retorno = {'qseServidor': qseServidor_dicts,
               'qsePonto': qsePonto_dicts,
               'qseGrau': qseGraus_dicts}
    return retorno
