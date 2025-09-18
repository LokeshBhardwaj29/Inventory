import logging
from Integration.Core.db_utils import MySQlClient
from Integration import app
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
file_handler = logging.FileHandler(app.config["USERS_LOG_FILE"])
formatter = logging.Formatter('%(asctime)s:%(module)s:%(levelname)s:%(message)s')
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)

def select_connection_list():
    db_client = MySQlClient() 
    try: 
        sql_query = "select * from connectionslist"
        result = db_client.execute_select_query(sql_query)
        return result
    except Exception as e:
        logger.info(f'Unable to select  from connectionslist table: \n {e}')
    
    db_client.close()


def select_all_connections(username):
    db_client = MySQlClient()
    try:
        sql_query = """ 
                    SELECT * from connections
                    
                    """
        result = db_client.execute_select_query(sql_query.format(username))
        return result
    except Exception as e:
        logger.info(f'Unable to select from connections table: \n {e}')

    db_client.close()


def insert_connection(name, user_id, connection_list_id,setup_params_meta):
    db_client = MySQlClient()
    try:
        sql_query = "insert into connections (name, user_id, connection_list_id, setup_params_meta) values ('" + name + "', " + str(
            user_id) + ", " + str(connection_list_id) + ", '" + setup_params_meta + "');"
        result = db_client.execute_insert_query(sql_query)
        return result
    except Exception as e:
        logger.info(f'Unable to insert users into connections table: \n {e}')
    db_client.close()
