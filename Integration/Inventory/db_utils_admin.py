from datetime import datetime
import logging
from Integration.Core.db_utils import MySQlClient
from Integration import app
from Integration.Core.request_status import RequestStatus
from Integration.Core.user_type_enum import UserType
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
file_handler = logging.FileHandler(app.config["INVENTORY_ADMIN_LOG_FILE"])
formatter = logging.Formatter('%(asctime)s:%(module)s:%(levelname)s:%(message)s')
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)
import pytz


def return_name_email(id):
    db_client = MySQlClient()
    try:
        sql_query = "select name_of_person, email from users where id = %s "
        response = db_client.execute_select_query_params(sql_query,(id,))
        name = response[0].get('name_of_person')
        email = response[0].get('email')
        return name, email
    except Exception as e:
        logger.error(
            f'Unable to check user details for user creation with id: {id} \n {e}')
        return str(e)
    finally:
        if db_client.is_connected():
            db_client.close()


def select_category_list():
    db_client = MySQlClient() 
    try: 
        sql_query = """SELECT * FROM category;"""
        result = db_client.execute_select_query(sql_query)
        return result
    except Exception as e:
        logger.info(f'Unable to select  from category table: \n {e}')
    
    db_client.close()

def save_inventory(item_name ,item_category ,total_quantity ,material_code , description, user_id ):
    db_client = MySQlClient()
    try:
        # Define the IST timezone
        ist = pytz.timezone('Asia/Kolkata')

        # Get the current time in IST
        current_time_ist = datetime.now(ist)
        sql_query = """ 
            INSERT INTO inventory (item_name ,
            item_category ,
            total_quantity ,
            material_code ,
            description,
            item_issued,
            item_left,
            added_by,
            added_on)
            VALUES (%s, %s, %s, %s, %s, 0, 0, %s, %s) 
        """
        params = (item_name ,item_category ,total_quantity ,material_code , description, user_id, current_time_ist)
        # Insert the record into the database
        result = db_client.execute_insert_query_params(sql_query, params)
        
        # Check if the insertion was successful
        if result:
            logger.info('Inventory successfully added to the database.')
        return result
    except Exception as e:
        logger.error(f'Unable to insert data into inventory table: \n{e}')
        return str(e)
    finally:
        if db_client.is_connected():
            db_client.close()


def update_inventory(item_name ,item_category ,total_quantity ,material_code , description, id ):
    db_client = MySQlClient()
    try:
        sql_query = """ 
            update inventory set item_name =%s  ,
            item_category = %s,
            total_quantity = %s ,
            material_code = %s,
            description = %s WHERE id = %s
        """
        params = (item_name ,item_category ,total_quantity ,material_code , description, id)

        result = db_client.execute_update_query_params(sql_query, params)
        
        # Check if the insertion was successful
        if result:
            logger.info('Inventory successfully updated in the database.')
        return result
    except Exception as e:
        logger.error(f'Unable to insert data into inventory table: \n{e}')
        return str(e)
    finally:
        if db_client.is_connected():
            db_client.close()

def select_inventory_list():
    db_client = MySQlClient() 
    try: 
        sql_query = """select inv.id, inv.item_name , 
inv.item_category as cat_id,
cat.name as item_category,
inv.total_quantity ,
inv.item_issued,
inv.item_left ,
inv.material_code ,
inv.description ,
inv.added_by,
inv.added_on from inventory inv LEFT JOIN category cat on inv.item_category= cat.id order by  inv.item_name"""
        result = db_client.execute_select_query(sql_query)
        return result
    except Exception as e:
        logger.info(f'Unable to select  from inventory table: \n {e}')
    
    db_client.close()

def make_inventory_request(item_id ,quantity_requested , reason, user_id ):
    db_client = MySQlClient()
    try:
        sql_query = """ 
                    INSERT INTO inventory_requests
                    (employee_id , item_id , number_of_items_requested , reason )
                    VALUES (%s, %s, %s, %s); 
        """
        params = (user_id, item_id ,quantity_requested , reason)
        # Insert the record into the database
        result = db_client.execute_insert_query_params(sql_query, params)
        
        # Check if the insertion was successful
        if result:
            logger.info('Inventory request successfully added to the database.')
        return result
    except Exception as e:
        logger.error(f'Unable to insert data into inventory requests table: \n{e}')
        return str(e)
    finally:
        if db_client.is_connected():
            db_client.close()

