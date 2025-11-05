# Usa uma imagem base Python
FROM python:3.10-slim

# Define o diretório de trabalho no contêiner
WORKDIR /app

# ---- NOVO ----
# Instala a biblioteca cliente do Firebird a nível de sistema
# O 'fdb' (pacote Python) precisa disso para se conectar.
RUN apt-get update && \
    apt-get install -y libfbclient2 && \
    rm -rf /var/lib/apt/lists/*
# ---- FIM DO NOVO ----

# Copia o arquivo de requisitos e instala as dependências
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copia o restante do código da aplicação
COPY . .

# Expõe a porta que o backend usará (ex: 5000 para Flask)
EXPOSE 5000

# O comando para rodar a aplicação é definido no docker-compose
