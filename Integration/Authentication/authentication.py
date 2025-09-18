#from datetime import datetime
from flask import jsonify, request
from Integration import app
import logging
import logging.config
import requests
from Integration.Authentication.db_utils_authentication import check_username_password, resetPassword, save_user_login_history, update_logout_time
from Integration.Core.api_error import ValidationFailure
from Integration.Core.api_response import AccessTokenErrorResponse, FailureMsgResponse, SuccessResponse
from Integration.Core.common_methods import *
from Integration.Core.db_utils import MySQlClient
from flask_jwt_extended import JWTManager, create_access_token, get_jwt, jwt_required
from flask_cors import CORS, cross_origin
from Integration.Core.message import Messages
from Integration.Core.response import FlaskResponse
import datetime

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
file_handler = logging.FileHandler(app.config['AUTHENTICATION_LOG_FILE'])
formatter = logging.Formatter('%(asctime)s:%(module)s:%(levelname)s:%(message)s')
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)

#blacklisted_tokens = set()
CORS(app, resources={r"/*": {"origins": "*"}})

@app.route('/auth/signin', methods=['POST'])
@cross_origin() 
def login():
    data = request.json

    print(f"Received data: {data}")

    keys_to_check = ['username', 'password' , 'ipaddress'] 
    is_valid = is_data_valid(data,keys_to_check)
    if(is_valid):

        username = data.get('username')
        password = data.get('password')
        ipaddress = data.get('ipaddress')
        result =  check_username_password(username,password)
        if result:
            if result[0]['is_deleted'] == 1:
                return SuccessResponse(True,Messages.USER_BLOCKED.value).send() 
            elif result[0]['is_active'] == 0:
                return SuccessResponse(True,Messages.USER_INACTIVE.value).send() 
            else:
                try:
                    # Set the expiration time to 1 hour from login time
                    expiration_delta = datetime.timedelta(hours=1)  # Set the expiration delta to 1 hour
                    # Generate access token
                    token = create_access_token(identity=username,expires_delta=expiration_delta)
                except Exception as e:
                    logger.info(f'Unable to generate access token for user: {username} \n {e}')
                    return FailureMsgResponse(True,str(e)).send()

                try:
                    user_info = get_logged_in_user_info(token)
                    session_id = get_random_id()
                    rows_affected = save_user_login_history(session_id, user_info['user_id'], ipaddress)
                    if rows_affected == 1:
                        response_data = {
                            'access_token': token,
                            "role_id": result[0]['role_id'],
                            "username":result[0]['username'],
                            "session_id": session_id
                        }
                        return SuccessResponse(False,Messages.SUCCESS.value,response_data).send()

                    else:
                        logger.info(f'Unable to save login history for user: {username}')  # \n {e}
                        # Messages.FAILURE.value
                        return FailureMsgResponse(True, ipaddress).send()
            
                except Exception as e:                
                    return FailureMsgResponse(True,str(e)).send()        
        else:

            return SuccessResponse(True,Messages.INVALID_AUTHENTICATION.value).send() 
    
    else:
        raise ValidationFailure(Messages.ERROR_INVALID_INPUT.value)



@app.route('/auth/logout', methods=['POST'])
@jwt_required()
def logout():
    token = request.headers.get('Authorization', '').split(' ')[1]
    if(is_token_valid(token)):    
        jti = get_jwt()['jti']
        data = request.json
        session_id = data.get('session_id')
        result = update_logout_time(session_id)
        if result > 0:
            blacklisted_tokens.add(jti)
            return SuccessResponse(False,Messages.SUCCESS.value).send()
        else:
            return FailureMsgResponse(True, Messages.FAILURE.value).send()  

    else:
        raise AccessTokenErrorResponse(True)


@app.route('/auth/change-password', methods=['POST'])
@jwt_required()
def reset_password():
    token = request.headers.get('Authorization', '').split(' ')[1]
    result = is_token_valid(token)
    if result:
        data = request.json
        username = get_logged_in_username(token)
        user_id, role_id = get_id_by_username(username)
        keys_to_check = ['old_password', 'new_password']
        is_valid = is_data_valid(data, keys_to_check)
        if is_valid:
            oldPassword = data.get('old_password')
            newPassword = data.get('new_password')
            result = resetPassword(user_id, oldPassword, newPassword)
            if not isinstance(result, int):
                response = FlaskResponse(
                    isSuccess=False, message=Messages.FAILURE.value, error=result)
                return jsonify(response.to_dict()), 500
            elif isinstance(result, int) and result > 0:  # add
                response_data = {
                    'id': result,
                }
                response = FlaskResponse(
                    isSuccess=True, message=Messages.ADDED.value, data=response_data)
                return jsonify(response.to_dict()), 200
            else:
                response = FlaskResponse(
                    isSuccess=False, message=Messages.TRYAGAIN.value, data=response_data)
                return jsonify(response.to_dict()), 200

        else:
            response = FlaskResponse(
                isSuccess=False, message=Messages.ERROR_INVALID_INPUT.value)
            return jsonify(response.to_dict()), 200

    else:
        response = FlaskResponse(
            isSuccess=False, message=Messages.ERROR_INVALID_TOKEN.value)
        return jsonify(response[0].to_dict()), 401