def make_inventory_request_by_admin(department, designation, empname, empcode, item_id ,quantity_requested , reason, user_id ):
    db_client = MySQlClient()
    try:
        sql_query = """ 
        INSERT INTO inventory_requests (
            empcode, empname, department, designation, 
            item_id, number_of_items_requested, reason, employee_type, requestbyadmin, status, approvedQuantity
        ) 
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s ); 
        """
        params = (empcode, empname, department, designation, item_id ,quantity_requested , reason, 1, user_id, 1, quantity_requested)

        result = db_client.execute_insert_query_params(sql_query, params)
        

        if result:
            logger.info('Inventory request by admin successfully added to the database.')
        return result
    except Exception as e:
        logger.error(f'Unable to insert inventory requests  by admin: \n{e}')
        return str(e)
    finally:
        if db_client.is_connected():
            db_client.close()



def delete_inventory_request(id):
    db_client = MySQlClient()
    try:
        sql_query = """ 
                    UPDATE inventory_requests SET request_modification_date = now() , is_deleted = 1 WHERE request_id = %s; 
                    """
        params = (id, )
        result = db_client.execute_update_query_params(sql_query, params)        
        if result:
            logger.info('Inventory request successfully deleted from the database.')
        return result
    except Exception as e:
        logger.error(f'Unable to delete data from inventory requests table: \n{e}')
        return str(e)
    finally:
        if db_client.is_connected():
            db_client.close()

def update_inventory_request(item_id ,quantity_requested , reason, user_id, id ):
    db_client = MySQlClient()
    try:
        sql_query = """ 
                    update inventory_requests
                    set employee_id = %s , item_id = %s , number_of_items_requested = %s , reason =%s, request_modification_date = now() where request_id = %s ; 
        """
        params = (user_id, item_id ,quantity_requested , reason, id)

        result = db_client.execute_update_query_params(sql_query, params)
        
        # Check if the insertion was successful
        if result:
            logger.info('Inventory request successfully updated in the database.')
        return result
    except Exception as e:
        logger.error(f'Unable to update data into inventory requests table: \n{e}')
        return str(e)
    finally:
        if db_client.is_connected():
            db_client.close()

def update_inventory_request_by_admin(department, designation, empname, empcode, item_id ,quantity_requested , reason, id ):
    db_client = MySQlClient()
    try:
        sql_query = """ 
                    update inventory_requests
                    set department = %s, designation = %s, empname = %s,empcode= %s, item_id = %s , number_of_items_requested = %s , approvedQuantity = %s , reason =%s, request_modification_date = now() where request_id = %s ; 
        """
        params = (department, designation, empname, empcode, item_id ,quantity_requested, quantity_requested , reason, id)

        result = db_client.execute_update_query_params(sql_query, params)
        
        if result:
            logger.info('Inventory request by admin successfully updated in the database.')
        return result
    except Exception as e:
        logger.error(f'Unable to update  request by admin in inventory table: \n{e}')
        return str(e)
    finally:
        if db_client.is_connected():
            db_client.close()

