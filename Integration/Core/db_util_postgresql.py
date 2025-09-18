import psycopg2 # it used to connect PostgreSql database 
import logging
import logging.config
from psycopg2.extras import RealDictCursor

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
file_handler = logging.FileHandler('app.log')
formatter = logging.Formatter('%(asctime)s:%(module)s:%(lineno)d:%(levelname)s:%(message)s')
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)

class PostgreSQLClient:

    def __init__(self, db_host,db_name,db_user,db_password,db_port=5432):
        self.db_host = db_host
        self.db_name = db_name
        self.db_user = db_user
        self.db_password = db_password
        self.db_port = db_port

        try:
            self.connection = psycopg2.connect(
                host = self.db_host,
                database = self.db_name,
                user = self.db_user,
                password = self.db_password,
                port = self.db_port
            )
            self.connection.autocommit = True
            self.cursor = self.connection.cursor(cursor_factory = RealDictCursor)
            logger.info("PostgreSQL connection established successfully.")
        except Exception as e:
            logger.error(f"Failed to connect to PostGreSQL:{e}")
            raise e
    
    def execute_insert_query(self,query):
        try:
            if self.cursor:
                self.cursor.execute(query)
                return self.cursor.rowcount
        except Exception  as e:
            logger.error(f"Unable to execute query: {query}")
            raise e
    
    def execute_insert_query_params(self,query,params):
        try:
            if self.cursor:
                self.cursor.execute(query,params)
                return self.cursor.rowcount
        except Exception as e:
            logger.error(f":Unable to execute query: {query} with params :{params}")
            raise e
    
    def execute_select_query(self,query):
        try:
            if self.cursor:
                self.cursor.execute(query)
                return self.cursor.fetchall()
        except Exception as e :
            logger.error(f"Unable to execute query: {query}")
            raise e
        
    def execute_select_query_params(self,query,params):
        try:
            if self.cursor:
                self.cursor.execute(query,params)
                return self.cursor.fetchall()
        except Exception as e :
            logger.error(f"Unable to execute query: {query} with params: {params}")
            raise e
    
    def execute_update_query(self,query):
        try:
            if self.cursor:
                self.cursor.execute(query)
                self.connection.commit()
                return self.cursor.rowcount
        except Exception as e:
            logger.error(f"Unable to execute query: {query}")
            raise e
        
    def execute_update_query_params(self,query,params):
        try:
            if self.cursor:
                self.cursor.execute(query,params)
                self.connection.commit()
                return self.cursor.rowcount
        except Exception as e:
            logger.error(f"Unable to execute query: {query} with params: {params}")
            raise e
        
    def execute_stored_procedure_with_cursor(self, proc_name, cursor_name="dynamic_cursor", params=None):
   
        try:
            if self.cursor:
                self.cursor.execute("BEGIN;")
                if params:
                    self.cursor.execute(f"CALL {proc_name}(%s, %s);", (params[0], cursor_name))
                else:
                    self.cursor.execute(f"CALL {proc_name}(%s);", (cursor_name,))
                self.cursor.execute(f"FETCH ALL FROM {cursor_name};")
                result_set = self.cursor.fetchall()
                self.cursor.execute(f"CLOSE {cursor_name};")
                self.cursor.execute("COMMIT;")
                return result_set
        except Exception as e:
            self.cursor.execute("ROLLBACK;")
            logger.error(f"Error executing stored procedure {proc_name} with cursor: {e}")
            raise e
    
    
    def execute_stored_procedure_with_out_params(self, proc_name, params):
        try:
            # Generate placeholders like: %s, %s, ...
            param_placeholders = ', '.join(['%s'] * len(params))
            call_statement = f"CALL {proc_name}({param_placeholders})"

            self.cursor.execute(call_statement, params)
            self.connection.commit()

            # If your procedure returns something in OUT param (adjust this if needed)
            return params[0]  # or just return True / project_code as needed
        except Exception as e:
            logger.error(f"Error executing stored procedure {proc_name}: {e}")
            self.connection.rollback()
            raise e





    









    '''def execute_stored_procedure_with_out_params(self, proc_name, params):
        try:
            params.append(None)
            param_placeholders = ', '.join(['%s'] * len(params))  
            call_statement = f"CALL {proc_name}({param_placeholders})"  
            self.cursor.execute(call_statement, params)


            result_project_code = params[-1]
            return result_project_code
        except Exception as e:
            logger.error(f"Error executing stored procedure {proc_name}: {e}")
            raise e'''

    def execute_stored_procedure(self, proc_name, params=None):

        try:
            if params:
                param_placeholders = ', '.join(['%s'] * len(params))
                query = f"CALL {proc_name}({param_placeholders});"
                self.cursor.execute(query, params)
            else:
                query = f"CALL {proc_name}();"
                self.cursor.execute(query)
                self.connection.commit()
        except Exception as e:
            logger.error(f"Error executing stored procedure {proc_name}: {e}")
            raise e

    def is_connected(self):
        try:
            if self.connection:
                return self.connection.close == 0
        except Exception as e:
            logger.error(f"Error checking cnnection: {e}")
            return False
        
    def close(self):
        try:
            if self.cursor:
                self.cursor.close()
            if self.connection:
                self.connection.close()
                logger.info("PostgreSQl connection closed ")
        except Exception as e :
            logger.error(f"Error while closing connection : {e}")
            raise e