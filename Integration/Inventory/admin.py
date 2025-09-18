
import time
from mailbox import Message
from flask import jsonify, render_template, request
from flask_cors import CORS
from Integration import app
import logging
import logging.config
from Integration.Core.api_error import Unauthorized, ValidationFailure
from Integration.Core.api_response import InternalErrorResponse, SuccessResponse
from Integration.Core.message import Messages
from Integration.Inventory.db_utils_admin import *
from Integration.Core.common_methods import get_id_by_username, get_logged_in_user_info, get_logged_in_username, is_data_valid, is_token_valid
from Integration.Core.db_utils import MySQlClient
from flask_jwt_extended import decode_token, jwt_required
from Integration.Core.response import FlaskResponse
from config import emailConfig

# FOR SAP API SCHEDULER
from apscheduler.schedulers.background import BackgroundScheduler
import requests
from threading import Thread
import signal
import sys

# FOR EMAIL
from flask_mail import Mail, Message
mail = Mail(app)

#FOR LOGGER
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
file_handler = logging.FileHandler(app.config["INVENTORY_ADMIN_LOG_FILE"])
formatter = logging.Formatter('%(asctime)s:%(module)s:%(levelname)s:%(message)s')
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)


#Set up CORS
CORS(app, resources={r"/*": {"origins": "*"}})

@app.route('/inventory/getallcategories', methods=['GET'])
@jwt_required()
def inventory_get_all_categories():
    token = request.headers.get('Authorization', '').split(' ')[1]
    result = is_token_valid(token)
    if result:
        list = select_category_list()
        if list:
            response_data = {
                'list': list,
            }
            response = FlaskResponse(isSuccess=True, message="Success!" , data=response_data)
            return jsonify(response.to_dict()), 200
        else:
            response = FlaskResponse(isSuccess=True, message="No record exists."),200
            return jsonify(response.to_dict()), 200
    else:
        response = FlaskResponse(isSuccess= False, message="Invalid token")
        return jsonify(response.to_dict()), 401


@app.route('/inventory/getitembycategory', methods=['POST'])
@jwt_required()
def inventory_get_item_by_categories():
    token = request.headers.get('Authorization', '').split(' ')[1]
    result = is_token_valid(token)
    if result:
        data = request.json
        keys_to_check = ['category_id']
        is_valid = is_data_valid(data,keys_to_check)
        if(is_valid):
            category_id = data.get('category_id')
            list = select_item_list_by_category_id(category_id)
            if list:
                response_data = {
                    'list': list,
                }
                response = FlaskResponse(isSuccess=True, message="Success!" , data=response_data)
                return jsonify(response.to_dict()), 200
            else:
                response = FlaskResponse(isSuccess=True, message="No record exists."),200
                return jsonify(response.to_dict()), 200
    else:
        response = FlaskResponse(isSuccess= False, message="Invalid token")
        return jsonify(response.to_dict()), 401



@app.route('/inventory/addupdate', methods=['POST'])
@jwt_required()
def add_update_inventory():
    token = request.headers.get('Authorization', '').split(' ')[1]
    result = is_token_valid(token)
    if result:
        user_info = get_logged_in_user_info(token)
        data = request.json
        keys_to_check = ['id','item_name' ,'item_category' ,'total_quantity' ,'material_code' , 'description' ]
        is_valid = is_data_valid(data,keys_to_check)
        if(is_valid):
            id = data.get('id')
            item_name = data.get('item_name')
            item_category = data.get('item_category')
            total_quantity = data.get('total_quantity')
            material_code =  data.get('material_code')
            description = data.get('description')
            if(id == 0):
                result = save_inventory(item_name ,item_category ,total_quantity ,material_code , description, user_info['user_id'] )
                if not isinstance(result, int):
                    raise InternalErrorResponse(False,Messages.FAILURE.value,result).send()                    
                elif isinstance(result, int) and result > 0:
                    response_data = {
                        'id': result,
                    }
                    return SuccessResponse(False,Messages.ADDED.value,response_data).send()
            elif(id > 0):
                result = update_inventory(item_name ,item_category ,total_quantity ,material_code , description , id)
                if not isinstance(result, int) and not result > 0:
                    raise InternalErrorResponse(True,Messages.FAILURE.value,result).send()
                elif(result > 0):
                    response_data = {
                        'id': result,
                    }
                    return SuccessResponse(False,Messages.UPDATED.value,response_data).send()

        else:
            raise ValidationFailure(Messages.ERROR_INVALID_INPUT.value)

    else:
        raise Unauthorized(Messages.ERROR_INVALID_TOKEN.value)
  