def select_inventory_requests_list(role_id, user_id):
    db_client = MySQlClient() 
    try: 
        if( role_id == UserType.InventoryAdmin.value or  role_id == UserType.StoreManager.value):
            
            sql_query = """SELECT 
    ir.request_id,
    -- If employee_type = 0, get name_of_person and emp_code from users table, otherwise from inventory_requests table
    CASE 
        WHEN ir.employee_type = 0 THEN usr.name_of_person
        ELSE ir.empname
    END AS name_of_person,
    CASE 
        WHEN ir.employee_type = 0 THEN usr.emp_code
        ELSE ir.empcode
    END AS emp_code,
            CASE 
        WHEN ir.employee_type = 0 THEN 'Regular'
        ELSE 'Contractual'
    END AS emp_type,
    ii.id,
    ii.item_name,
    ii.item_category,
    cat.name AS category_name,
    ii.material_code,
    ii.item_left,
    ir.number_of_items_requested,
    ir.reason,
    COALESCE(ir.status_updated_time, NULL) AS status_updated_time,
    updated_by.name_of_person AS status_updated_by_name,
    ir.status,
    ir.status_comments,
    ir.employee_id,
    ir.approvedQuantity,
    ir.empname,
    ir.empcode,
    ir.issued_status,
    ir.issued_comments,
    ir.issued_on,
    ir.issuedQuantity
FROM 
    inventory_requests ir
-- Join users table only if employee_type = 0
LEFT JOIN 
    users usr ON ir.employee_type = 0 AND ir.employee_id = usr.id
JOIN 
    inventory ii ON ir.item_id = ii.id
LEFT JOIN 
    users updated_by ON ir.status_updated_by = updated_by.id
JOIN 
    category cat ON cat.id = ii.item_category
ORDER BY 
    ir.request_date DESC;


            """
            result = db_client.execute_select_query(sql_query)
        else:
            sql_query = """SELECT 
                    ir.request_id,
                    usr.name_of_person,
                    usr.emp_code,
                    ii.id,
                    ii.item_name,
                    ii.item_category,
                    cat.name as category_name,
                    ii.material_code,
                    ii.item_left,
                    ir.number_of_items_requested,
                    ir.reason,
                    COALESCE(ir.status_updated_time, NULL) AS status_updated_time,
                    updated_by.name_of_person AS status_updated_by_name,
                    ir.status,
                    ir.status_comments,
                    ir.employee_id,
                    ir.approvedQuantity,
                    ir.empname,
                    ir.empcode,
                    ir.issued_status,
                    ir.issued_comments,
                    ir.issued_on,
                    ir.issuedQuantity
            FROM 
                inventory_requests ir
            JOIN 
                users usr ON ir.employee_id = usr.id
            JOIN 
                inventory ii ON ir.item_id = ii.id
            LEFT JOIN 
                users updated_by ON ir.status_updated_by = updated_by.id
                JOIN category cat on cat.id = ii.item_category
                WHERE 
            ir.employee_id = %s and
            ir.employee_type = 0
            order by ir.request_date desc
            """
            params = (user_id ,)
            result = db_client.execute_select_query_params(sql_query, params)
        return result
    except Exception as e:
        logger.info(f'Unable to select  from inventory requests table: \n {e}')
    
    db_client.close()



# for regular employee show pending approved rejected requests for admin
def select_inventory_requests_status_wise_list(role_id, user_id, status):
    db_client = MySQlClient() 
    try: 
        if( role_id == UserType.InventoryAdmin.value or  role_id == UserType.StoreManager.value):
            try:
                sql_query = """SELECT 
            ir.request_id,
            -- If employee_type = 0, get name_of_person and emp_code from users table, otherwise from inventory_requests table
            CASE 
                WHEN ir.employee_type = 0 THEN usr.name_of_person
                ELSE ir.empname
            END AS name_of_person,
            CASE 
                WHEN ir.employee_type = 0 THEN usr.emp_code
                ELSE ir.empcode
            END AS emp_code,
                    CASE 
                WHEN ir.employee_type = 0 THEN 'Regular'
                ELSE 'Contractual'
            END AS emp_type,
            ii.id,
            ii.item_name,
            ii.item_category,
            cat.name AS category_name,
            ii.material_code,
            ii.item_left,
            ir.number_of_items_requested,
            ir.reason,
            COALESCE(ir.status_updated_time, NULL) AS status_updated_time,
            updated_by.name_of_person AS status_updated_by_name,
            ir.status,
            ir.status_comments,
            ir.employee_id,
            ir.approvedQuantity,
            ir.empname,
            ir.empcode,
            ir.issued_status,
            ir.issued_comments,
            ir.issued_on,
            ir.issuedQuantity
        FROM 
            inventory_requests ir
        -- Join users table only if employee_type = 0
        LEFT JOIN 
            users usr ON ir.employee_type = 0 AND ir.employee_id = usr.id
        JOIN 
            inventory ii ON ir.item_id = ii.id
        LEFT JOIN 
            users updated_by ON ir.status_updated_by = updated_by.id
        JOIN 
            category cat ON cat.id = ii.item_category WHERE  ir.status = %s and ir.is_deleted = 0 order by ir.request_date desc
                        """
                params = (status, )
                return db_client.execute_select_query_params(sql_query,params)
            except Exception as e:
                logger.info(f'Unable to select  from inventory requests table: \n {e}')
        else:
            sql_query = """SELECT 
                ir.request_id,
                usr.name_of_person,
                usr.emp_code,
                ii.id,
                ii.item_name,
                ii.item_category,
                cat.name as category_name,
                ii.material_code,
                ii.item_left,
                ir.number_of_items_requested,
                ir.reason,
                COALESCE(ir.status_updated_time, NULL) AS status_updated_time,
                updated_by.name_of_person AS status_updated_by_name,
                ir.status,
                ir.status_comments,
                ir.employee_id,
                ir.approvedQuantity,
                                    ir.empname,
                    ir.empcode,
                    ir.issued_status,
                    ir.issued_comments,
                    ir.issued_on,
                    ir.issuedQuantity,
                    issued_by.name_of_person AS issued_by
            FROM 
                inventory_requests ir
            JOIN 
                users usr ON ir.employee_id = usr.id
            JOIN 
                inventory ii ON ir.item_id = ii.id
            LEFT JOIN 
                users updated_by ON ir.status_updated_by = updated_by.id
                LEFT JOIN 
                    users issued_by ON ir.issued_by = issued_by.id                
                JOIN category cat on cat.id = ii.item_category
                WHERE 
            ir.employee_id = %s and ir.status = %s and ir.is_deleted = 0 order by ir.request_date desc
            """
            params = (user_id, status)
            return db_client.execute_select_query_params(sql_query, params)
        
    except Exception as e:
        logger.info(f'Unable to select  from inventory requests table: \n {e}')
    
    db_client.close()


