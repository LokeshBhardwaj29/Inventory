class GenesisConfig(object):   
    PORT_NUMBER = 5001
    DB_HOST = 'localhost'
    DB_NAME = ''
    DB_USER = 'root'
    DB_PASSWORD = ''
    AUTHENTICATION_LOG_FILE = 'authentication.log'
    USERS_LOG_FILE = 'users.log'

class DevConfig(GenesisConfig):
    PORT_NUMBER = 5001
    DB_HOST = 'localhost'
    DB_NAME = 'seci_uret'
    DB_USER = 'root'
    DB_PASSWORD = 'password123#'
    AUTHENTICATION_LOG_FILE = 'authentication.log'
    USERS_LOG_FILE = 'users.log'
    POOL_LOG_FILE = 'pool.log'
    ROLES_LOG_FILE = 'role.log'
    JWT_SECRET_KEY = "E910A293A5E6CB"
    INVENTORY_ADMIN_LOG_FILE = 'inventory_admin.log'
    SAP_API_URL = "http://erpdashboard.seci.co.in:50002/RESTAdapter/InventoryModule"
    SAP_USERNAME = 'hbtpo1'
    SAP_PASSWORD = 'Welcome@123'


class QAConfig(GenesisConfig):
    PORT_NUMBER = 5001
    DB_HOST = 'localhost'
    DB_NAME = ''
    DB_USER = 'root'
    DB_PASSWORD = ''

class ProdConfig(GenesisConfig):
    PORT_NUMBER = 5001
    DB_HOST = 'localhost'
    DB_NAME = ''
    DB_USER = 'root'
    DB_PASSWORD = ''

# TEMPLATES
class emailConfig(GenesisConfig):
    ADD_USER = 'create_user.html'
    UPDATE_USER = 'update_user.html'
    REQUISITION_STATUS = 'status_requisition.html'
    REQUISITION_APPLY = 'apply_requisition.html'
    REQUISITION_STATUS = 'inventory_request.html'

# SMTP DETAILS
    MAIL_SERVER = 'smtp.gmail.com'
    MAIL_PORT = 587
    MAIL_USE_TLS = True
    MAIL_USERNAME = 'ssharma981932@gmail.com'
    MAIL_PASSWORD = 'raptahgnxwctqudn'
    