@app.route('/inventory/getall', methods=['GET'])
@jwt_required()
def inventory_get_all():
    token = request.headers.get('Authorization', '').split(' ')[1]
    result = is_token_valid(token)
    if result:
        list = select_inventory_list()
        if list:
            response_data = {
                'list': list,
            }
            response = FlaskResponse(isSuccess=True, message="Success!" , data=response_data)
            return jsonify(response.to_dict()), 200
        else:
            response = FlaskResponse(isSuccess=True, message="No record exists."),200
            return jsonify(response.to_dict()), 200
    else:
        response = FlaskResponse(isSuccess= False, message="Invalid token")
        return jsonify(response.to_dict()), 401


@app.route('/inventory/makerequest', methods=['POST'])
@jwt_required()
def inventory_request():
    token = request.headers.get('Authorization', '').split(' ')[1]
    result = is_token_valid(token)
    if result:
        user_info = get_logged_in_user_info(token)
        data = request.json
        keys_to_check = ['id','itemId' ,'quantity_requested' , 'reason' ]
        is_valid = is_data_valid(data,keys_to_check)
        if(is_valid):
            id = data.get('id')
            itemId = data.get('itemId')
            quantity_requested = data.get('quantity_requested')
            reason = data.get('reason')
            if(len(id) == 0):
                result = make_inventory_request(itemId ,quantity_requested , reason, user_info['user_id'] )
                if not isinstance(result, int):
                    raise InternalErrorResponse(False,Messages.FAILURE.value,result).send()                    
                elif isinstance(result, int) and result > 0:
                    response_data = {
                        'id': result,
                    }
                    return SuccessResponse(False,Messages.ADDED.value,response_data).send()
            elif(len(id) > 0):
                result = update_inventory_request(itemId ,quantity_requested , reason, user_info['user_id'] , id)
                if not isinstance(result, int) and not result > 0:
                    raise InternalErrorResponse(True,Messages.FAILURE.value,result).send()
                elif(result > 0):
                    response_data = {
                        'id': result,
                    }
                    return SuccessResponse(False,Messages.UPDATED.value,response_data).send()

        else:
            raise ValidationFailure(Messages.ERROR_INVALID_INPUT.value)

    else:
        raise Unauthorized(Messages.ERROR_INVALID_TOKEN.value)
  
@app.route('/inventory/makerequestbyadmin', methods=['POST'])
@jwt_required()
def inventory_request_by_admin():
    token = request.headers.get('Authorization', '').split(' ')[1]
    result = is_token_valid(token)
    if result:
        user_info = get_logged_in_user_info(token)
        data = request.json
        keys_to_check = ['id','department', 'designation', 'empname', 'empcode', 'itemId' ,'quantity_requested' , 'reason' ]
        is_valid = is_data_valid(data,keys_to_check)
        if(is_valid):
            id = data.get('id')
            department = data.get('department')
            designation = data.get('designation')
            empname = data.get('empname')
            empcode = data.get('empcode')
            itemId = data.get('itemId')
            quantity_requested = data.get('quantity_requested')
            reason = data.get('reason')
            if(len(id) == 0):
                result = make_inventory_request_by_admin(department, designation, empname, empcode, itemId ,quantity_requested , reason, user_info['user_id'] )
                if not isinstance(result, int):
                    raise InternalErrorResponse(False,Messages.FAILURE.value,result).send()                    
                elif isinstance(result, int) and result > 0:
                    response_data = {
                        'id': result,
                    }
                    return SuccessResponse(False,Messages.ADDED.value,response_data).send()
            elif(len(id) > 0):
                result = update_inventory_request_by_admin(department, designation, empname, empcode, itemId ,quantity_requested , reason, id)
                if not isinstance(result, int) and not result > 0:
                    raise InternalErrorResponse(True,Messages.FAILURE.value,result).send()
                elif(result > 0):
                    response_data = {
                        'id': result,
                    }
                    return SuccessResponse(False,Messages.UPDATED.value,response_data).send()

        else:
            raise ValidationFailure(Messages.ERROR_INVALID_INPUT.value)

    else:
        raise Unauthorized(Messages.ERROR_INVALID_TOKEN.value)
  