# for regular employee show pending approved rejected requests for store manager
def select_inventory_requests_status_wise_list_for_store_manager(role_id, status):
    db_client = MySQlClient() 
    try: 
        if( role_id == UserType.InventoryAdmin.value or  role_id == UserType.StoreManager.value):
            sql_query = """SELECT 
                        ir.request_id,
                        -- If employee_type = 0, get name_of_person and emp_code from users table, otherwise from inventory_requests table
                        CASE 
                            WHEN ir.employee_type = 0 THEN usr.name_of_person
                            ELSE ir.empname
                        END AS name_of_person,
                        CASE 
                            WHEN ir.employee_type = 0 THEN usr.emp_code
                            ELSE ir.empcode
                        END AS emp_code,
                                CASE 
                            WHEN ir.employee_type = 0 THEN 'Regular'
                            ELSE 'Contractual'
                        END AS emp_type,
                        ii.id,
                        ii.item_name,
                        ii.item_category,
                        cat.name AS category_name,
                        ii.material_code,
                        ii.item_left,
                        ir.number_of_items_requested,
                        ir.reason,
                        COALESCE(ir.status_updated_time, NULL) AS status_updated_time,
                        updated_by.name_of_person AS status_updated_by_name,
                        ir.status,
                        ir.status_comments,
                        ir.employee_id,
                        ir.approvedQuantity,
                        ir.empname,
                        ir.empcode,
                        ir.issued_status,
                        ir.issued_comments,
                        ir.issued_on,
                        ir.issuedQuantity
                        FROM 
                            inventory_requests ir
                        -- Join users table only if employee_type = 0
                        LEFT JOIN 
                            users usr ON ir.employee_type = 0 AND ir.employee_id = usr.id
                        JOIN 
                            inventory ii ON ir.item_id = ii.id
                        LEFT JOIN 
                            users updated_by ON ir.status_updated_by = updated_by.id
                        JOIN 
                            category cat ON cat.id = ii.item_category WHERE  ir.issued_status = %s and ir.is_deleted = 0 and ir.employee_type = 0 order by ir.request_date desc
                        """
            params = (status, )
            return db_client.execute_select_query_params(sql_query,params)
    except Exception as e:
        logger.info(f'Unable to select  from inventory requests table: \n {e}')
    
    db_client.close()


def select_item_list_by_category_id(category_id):
    db_client = MySQlClient() 
    try: 
        sql_query = """select inv.id,  inv.item_name , 
                        inv.item_category as cat_id,
                        cat.name as item_category,
                        inv.total_quantity ,
                        inv.item_issued,
                        inv.item_left ,
                        inv.material_code ,
                        inv.description ,
                        inv.added_by,
                        inv.added_on from inventory inv LEFT JOIN category cat on inv.item_category= cat.id where inv.item_category = %s"""
        params = (category_id,)
        result = db_client.execute_select_query_params(sql_query,params)
        print(result)
        return result
    except Exception as e:
        logger.info(f'Unable to select  from inventory table: \n {e}')
    
    db_client.close()

