import os
from dotenv import load_dotenv

# Carrega as variáveis do arquivo .env (ex: DATABASE_URL)
load_dotenv()

# Importa a função que cria nossa aplicação Flask
from app import create_app

# Pega o nome da pasta 'app' como o nome do módulo
app_dir = os.path.dirname(os.path.abspath(__file__))
app_package_dir = os.path.join(app_dir, 'app')

app = create_app()

if __name__ == "__main__":
    # O host '0.0.0.0' faz o app ser acessível de fora do contêiner Docker
    app.run(host="0.0.0.0", port=5000, debug=True)
