# app/core/config.py

from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Dict

# --- 1. Classe de Configuração Principal ---


class Settings(BaseSettings):
    # Configurações do Banco de Dados
    # Pydantic automaticamente converte a string do .env para o tipo Python (str, int)
    DB_USER: str
    DB_PASS: str
    DB_HOST: str
    DB_PORT: int  # Garantimos que a porta seja um inteiro

    # URL Base para a conexão Firebird (sem o caminho do arquivo .FDB)
    @property
    def BASE_DB_URL(self) -> str:
        """Cria a parte base da URL de conexão (drivername://user:pass@host:port)"""
        return f"firebird+fdb://{self.DB_USER}:{self.DB_PASS}@{self.DB_HOST}:{self.DB_PORT}"

    # Configuração Pydantic (v2) para carregar o .env
    model_config = SettingsConfigDict(
        # Especifica o arquivo a ser carregado (relativo ao local de execução do app)
        env_file=".env",
        # Opcional: Especifica a codificação
        env_file_encoding='utf-8',
        # Garante que as variáveis de ambiente (ex: DB_USER) tenham precedência sobre o .env
        extra='ignore',
    )


# 2. Instância Única de Configuração
# Esta instância carrega o .env e valida os tipos
settings = Settings()

# Exportamos ambos para uso em session_manager.py e outros módulos