def update_request_status(item_id, status, updated_by, comments, request_id, approvedQuantity):

    db_client = MySQlClient()
    try:
        # Define the IST timezone
        ist = pytz.timezone('Asia/Kolkata')

        # Get the current time in IST
        current_time_ist = datetime.now(ist)
        sql_query_get = "select * from inventory where id = '{}'"
        response = db_client.execute_select_query(
            sql_query_get.format(item_id))
        item_left = response[0].get('item_left')
        item_issued = response[0].get('item_issued')
       
         # Approval status
        if status == RequestStatus.Approved.value:
            sql_query = """ update inventory_requests set status = '{}', status_updated_by = '{}',
                status_updated_time = '{}', status_comments = '{}', approvedQuantity = '{}' where request_id = '{}'"""
            return db_client.execute_update_query(sql_query.format(status, updated_by, current_time_ist, comments, approvedQuantity, request_id))

            # item_issued = float(item_issued)  +  float(approvedQuantity)
            # item_left = float(item_left) - float(approvedQuantity)

            # sql_query = """ update inventory set item_issued = %s,item_left = %s  where id = %s"""
            
            # params = (item_issued, item_left, item_id)
            # return db_client.execute_update_query_params(sql_query,params)   
        # Rejection status   
        elif status == RequestStatus.Rejected.value:
            sql_query = """ update inventory_requests set status = '{}', status_updated_by = '{}',
                status_updated_time = '{}', status_comments = '{}' where request_id = '{}'"""
            return db_client.execute_update_query(sql_query.format(status, updated_by, current_time_ist, comments, request_id))
         
    except Exception as e:
        logger.error(f'Unable to approve or disapprove data in inventory requests table: \n {e}')
        return str(e)
    finally:
        if db_client.is_connected():
            db_client.close()

