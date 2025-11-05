# Imports normais
from sqlalchemy.orm import Session, aliased
from sqlalchemy import select, and_, text, create_engine
from typing import Dict, Any
from app.db.models import Cliente
from datetime import datetime
import traceback
import json


def get_cliente_info(db: Session):

    query_complexa = select(
        Cliente.foto,
        Cliente.nome
    )

    try:
        result = db.execute(query_complexa)
        cliente = result.mappings().first()

        if cliente:
            print("--- SUCESSO: Cliente encontrado! ---")
        else:
            print("--- FALHA: Cliente não encontrado. ---")

        return cliente

    except Exception as e:
        print("---------------------------------")
        print(f"ERRO AO EXECUTAR QUERY FINAL:")
        traceback.print_exc()
        print("---------------------------------")
        return None
