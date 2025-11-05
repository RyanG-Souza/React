from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session
# 💡 Novo Importe
from sqlalchemy.engine import URL
from app.core.config import settings

# --- Configurações Assumidas em app.core.config ou settings ---
# settings.py:
# DB_USER = "SYSDBA"
# DB_PASS = "Perro028"
# DB_HOST = "host.docker.internal" # Ou "localhost" se não estiver usando Docker
# DB_PORT = 3050
# CLIENT_DB_MAPPING = {
#     "pmposse": "//data/pmposse/EDUCWEB.FDB",
#     "cliente_b": "//data/cliente_b/EDUCWEB.FDB",
# }
# ---------------------------------------------------------------


def get_scoped_db_session(client_id: str):
    """
    Cria e retorna um objeto scoped_session do SQLAlchemy, 
    usando URL.create para a conexão específica do cliente.
    """
    client_id_lower = client_id.lower()

    # 1. Obter o caminho específico do banco de dados (o 'database' ou 'db_name' no Firebird)
    db_path = '//data/'+client_id_lower+'/EDUCWEB.FDB'

    # 2. Construir o objeto URL com os componentes
    database_url_object = URL.create(
        drivername="firebird+fdb",  # Driver correto para Firebird
        username=settings.DB_USER,
        password=settings.DB_PASS,
        host=settings.DB_HOST,
        port=settings.DB_PORT,
        # O 'database' no Firebird é o caminho completo do arquivo
        database=db_path
    )

    # 3. Cria a ENGINE para este cliente a partir do objeto URL
    engine = create_engine(
        database_url_object,  # Passamos o objeto URL aqui
        echo=True,
        connect_args={
            # Este argumento é específico do Firebird e do driver FDB
            'charset': 'WIN1252'
        }
    )

    # 4. Cria a Fábrica de Sessões
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    # 5. Cria e retorna a scoped_session
    return scoped_session(SessionLocal)
