from datetime import datetime
import logging
import logging.config

from Integration import app
from Integration.Core.db_utils import MySQlClient

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
file_handler = logging.FileHandler(app.config['AUTHENTICATION_LOG_FILE'])
formatter = logging.Formatter('%(asctime)s:%(module)s:%(levelname)s:%(message)s')
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)

def check_username_password(username,password):
    db_client = MySQlClient() 
    try: 
        sql_query = "select id, username, email, role_id, is_active, is_deleted from users where binary username = '{}' and binary password = '{}'"
        result = db_client.execute_select_query(sql_query.format(username,password))
        return result
    except Exception as e:
        logger.info(f'Unable to check sign in data for user: {username} \n {e}')    
        return str(e)
    finally:
        if db_client.is_connected():
            db_client.close()


def save_user_login_history(session_id, user_id, ipaddress):
    db_client = MySQlClient()
    try:
        sql_query = "insert into users_login_history (ID, Users_ID, IP_Address) values(%s, %s,%s)"
        lastrowid  = db_client.execute_insert_query_params(sql_query,(session_id, user_id, ipaddress))
        return lastrowid 
    except Exception as e:
        logger.info(f'Unable to save user login history details for : {user_id} \n {e}')
        return str(e)
    finally:
        if db_client.is_connected():
            db_client.close()

def update_logout_time(id):
    db_client = MySQlClient()
    try:
        now = datetime.now()
        current_time = now.strftime('%Y-%m-%d %H:%M:%S')
        sql_query = "update users_login_history set Signout_time = %s where ID = %s"
        return db_client.execute_insert_query_params(sql_query, (current_time, id))
    except Exception as e:
        logger.info(f'Unable to update logout time:{id} \n {e}')
        return str(e)
    finally:
        if db_client.is_connected():
            db_client.close()


def resetPassword(id, oldPassword, newPassword):
    db_client = MySQlClient()
    try:
        sql_query = "update users set password = %s where password = %s and id = %s"
        params = (newPassword, oldPassword, id)
        return db_client.execute_update_query_params(sql_query, params)
    except Exception as e:
        logger.error(f'Unable to insert/modify tender record \n {e}')
        return str(e)
    finally:
        if db_client.is_connected():
            db_client.close()
