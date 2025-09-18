from datetime import datetime
import logging
from Integration.Core.db_utils import MySQlClient
from Integration import app
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
file_handler = logging.FileHandler(app.config["ROLES_LOG_FILE"])
formatter = logging.Formatter('%(asctime)s:%(module)s:%(levelname)s:%(message)s')
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)


def select_roles():
    db_client = MySQlClient() 
    try: 
        sql_query = "select * from role where productid=1"
        return db_client.execute_select_query(sql_query)
    except Exception as e:
        logger.error(f'Unable to select role data from role table: \n {e}')
        return str(e)
    finally:
        if db_client.is_connected():
            db_client.close()

# def insert_users(username, email, password , role_id , created_by, is_active ):
#     db_client = MySQlClient()
#     try:
#         sql_query =""" INSERT INTO users (username, email, password, role_id , created_at, created_by, is_active)
#                        VALUES (%s, %s, %s, %s, %s, %s, %s) """
#         params = (username, email, password, role_id,datetime.now(), created_by, is_active)
#         return db_client.execute_insert_query_params(sql_query,params) 
#     except Exception as e:
#         logger.error(f'Unable to insert data into users table: \n {e}')
#         return str(e)
#     finally:
#         if db_client.is_connected():
#             db_client.close()
 

# def update_users(email, password, role_id, modified_by, is_active, id):
#     db_client = MySQlClient()
#     try:
#         sql_query = """
#             UPDATE users 
#             SET email = %s, password = %s, role_id = %s, modified_at = %s , modified_by = %s, is_active = %s
#             WHERE id = %s
#         """
#         params = (email, password, role_id, datetime.now(), modified_by,is_active, id)

#         return  db_client.execute_update_query(sql_query, params)

#     except Exception as e:
#         logger.error(f'Unable to update data in users table: \n {e}')
#         return str(e)
#     finally:
#         if db_client.is_connected():
#             db_client.close()


# def select_users(id):
#     db_client = MySQlClient() 
#     try: 
#         sql_query = """select usr.id, usr.username, usr.email,DATE_FORMAT(usr.created_at, '%d-%m-%Y')  as created_at,creator.username AS created_by,
#                         r.name as role_name, r.id as role_id,usr.is_active from users usr
#                         INNER JOIN role r on r.id = usr.role_id 
#                         INNER JOIN users creator ON creator.id = usr.created_by
#                         where usr.role_id !=1 and  case WHEN %s IS NOT NULL THEN usr.created_by = %s ELSE 1 END  order by usr.created_at desc; """
#         return  db_client.execute_select_query_params(sql_query,(id,id))
#     except Exception as e:
#         logger.error(f'Unable to select data from users table: \n {e}')
#         return str(e)
#     finally:
#         if db_client.is_connected():
#             db_client.close()

