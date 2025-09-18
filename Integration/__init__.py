from flask import Flask, config
from flask_cors import CORS, cross_origin
import os
from flask_mail import Mail

from flask_jwt_extended import JWTManager

from config import DevConfig, emailConfig
from Integration import project

app = Flask(__name__)
app.config['JWT_SECRET_KEY'] = DevConfig.JWT_SECRET_KEY

# Initialize the JWTManager with your Flask app
jwt = JWTManager(app)

#Set up CORS
CORS(app, resources={r"/*": {"origins": "*"}})

# Set up SMTP settings
app.config['MAIL_SERVER'] = emailConfig.MAIL_SERVER
app.config['MAIL_PORT'] = emailConfig.MAIL_PORT
app.config['MAIL_USE_TLS'] = emailConfig.MAIL_USE_TLS
app.config['MAIL_USERNAME'] = emailConfig.MAIL_USERNAME
app.config['MAIL_PASSWORD'] = emailConfig.MAIL_PASSWORD

mail = Mail(app)


stage = os.environ.get('STAGE')
if stage is not None:
    if os.environ['STAGE'] == 'dev':
        app.config.from_object("config.DevConfig")
    elif os.environ['STAGE'] == 'qa':
        app.config.from_object("config.QAConfig")
    elif os.environ['STAGE'] == 'prod':
        app.config.from_object("config.ProdConfig")
else:
    app.config.from_object("config.DevConfig") 

task = os.environ.get('TASK')
from Integration.Authentication import authentication
from Integration.SuperAdmin import admin
from Integration.Admin import role,users
from Integration.Inventory import admin