@app.route('/inventory/deleterequest', methods=['POST'])
@jwt_required()
def inventory_request_delete():
    token = request.headers.get('Authorization', '').split(' ')[1]
    result = is_token_valid(token)
    if result:
        data = request.json
        keys_to_check = ['id']
        is_valid = is_data_valid(data,keys_to_check)
        if(is_valid):
            id = data.get('id')
            if(len(id) > 0):
                result = delete_inventory_request(id)
                if not isinstance(result, int):
                    raise InternalErrorResponse(False,Messages.FAILURE.value,result).send()                    
                elif isinstance(result, int) and result > 0:
                    response_data = {
                        'id': result,
                    }
                    return SuccessResponse(False,Messages.ADDED.value,response_data).send()
        else:
            raise ValidationFailure(Messages.ERROR_INVALID_INPUT.value)

    else:
        raise Unauthorized(Messages.ERROR_INVALID_TOKEN.value)
 


@app.route('/inventory/getallrequests', methods=['GET'])
@jwt_required()
def inventory_get_all_requests():
    token = request.headers.get('Authorization', '').split(' ')[1]
    result = is_token_valid(token)
    if result:
        user_info = get_logged_in_user_info(token)
        list = select_inventory_requests_list( user_info['role_id'] ,user_info['user_id'])
        if len(list ) > 0:
            response_data = {
                'list': list,
            }
            response = FlaskResponse(isSuccess=True, message="Success!", data=response_data)
            return jsonify(response.to_dict()), 200
        else:
            response = FlaskResponse(isSuccess=True, message="No record exists.")  
            return jsonify(response.to_dict()), 200  
    else:
        response = FlaskResponse(isSuccess= False, message="Invalid token")
        return jsonify(response.to_dict()), 401


# for regular employee
@app.route('/inventory/getstatuswiserequests', methods=['POST'])
@jwt_required()
def inventory_get_all_requests_status_wise():
    token = request.headers.get('Authorization', '').split(' ')[1]
    result = is_token_valid(token)
    if result:
        user_info = get_logged_in_user_info(token)
        data = request.json
        status = data.get('status')
        list = select_inventory_requests_status_wise_list(user_info['role_id'] ,user_info['user_id'], status)
        if len(list ) > 0:
            response_data = {
                'list': list,
            }
            response = FlaskResponse(isSuccess=True, message="Success!", data=response_data)
            return jsonify(response.to_dict()), 200
        else:
            response = FlaskResponse(isSuccess=True, message="No record exists.")  
            return jsonify(response.to_dict()), 200  
    else:
        response = FlaskResponse(isSuccess= False, message="Invalid token")
        return jsonify(response.to_dict()), 401
    
@app.route('/inventory/getallcontractualrequests', methods=['GET'])
@jwt_required()
def inventory_get_all_contractual_requests():
    token = request.headers.get('Authorization', '').split(' ')[1]
    result = is_token_valid(token)
    if result:
        user_info = get_logged_in_user_info(token)
        list = select_inventory_contractual_requests_list( user_info['role_id'] ,user_info['user_id'])
        if len(list ) > 0:
            response_data = {
                'list': list,
            }
            response = FlaskResponse(isSuccess=True, message="Success!", data=response_data)
            return jsonify(response.to_dict()), 200
        else:
            response = FlaskResponse(isSuccess=True, message="No record exists.")  
            return jsonify(response.to_dict()), 200  
    else:
        response = FlaskResponse(isSuccess= False, message="Invalid token")
        return jsonify(response.to_dict()), 401


