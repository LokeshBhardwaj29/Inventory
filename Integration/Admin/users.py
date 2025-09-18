from datetime import datetime
from flask_mail import Mail,Message
from flask import config, render_template

import uuid
from flask import jsonify, request
from flask_cors import CORS, cross_origin
from Integration import app
import logging
import logging.config
from werkzeug.utils import secure_filename
from Integration.Admin.db_utils_users import *
from Integration.Core.api_error import Unauthorized, ValidationFailure
from Integration.Core.api_response import FailureMsgResponse, InternalErrorResponse, SuccessResponse
from Integration.Core.common_methods import *
from Integration.Core.db_utils import MySQlClient
from flask_jwt_extended import decode_token, jwt_required
from Integration.Core.message import Messages
from Integration.Core.response import FlaskResponse
from config import emailConfig

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
file_handler = logging.FileHandler(app.config["USERS_LOG_FILE"])
formatter = logging.Formatter('%(asctime)s:%(module)s:%(levelname)s:%(message)s')
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)
mail = Mail(app)


#Set up CORS
CORS(app, resources={r"/*": {"origins": "*"}})

@app.route('/users/addupdate', methods=['POST'])
@jwt_required()
def add_update_users():
    token = request.headers.get('Authorization', '').split(' ')[1]
    result = is_token_valid(token)
    if result:
        user_info = get_logged_in_user_info(token)
        data = request.json
        keys_to_check = ['id', 'username', 'email', 'role_id', 'is_active', 'name_of_company',
                         'acronym_of_company', 'address_of_company', 'GSTIN', 'designation', 'mobile_no',
                         'name_of_person']
        is_valid = is_data_valid(data,keys_to_check)
        if(is_valid):
            id = data.get('id')
            email = data.get('email')
            password = data.get('password')
            role_id = data.get('role_id')
            created_by =  user_info['user_id']
            modified_by = user_info['user_id']
            is_active = data.get('is_active')
            username = data.get('username')
            companyName = data.get('name_of_company')
            companyAcronym = data.get('acronym_of_company')
            companyAddress = data.get('address_of_company')
            gstin = data.get('GSTIN')
            designation = data.get('designation')
            mobileNo = data.get('mobile_no')
            personName = data.get('name_of_person')
            if(id == 0):
                #add user
                user_exists = check_username_exists(username)
                if user_exists:
                     return FailureMsgResponse(True,Messages.USERNAMEEXISTS.value).send()
                else:
                    result = insert_users(username, email, password, role_id, created_by, is_active,
                                          companyName, companyAcronym, companyAddress, gstin, designation,
                                          mobileNo, personName)
                    if not isinstance(result, int):
                        raise InternalErrorResponse(False,Messages.FAILURE.value,result).send()                    
                    elif isinstance(result, int) and result > 0:
                        response_data = {
                            'id': result,
                        }
                        try:
                            msg = Message(
                                'Registered With SECI', sender=emailConfig.MAIL_USERNAME, recipients=[email])
                            msg.html = render_template(
                                emailConfig.ADD_USER, name=personName, username=username, password=password)
                            mail.send(msg)
                        except Exception as e:
                            app.logger.error(f"Failed to send email: {e}")
                            return InternalErrorResponse(False, Messages.EMAIL_SEND_FAILURE.value, str(e)).send()
                        return SuccessResponse(False,Messages.ADDED.value,response_data).send()
            elif(id > 0):
                #update user
                result = update_users(username, email, role_id, modified_by, is_active, 
                                      companyName, companyAcronym, companyAddress, gstin, designation,
                                      mobileNo, personName, id)
                if not isinstance(result, int) and not result > 0:
                    raise InternalErrorResponse(True,Messages.FAILURE.value,result).send()
                elif(result > 0):
                    response_data = {
                        'id': result,
                    }
                    try:
                        msg = Message('Registered information update with SECI',
                                      sender=emailConfig.MAIL_USERNAME, recipients=[email])
                        msg.html = render_template(emailConfig.UPDATE_USER, name=personName, mobileno=mobileNo,
                                                   designation=designation, companyname=companyName)
                        mail.send(msg)
                    except Exception as e:
                        app.logger.error(f"Failed to send email: {e}")
                        return InternalErrorResponse(False, Messages.EMAIL_SEND_FAILURE.value, str(e)).send()
                    return SuccessResponse(False,Messages.UPDATED.value,response_data).send()

        else:
            raise ValidationFailure(Messages.ERROR_INVALID_INPUT.value)

    else:
        raise Unauthorized(Messages.ERROR_INVALID_TOKEN.value)
    

