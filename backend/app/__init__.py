from flask import Flask
from flask_cors import CORS


def create_app():
    """
    Função 'Factory' para criar e configurar a aplicação Flask.
    """
    app = Flask(__name__)
    CORS(app, resources={
         r"/*": {"origins": ["http://localhost:3000",
                             "http://192.168.3.71:3000"],
                 # <-- ADICIONE allow_headers AQUI!}})
                 "allow_headers": ["Content-Type", "X-Client-ID"]
                 }
         })
    # Configurações podem ser carregadas aqui, se necessário
    # ex: app.config.from_object('app.core.config.Settings')

    # Importa e registra a rota (Blueprint)
    from .routers import verificar
    app.register_blueprint(verificar.bp)
    from .routers import contatosAluno
    app.register_blueprint(contatosAluno.bp)
    from .routers import qseValores
    app.register_blueprint(qseValores.bp)
    from .routers import updateContatos
    app.register_blueprint(updateContatos.bp)
    from .routers import updateQse
    app.register_blueprint(updateQse.bp)
    from .routers import cliente
    app.register_blueprint(cliente.bp)

    @app.route('/')
    def health_check():
        """Rota básica para verificar se a API está no ar."""
        return "API no ar!"

    return app
