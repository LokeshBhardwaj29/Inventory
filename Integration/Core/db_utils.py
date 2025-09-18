import mysql.connector
from Integration import app
import logging
import logging.config

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
file_handler = logging.FileHandler('app.log')
formatter = logging.Formatter('%(asctime)s:%(module)s:%(lineno)d:%(levelname)s:%(message)s')
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)


class MySQlClient:

    def __init__(self):

        self.users = mysql.connector.connect(host=app.config['DB_HOST'],
                                     database=app.config['DB_NAME'],
                                     user=app.config['DB_USER'],
                                     password=app.config['DB_PASSWORD'])


        if self.users:
            self.users.autocommit = True
            self.cursor = self.users.cursor(dictionary= True)
        else:
            raise Exception('Unable to make users to Mysql database')


    def execute_insert_query(self, query):

        try:
            if self.cursor:
                self.cursor.execute(query)
                self.users.commit()
                return self.cursor.lastrowid
        except Exception as e:
            logger.info('Unable to exeute Query : {}'.format(query))
            raise e

    def execute_insert_query_params(self, query, params):
        try:
            if self.cursor:
                self.cursor.execute(query, params)
                self.users.commit()
                return self.cursor.rowcount
        except Exception as e:
            logger.info('Unable to exeute Query : {}'.format(query))
            raise e


    def execute_select_query(self, query):
        try:
            if self.cursor:
                self.cursor.execute(query)
                result = self.cursor.fetchall()
                return result
        except Exception as e:
            logger.info('Unable to exeute Query'.format(query))
            raise e

    def execute_select_query_params(self, query, params):
        try:
            if self.cursor:
                self.cursor.execute(query,params)
                result = self.cursor.fetchall()
                return result
        except Exception as e:
            logger.info('Unable to exeute Query'.format(query))
            raise e
    
    def execute_update_query(self, query):
        try:
            if self.cursor:
                self.cursor.execute(query)
                self.users.commit()
                return self.cursor.lastrowid  # Return True if the update was successful
        except Exception as e:
            logger.info('Unable to execute update Query : {}'.format(query))
            raise e
        return False  # Return False if the update failed

        
    def execute_update_query_params(self, query, params):
        try:
            if self.cursor:
                self.cursor.execute(query, params)
                self.users.commit()
                return self.cursor.rowcount 
        except Exception as e:
            logger.info('Unable to exeute update Query : {}'.format(query))
            raise e

    def is_connected(self):
        if self.users:
            return self.users.is_connected()


    def close(self):
        if self.users:
            self.cursor.close()
            self.users.close()