#select users by created_by id
@app.route('/users/getall', methods=['GET'])
@jwt_required()
def select_all_users():
    token = request.headers.get('Authorization', '').split(' ')[1]
    result = is_token_valid(token)
    if result:
        user_info = get_logged_in_user_info(token)
        result =  select_users(user_info['user_id'],user_info['role_id'])
        print(result)
        response_data = {
            'list': result
        }
        if isinstance(result, str): 
            return FailureMsgResponse(True,result).send()
        elif len(result) > 0:
            return SuccessResponse(False,Messages.SUCCESS.value,response_data).send()
        else:
            return SuccessResponse(False,Messages.RECORD_NOT_FOUND.value,response_data).send()          
    else:
        raise Unauthorized(Messages.ERROR_INVALID_TOKEN.value)
    

@app.route('/users/action', methods=['POST'])
@jwt_required()
def userAction():
    token = request.headers.get('Authorization', '').split(' ')[1]
    result = is_token_valid(token)
    if result:
        data = request.json
        keys_to_check = ['is_deleted', 'is_active', 'discom_id']

        if (is_data_valid(data, keys_to_check)):
            is_action = action(data.get('is_active'), data.get(
                'is_deleted'), data.get('discom_id'))
            if is_action:
                response = FlaskResponse(
                    isSuccess=True, data=is_action, message="Success!")
                return jsonify(response.to_dict()), 200
            else:
                response = FlaskResponse(
                    isSuccess=False, data=is_action, message="Delete failed")
                return jsonify(response.to_dict()), 401
    else:
        response = FlaskResponse(
            isSuccess=False, message=Messages.ERROR_INVALID_TOKEN.value)
        return jsonify(response[0].to_dict()), 401
    

@app.route('/users/getprofile', methods=['GET'])
@jwt_required()
def select_users_profile():
    token = request.headers.get('Authorization', '').split(' ')[1]
    result = is_token_valid(token)
    if result:
        user_info = get_logged_in_user_info(token)
        result =  users_profile(user_info['user_id'],user_info['role_id'])
        response_data = {
            'list': result
        }
        if isinstance(result, str): 
            return FailureMsgResponse(True,result).send()
        elif len(result) > 0:
            return SuccessResponse(False,Messages.SUCCESS.value,response_data).send()
        else:
            return SuccessResponse(False,Messages.RECORD_NOT_FOUND.value,response_data).send()          
    else:
        raise Unauthorized(Messages.ERROR_INVALID_TOKEN.value)
    

@app.route('/users/getallemployees', methods=['GET'])
@jwt_required()
def select_all_employees():
    token = request.headers.get('Authorization', '').split(' ')[1]
    result = is_token_valid(token)
    if result:
        result =  select_employees()
        response_data = {
            'list': result
        }
        if isinstance(result, str): 
            return FailureMsgResponse(True,result).send()
        elif len(result) > 0:
            return SuccessResponse(False,Messages.SUCCESS.value,response_data).send()
        else:
            return SuccessResponse(False,Messages.RECORD_NOT_FOUND.value,response_data).send()          
    else:
        raise Unauthorized(Messages.ERROR_INVALID_TOKEN.value)
   