# for contractual employee
@app.route('/inventory/getstatuswisecontractualemprequests', methods=['POST'])
@jwt_required()
def inventory_get_all_contractual_emp_requests():
    token = request.headers.get('Authorization', '').split(' ')[1]
    result = is_token_valid(token)
    if result:
        user_info = get_logged_in_user_info(token)
        data = request.json
        status = data.get('status')
        list = select_inventory_requests_list_for_contractual_emp( user_info['role_id'] , status)
        if len(list ) > 0:
            response_data = {
                'list': list,
            }
            response = FlaskResponse(isSuccess=True, message="Success!", data=response_data)
            return jsonify(response.to_dict()), 200
        else:
            response = FlaskResponse(isSuccess=True, message="No record exists.")  
            return jsonify(response.to_dict()), 200  
    else:
        response = FlaskResponse(isSuccess= False, message="Invalid token")
        return jsonify(response.to_dict()), 401


@app.route('/inventory/requestaction', methods=['POST'])
@jwt_required()
def requestAction():
    token = request.headers.get('Authorization', '').split(' ')[1]
    result = is_token_valid(token)
    if result:
        user_info = get_logged_in_user_info(token)
        data = request.json
        keys_to_check = ['status', 'request_id',
                         'comments', 'approvedQuantity', 'item_id', 'userId', 'item_name']
        item_id = data.get('item_id')
        item_name = data.get('item_name')
        status = data.get('status')
        approvedQuantity = data.get('approvedQuantity')
        request_id = data.get('request_id')
        comments = data.get('comments')
        if (is_data_valid(data, keys_to_check)):
            is_action = update_request_status(item_id, status, user_info['user_id'], comments, request_id, approvedQuantity)
            if is_action:                
                user_id_of_requested_by = data.get('userId')
                name, email = return_name_email(user_id_of_requested_by)
                msg = Message('Inventory Request Status',
                              sender=emailConfig.MAIL_USERNAME, recipients=[email])
                if status == RequestStatus.Approved.value:
                    status = RequestStatus.Approved.name
                elif status == RequestStatus.Rejected.value:
                    status = RequestStatus.Rejected.name
                msg.html = render_template(emailConfig.REQUISITION_STATUS, request_id = request_id, item_name = item_name, approval = status,
                                           quantity = approvedQuantity, comments = comments, name = name)
                mail.send(msg)

                response = FlaskResponse(
                    isSuccess=True, data=is_action, message="Success!")
                return jsonify(response.to_dict()), 200
            else:
                response = FlaskResponse(
                    isSuccess=False, data=is_action, message="Update failed")
                return jsonify(response.to_dict()), 200
    else:
        response = FlaskResponse(
            isSuccess=False, message=Messages.ERROR_INVALID_TOKEN.value)
        return jsonify(response[0].to_dict()), 401
 

@app.route('/inventory/getalldepartments', methods=['GET'])
@jwt_required()
def inventory_get_all_departments():
    token = request.headers.get('Authorization', '').split(' ')[1]
    result = is_token_valid(token)
    if result:
        list = select_department_list()
        if list:
            response_data = {
                'list': list,
            }
            response = FlaskResponse(isSuccess=True, message="Success!" , data=response_data)
            return jsonify(response.to_dict()), 200
        else:
            response = FlaskResponse(isSuccess=True, message="No record exists."),200
            return jsonify(response.to_dict()), 200
    else:
        response = FlaskResponse(isSuccess= False, message="Invalid token")
        return jsonify(response.to_dict()), 401