def update_inventory_quantity(material_code, new_quantity, item_name=None, item_category=None, description=None, item_issued=0, added_by=None):
    """
    Update the total_quantity for an item in the inventory. If the item does not exist, insert a new record.

    :param material_code: The material code of the item whose quantity needs to be updated.
    :param new_quantity: The new total quantity to be added to the item.
    :param item_name: Optional. The name of the item (used for inserting if the item doesn't exist).
    :param item_category: Optional. The item category (used for inserting if the item doesn't exist).
    :param description: Optional. The description of the item (used for inserting if the item doesn't exist).
    :param item_issued: Optional. The number of items issued (used for inserting if the item doesn't exist).
    :param added_by: Optional. The user who added the record (used for inserting if the item doesn't exist).
    """
    db_client = MySQlClient()
    try:
        count = 0
        # Define the IST timezone
        ist = pytz.timezone('Asia/Kolkata')

        # Get the current time in IST
        current_time_ist = datetime.now(ist)

        # Check if the material_code already exists in the inventory
        sql_check_query = "SELECT COUNT(*) AS COUNT FROM inventory WHERE material_code = %s"
        params_check = (material_code,)
        
        result = db_client.execute_select_query_params(sql_check_query, params_check)
        # Accessing the count value from the result
        if result and isinstance(result, list) and len(result) > 0:
            count = result[0].get('COUNT', 0) 
        # If material_code exists, update the quantity
        if count > 0:
            logger.info(f"Update total_quantity for material_code {material_code} by {new_quantity}.")
            sql_update_query = """
                UPDATE inventory
                SET total_quantity = total_quantity + %s,
                    item_left = item_left + %s,
                    updated_on = %s
                WHERE material_code = %s
            """
            params_update = (new_quantity, new_quantity, current_time_ist, material_code)
            return db_client.execute_update_query_params(sql_update_query, params_update)
        
        # If material_code does not exist, insert a new record
        else:
            logger.info(f"Insert new record for material_code {material_code} with initial quantity {new_quantity}.")
            if not item_name or not item_category:
                raise ValueError("Missing required parameters for item_name or item_category to insert a new record.")

            sql_insert_query = """
                INSERT INTO inventory (item_name, material_code, item_category, total_quantity, item_left, description, item_issued, added_by, added_on)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            params_insert = (
                item_name, material_code, item_category, new_quantity, new_quantity, description, item_issued,
                added_by, current_time_ist
            )
            return db_client.execute_insert_query_params(sql_insert_query, params_insert)
        
    except Exception as e:
        logger.error(f"Unable to update quantity in inventory table: \n {e}")
        return str(e)

    finally:
        if db_client.is_connected():
            db_client.close()


def select_department_list():
    db_client = MySQlClient() 
    try: 
        sql_query = """SELECT * FROM department;"""
        result = db_client.execute_select_query(sql_query)
        return result
    except Exception as e:
        logger.info(f'Unable to select  from department table: \n {e}')
    
    db_client.close()

def select_designation_list_by_department_id(department_id):
    db_client = MySQlClient() 
    try: 
        sql_query = """select * from designation where department_id = %s"""
        params = (department_id,)
        result = db_client.execute_select_query_params(sql_query,params)
        return result
    except Exception as e:
        logger.info(f'Unable to select  from designation table: \n {e}')

    db_client.close()

def select_inventory_requests_list_for_contractual_emp(role_id, status):
    db_client = MySQlClient() 
    try: 
        if( role_id == UserType.InventoryAdmin.value or  role_id == UserType.StoreManager.value):
            
            sql_query = """SELECT 
                    ir.request_id,
                    ii.id,
                    ii.item_name,
                    ii.item_category,
                    cat.name as category_name,
                    ii.material_code,
                    ii.item_left,
                    ir.number_of_items_requested,
                    ir.reason,
                    COALESCE(ir.status_updated_time, NULL) AS status_updated_time,
                    ir.status,
                    ir.status_comments,
                    ir.approvedQuantity,
                    dept.id as department,
                    dept.department_name,
                    des.id as designation,
                    des.designation_name,
                    ir.empname,
                    ir.empcode,
                    ir.issued_status,
                    ir.issued_comments,
                    ir.issued_on,
                    ir.issuedQuantity,
                    usr.name_of_person as issued_by,
                    ii.item_left
                    
            FROM 
                inventory_requests ir
            JOIN 
                inventory ii ON ir.item_id = ii.id
                JOIN category cat on cat.id = ii.item_category
                JOIN department dept on dept.id = ir.department
                JOIN designation des on des.id = ir. designation
                LEFT JOIN users usr on usr.id = ir.issued_by
                WHERE ir.employee_type = 1 and ir.issued_status = %s and ir.is_deleted = 0
                order by ir.request_date desc
            """
            params = (status ,)
            result = db_client.execute_select_query_params(sql_query, params)
        return result
    except Exception as e:
        logger.info(f'Unable to select data for contractual employee from inventory requests table: \n {e}')
    
    db_client.close()

def select_inventory_contractual_requests_list(role_id, user_id):
    db_client = MySQlClient() 
    try: 
        if( role_id == UserType.InventoryAdmin.value or  role_id == UserType.StoreManager.value):
            
            sql_query = """SELECT 
                    ir.request_id,
                    ii.id,
                    ii.item_name,
                    ii.item_category,
                    cat.name as category_name,
                    ii.material_code,
                    ii.item_left,
                    ir.number_of_items_requested,
                    ir.reason,
                    COALESCE(ir.status_updated_time, NULL) AS status_updated_time,
                    ir.status,
                    ir.status_comments,
                    ir.approvedQuantity,
                    dept.id as department,
                    dept.department_name,
                    des.id as designation,
                    des.designation_name,
                    ir.empname,
                    ir.empcode,
                    ir.issued_status,
                    ir.issued_comments,
                    ir.issued_on,
                    ir.issuedQuantity,
                    usr.name_of_person as issued_by,
                    ii.item_left
                    
            FROM 
                inventory_requests ir
            JOIN 
                inventory ii ON ir.item_id = ii.id
                JOIN category cat on cat.id = ii.item_category
                JOIN department dept on dept.id = ir.department
                JOIN designation des on des.id = ir. designation
                LEFT JOIN users usr on usr.id = ir.issued_by
                WHERE ir.employee_type = 1 and ir.is_deleted = 0
                order by ir.request_date desc
            """
            result = db_client.execute_select_query(sql_query)
        return result
    except Exception as e:
        logger.info(f'Unable to select  from inventory requests table: \n {e}')
    
    db_client.close()

def update_issue_status(item_id, status, updated_by, comments, request_id, issuedQuantity):

    db_client = MySQlClient()
    try:
        # Define the IST timezone
        ist = pytz.timezone('Asia/Kolkata')

        # Get the current time in IST
        current_time_ist = datetime.now(ist)
        sql_query_get = "select * from inventory where id = '{}'"
        response = db_client.execute_select_query(
            sql_query_get.format(item_id))
        item_left = response[0].get('item_left')
        item_issued = response[0].get('item_issued')
         # Approval status
        if status == RequestStatus.Approved.value:
            sql_query = """ update inventory_requests set issued_status = '{}', issued_by = '{}',
                issued_on = '{}', issued_comments = '{}', issuedQuantity = '{}' where request_id = '{}'"""
            db_client.execute_update_query(sql_query.format(status, updated_by, current_time_ist, comments, issuedQuantity, request_id))
            item_issued = float(item_issued)  +  float(issuedQuantity)
            item_left = float(item_left) - float(issuedQuantity)
            sql_query = """ update inventory set item_issued = %s, item_left = %s  where id = %s"""        
            params = (item_issued, item_left, item_id)
            return db_client.execute_update_query_params(sql_query,params)   
        # Rejection status   
        elif status == RequestStatus.Rejected.value:
            sql_query = """ update inventory_requests set issued_status = {}, issued_by = {},
                issued_on = '{}', issued_comments = '{}', issuedQuantity = {} where request_id = '{}'"""
            return db_client.execute_update_query(sql_query.format(status, updated_by, current_time_ist, comments, issuedQuantity, request_id))
         
    except Exception as e:
        logger.error(f'Unable to issue or reject contractual data in inventory requests table: \n {e}')
        return str(e)
    finally:
        if db_client.is_connected():
            db_client.close()


def select_inventory_request_issued_list(role_id, item_id):
    db_client = MySQlClient() 
    try: 
        if( role_id == UserType.InventoryAdmin.value or  role_id == UserType.StoreManager.value):
            
            sql_query = """SELECT 
                    ir.request_id,
                    ii.id,
                    ii.item_name,
                    ii.item_category,
                    cat.name as category_name,
                    ii.material_code,
                    ii.item_left,
                    ir.number_of_items_requested,
                    ir.reason,
                    COALESCE(ir.status_updated_time, NULL) AS status_updated_time,
                    ir.status,
                    ir.status_comments,
                    ir.approvedQuantity,
                    dept.id as department,
                    dept.department_name,
                    des.id as designation,
                    des.designation_name,
                    ir.empname,
                    ir.empcode,
                    ir.issued_status,
                    ir.issued_comments,
                    ir.issued_on,
                    ir.issuedQuantity,
                    usr.name_of_person as issued_by,
                    ii.item_left
                    
            FROM 
                inventory_requests ir
            JOIN 
                inventory ii ON ir.item_id = ii.id
                LEFT JOIN category cat on cat.id = ii.item_category
                LEFT JOIN department dept on dept.id = ir.department
                JOIN designation des on des.id = ir. designation
                LEFT JOIN users usr on usr.id = ir.issued_by
                WHERE ir.is_deleted = 0 and ir.item_id = %s and ir.status = %s OR ir.issued_status = %s
                order by ir.request_date desc
            """
            print(item_id ,RequestStatus.Approved.value, RequestStatus.Approved.value)
            params = (item_id ,RequestStatus.Approved.value, RequestStatus.Approved.value)
            result = db_client.execute_select_query_params(sql_query, params)
        return result
    except Exception as e:
        logger.info(f'Unable to select  from inventory requests table: \n {e}')
    
    db_client.close()


def select_inventory_history_list(role_id, item_id):
    db_client = MySQlClient() 
    try: 
        if( role_id == UserType.InventoryAdmin.value or  role_id == UserType.StoreManager.value):
            
            sql_query = """SELECT 
                            i.id AS item_id,
                            i.item_name,
                            i.material_code,
                            ih.created_at AS qty_updated_on,
                            ih.old_quantity,
                            (ih.new_quantity - ih.old_quantity) AS incoming_quantity,
                            ih.new_quantity,
                            i.total_quantity as current_quantity,
                            i.description,
                            i.item_issued,
                            i.item_left,
                            i.added_on AS item_added_on,
                            ih.action
                        FROM 
                            inventory i
                        JOIN 
                            inventory_history ih 
                            ON i.id = ih.item_id
                        WHERE 
                            i.id = %s   
                        ORDER BY 
                            ih.id desc;
            """
            params = (item_id ,)
            result = db_client.execute_select_query_params(sql_query, params)
        return result
    except Exception as e:
        logger.info(f'Unable to select  from inventory history table: \n {e}')
    
    db_client.close()
