import secrets, logging
from logging.handlers import RotatingFileHandler
from .auth import register_auth_routes
from pathlib import Path
from flask import Flask
from .forum import register_routes
from .database import setup_database


def create_app(test_config=None):
    app = Flask(__name__)
    app.secret_key = secrets.token_hex(16)

    #Configure the database location
    app.config['DATABASE'] = 'database/gameforum.db'

    #Allow tests to use a separate database
    if test_config is not None:
        app.config.update(test_config)

    #Ensure the database folder exists
    Path(app.config['DATABASE']).parent.mkdir(exist_ok=True)

    #Configure security logging
    if not app.testing:
        log_folder = Path(__file__).resolve().parent.parent/ 'logs'
        log_folder.mkdir(exist_ok=True)

        #prevent duplicate logging handlers
        if not any(isinstance(handler, RotatingFileHandler)
                   for handler in app.logger.handlers):
            file_handler = RotatingFileHandler(
                log_folder / 'security.log',
                maxBytes = 1048576, #1 MB
                backupCount = 3, #retains 3 previous log files
                encoding = 'utf-8'
            )
            file_handler.setFormatter(logging.Formatter(
                '%(asctime)s - %(levelname)s - %(message)s'
            ))
            app.logger.addHandler(file_handler)

        app.logger.setLevel(logging.INFO)
        app.logger.info('GameForum app started.')

    with app.app_context():
        setup_database()

    register_routes(app)
    register_auth_routes(app)

    return app
