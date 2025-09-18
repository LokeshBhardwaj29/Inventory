from datetime import datetime
import logging
from Integration.Core.db_utils import MySQlClient
from Integration import app
from Integration.Core.user_type_enum import UserType
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
file_handler = logging.FileHandler(app.config["USERS_LOG_FILE"])
formatter = logging.Formatter('%(asctime)s:%(module)s:%(levelname)s:%(message)s')
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)


def check_username_exists(username):
    db_client = MySQlClient() 
    try: 
        sql_query = "select * from users where username = '{}' "
        return db_client.execute_select_query(sql_query.format(username))
    except Exception as e:
        logger.error(f'Unable to check username for user creation with username: {username} \n {e}')
        return str(e)
    finally:
        if db_client.is_connected():
            db_client.close()

def insert_users(username, email, password , role_id , created_by, is_active, companyName,
                    acronym, address, gstin, designation, mobile, personName):
    db_client = MySQlClient()
    try:
        sql_query =""" INSERT INTO users (username, email, password, role_id , created_at, created_by,
                        is_active, is_deleted, name_of_company, acronym_of_company, address_of_company,
                        GSTIN, designation, mobile_no, name_of_person)
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) """
        params = (username, email, password, role_id, datetime.now(), created_by, is_active, 0, 
                  companyName, acronym, address, gstin, designation, mobile, personName)
        return db_client.execute_insert_query_params(sql_query,params) 
    except Exception as e:
        logger.error(f'Unable to insert data into users table: \n {e}')
        return str(e)
    finally:
        if db_client.is_connected():
            db_client.close()
 

def update_users(username, email, role_id, modified_by, is_active, companyName,
                 acronym, address, gstin, designation, mobile, personName, id):
    db_client = MySQlClient()
    try:
        sql_query = """
            UPDATE users 
            SET username = %s, email = %s, role_id = %s, modified_at = %s , 
            modified_by = %s, is_active = %s, name_of_company = %s, acronym_of_company = %s,
            address_of_company = %s, GSTIN = %s, designation = %s, mobile_no = %s, name_of_person = %s
            WHERE id = %s
        """
        params = (username, email, role_id, datetime.now(), modified_by, is_active,
                  companyName, acronym, address, gstin, designation, mobile, personName, id)
        return db_client.execute_update_query_params(sql_query, params)

    except Exception as e:
        logger.error(f'Unable to update data in users table: \n {e}')
        return str(e)
    finally:
        if db_client.is_connected():
            db_client.close()


def select_users(id, role_id):
    db_client = MySQlClient() 
    try: 

        # if role_id == UserType.SuperAdmin.value or role_id == UserType.User.value:
        #     id = 'NULL'
        # sql_query = """select usr.id, usr.username, usr.email,DATE_FORMAT(usr.created_at, '%d-%m-%Y')  as created_at,creator.username AS created_by,
        #                 r.name as role_name, r.id as role_id,usr.is_active, usr.is_deleted, usr.name_of_company, usr.acronym_of_company,
        #                 usr.address_of_company, usr.GSTIN, usr.designation, usr.mobile_no, usr.name_of_person from users usr
        #                 INNER JOIN role r on r.id = usr.role_id 
        #                 INNER JOIN users creator ON creator.id = usr.created_by
        #                 where usr.role_id !=1 and  case WHEN {} IS NOT NULL THEN usr.created_by = {} ELSE 1 END  order by usr.created_at desc; """

        # SQL queries
        loggedinuserid = id  

        set_user_id_query = "SET @loggedinuserid = %s;"
        set_role_id_query = "SET @loggedin_user_role = (SELECT role_id FROM users WHERE id = @loggedinuserid);"
        main_query = """
        select usr.id, usr.username, usr.email,DATE_FORMAT(usr.created_at, '%d-%m-%Y')  as created_at,
        creator.username AS created_by,r.name as role_name, r.id as role_id,usr.is_active, usr.is_deleted, 
        usr.name_of_company, usr.acronym_of_company,usr.address_of_company, usr.GSTIN, usr.designation,
        usr.mobile_no, usr.name_of_person FROM users usr
        LEFT JOIN users creator ON usr.created_by = creator.id
        INNER JOIN role r on r.id = usr.role_id
        WHERE 
            (
                @loggedin_user_role = 1 AND usr.role_id != 1
            )
            OR 
            (
                @loggedin_user_role != 1 AND usr.role_id = 5 AND (usr.created_by = (SELECT id FROM users WHERE role_id = 1 LIMIT 1) OR usr.created_by = @loggedinuserid)
            );
        """
        db_client.execute_select_query_params(set_user_id_query, (loggedinuserid,))
        db_client.execute_select_query_params(set_role_id_query,())
        result =  db_client.execute_select_query_params(main_query, ())
        return result
    except Exception as e:
        logger.error(f'Unable to select data from users table: \n {e}')
        return str(e)
    finally:
        if db_client.is_connected():
            db_client.close()


def action(isActive, delete, id):
    db_client = MySQlClient()
    try:
        if isinstance(id, list):
            ids = ','.join(map(str, id))
        else:
            ids = str(id)
        if isActive:
            sql_query_get = "select * from users where id = {}"
            response = db_client.execute_select_query(
                sql_query_get.format(ids))
            is_active = response[0].get('is_active')
            if is_active:
                sql_query = "update users set is_active = 0 where id in ({})"
                db_client.execute_update_query(sql_query.format(ids))
                return True
            else:
                sql_query = "update users set is_active = 1 where id in ({})"
                db_client.execute_update_query(sql_query.format(ids))
                return True
        elif delete:
            sql_query = "update users set is_deleted = 1 where id in ({})"
            db_client.execute_update_query(sql_query.format(ids))
            return True
    except Exception as e:
        logger.error(f'Unable to delete user id {id} \n {e}')
        return str(e)
    finally:
        if db_client.is_connected():
            db_client.close()
    return False


def users_profile(id, role_id):
    db_client = MySQlClient() 
    try: 
        sql_query = """ select id, username, email, role_id, is_active, name_of_company, acronym_of_company, address_of_company, GSTIN, designation, mobile_no, name_of_person from users where id = %s and role_id = %s"""
        result = db_client.execute_select_query_params(sql_query, (id, role_id))
        return result[0]
    except Exception as e:
        logger.error(f'Unable to select users profile from table: \n {e}')
        return str(e)
    finally:
        if db_client.is_connected():
            db_client.close()


def select_employees( ):
    db_client = MySQlClient() 
    try: 

        sql_query = """select usr.id, usr.username, usr.email,DATE_FORMAT(usr.created_at, '%d-%m-%Y')  as created_at,creator.username AS created_by,
                        r.name as role_name, r.id as role_id,usr.is_active, usr.is_deleted, usr.name_of_company, usr.acronym_of_company,
                        usr.address_of_company, usr.GSTIN, usr.designation, usr.mobile_no, usr.name_of_person, usr.emp_code from users usr
                        INNER JOIN role r on r.id = usr.role_id 
                        INNER JOIN users creator ON creator.id = usr.created_by
                        where usr.role_id !=6 and usr.product = 2 order by usr.created_at desc;"""

 
        result =  db_client.execute_select_query(sql_query)
        print(result)
        return result
    except Exception as e:
        logger.error(f'Unable to select data from users table: \n {e}')
        return str(e)
    finally:
        if db_client.is_connected():
            db_client.close()