@app.route('/inventory/getdesignationbydepartment', methods=['POST'])
@jwt_required()
def inventory_get_designation_by_department():
    token = request.headers.get('Authorization', '').split(' ')[1]
    result = is_token_valid(token)
    if result:
        data = request.json
        keys_to_check = ['department_id']
        is_valid = is_data_valid(data,keys_to_check)
        if(is_valid):
            category_id = data.get('department_id')
            list = select_designation_list_by_department_id(category_id)
            if list:
                response_data = {
                    'list': list,
                }
                response = FlaskResponse(isSuccess=True, message="Success!" , data=response_data)
                return jsonify(response.to_dict()), 200
            else:
                response = FlaskResponse(isSuccess=True, message="No record exists."),200
                return jsonify(response.to_dict()), 200
    else:
        response = FlaskResponse(isSuccess= False, message="Invalid token")
        return jsonify(response.to_dict()), 401



@app.route('/inventory/issuedaction', methods=['POST'])
@jwt_required()
def issuedAction():
    token = request.headers.get('Authorization', '').split(' ')[1]
    result = is_token_valid(token)
    if result:
        user_info = get_logged_in_user_info(token)
        data = request.json
        keys_to_check = ['status', 'request_id',
                         'comments', 'issuedQuantity', 'item_id', 'item_name']
        item_id = data.get('item_id')
        #item_name = data.get('item_name')
        status = data.get('status')
        issuedQuantity = data.get('issuedQuantity')
        request_id = data.get('request_id')
        comments = data.get('comments')
        if (is_data_valid(data, keys_to_check)):
            is_action = update_issue_status(item_id, status, user_info['user_id'], comments, request_id, issuedQuantity)
            if(isinstance(is_action, int)  and (is_action == 0 or is_action > 0)):
                response_data = {
                    'id': is_action,
                }
                return SuccessResponse(False,Messages.UPDATED.value,response_data).send()
            else:
                raise InternalErrorResponse(True,Messages.FAILURE.value,result).send()
                
        else:
            raise ValidationFailure(Messages.ERROR_INVALID_INPUT.value)
    else:
        response = FlaskResponse(
            isSuccess=False, message=Messages.ERROR_INVALID_TOKEN.value)
        return jsonify(response[0].to_dict()), 401
    

@app.route('/inventory/getinventoryrequestissuedlist', methods=['POST'])
@jwt_required()
def inventory_get_all_requests_issued_list():
    # Extract token from Authorization header
    token = request.headers.get('Authorization', '').split(' ')[1]
    
    # Validate the token
    result = is_token_valid(token)
    if result:
        user_info = get_logged_in_user_info(token)
        data = request.json
        item_id = data.get('item_id')
        
        # Call the function to fetch the list of issued requests
        issued_list = select_inventory_request_issued_list(user_info['role_id'], item_id)
        
        # Check if there are any records in the list
        if issued_list is not None:
            # Return the list (even if it's empty)
            response_data = {
                'list': issued_list,  # Return the list as it is (empty or with data)
            }
            response = FlaskResponse(isSuccess=True, message="Success!", data=response_data)
            return jsonify(response.to_dict()), 200
        else:
            # Return empty list if no data found
            response_data = {
                'list': []
            }
            response = FlaskResponse(isSuccess=True, message="No records found.", data=response_data)
            return jsonify(response.to_dict()), 200
    else:
        # If token is invalid
        response = FlaskResponse(isSuccess=False, message="Invalid token")
        return jsonify(response.to_dict()), 401


@app.route('/inventory/getinventoryhistorylist', methods=['POST'])
@jwt_required()
def inventory_history_list():
    token = request.headers.get('Authorization', '').split(' ')[1]
    result = is_token_valid(token)
    if result:
        user_info = get_logged_in_user_info(token)
        data = request.json
        item_id = data.get('item_id')
        list = select_inventory_history_list( user_info['role_id'] , item_id)
        # Check if there are any records in the list
        if list is not None:
            # Return the list (even if it's empty)
            response_data = {
                'list': list,  # Return the list as it is (empty or with data)
            }
            response = FlaskResponse(isSuccess=True, message="Success!", data=response_data)
            return jsonify(response.to_dict()), 200
        else:
            # Return empty list if no data found
            response_data = {
                'list': []
            }
            response = FlaskResponse(isSuccess=True, message="No records found.", data=response_data)
            return jsonify(response.to_dict()), 200
    else:
        response = FlaskResponse(isSuccess= False, message="Invalid token")
        return jsonify(response.to_dict()), 401



# for regular employee for store manager
@app.route('/inventory/getstatuswiserequestsforstoremanager', methods=['POST'])
@jwt_required()
def inventory_get_all_requests_status_wise_for_store_manager():
    token = request.headers.get('Authorization', '').split(' ')[1]
    result = is_token_valid(token)
    if result:
        user_info = get_logged_in_user_info(token)
        data = request.json
        status = data.get('status')
        list = select_inventory_requests_status_wise_list_for_store_manager(user_info['role_id'] , status)
        if len(list ) > 0:
            response_data = {
                'list': list,
            }
            response = FlaskResponse(isSuccess=True, message="Success!", data=response_data)
            return jsonify(response.to_dict()), 200
        else:
            response = FlaskResponse(isSuccess=True, message="No record exists.")  
            return jsonify(response.to_dict()), 200  
    else:
        response = FlaskResponse(isSuccess= False, message="Invalid token")
        return jsonify(response.to_dict()), 401
   
########### API TO GET INVENTORY DATA FROM SAP

API_URL = app.config["SAP_API_URL"]
API_AUTH = (app.config["SAP_USERNAME"], app.config["SAP_PASSWORD"])
API_HEADERS = {'Content-Type': 'application/json'}

# Function to hit the API and update the inventory table
@app.route('/inventory/update_inventory', methods=['POST'])
def update_inventory():
    print('SCHEDULER STARTS')
    # Prepare the API request payload
    payload = {"I_MTART": "ZCON"}

    # Send the request to the API
    response = requests.post(API_URL, json=payload, auth=API_AUTH, headers=API_HEADERS)

    if response.status_code == 200:
        # Parse the JSON response
        data = response.json()  # This converts the response content into a Python dict

        # Access the "LT_INVENT" key, then access the "item" key
        lt_invent = data.get("LT_INVENT", {})  # Use `.get()` to avoid KeyError if "LT_INVENT" doesn't exist
        items = lt_invent.get("item", [])  # Use `.get()` to avoid KeyError if "item" doesn't exist

        # Check if items is not empty and iterate over the list of items
        if items:
            for item in items:
                material_code = item.get("MATNR")
                new_quantity = item.get("ERFMG", 0)
                item_name = item.get("MAKTX")
                item_category = 1
                description = item.get("MAKTX")
                item_issued = 0
                added_by = item.get("USNAM_MKPF")
                result = update_inventory_quantity(material_code, new_quantity, item_name, item_category, description, item_issued, added_by)

                if result:
                    logger.info(f"Process success for material_code {material_code} to {new_quantity}")
                else:
                    logger.info(f"Process failed for {material_code} to {new_quantity}")
        return jsonify({"message": "Request Complete"}), 200
    else:     
        return jsonify({"message": "API request failed"}), response.status_code


# Function to trigger the Flask app route
def trigger_flask_route():
    url = 'http://127.0.0.1:5001/inventory/update_inventory'  # Flask app URL
    try:
        response = requests.post(url)  # Corrected this to `requests.get(url)`
        if response.status_code == 200:
            print("Inventory updated successfully.")
        else:
            print(f"Failed to update inventory. Status Code: {response.status_code}")
    except Exception as e:
        print(f"Error while triggering the route: {e}")


# #UNCOMMENT ON PROD
# # Initialize the scheduler
# scheduler = BackgroundScheduler()

# # Add the job to the scheduler: run every 1 minute
# scheduler.add_job(trigger_flask_route, 'interval', minutes=1)

# # Start the scheduler
# scheduler.start()
