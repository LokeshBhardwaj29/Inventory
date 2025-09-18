from flask import jsonify, request
from flask_cors import CORS, cross_origin
from Integration import app
import logging
import logging.config
from Integration.SuperAdmin.db_utils_admin import *
from Integration.Core.common_methods import is_token_valid
from Integration.Core.db_utils import MySQlClient
from flask_jwt_extended import decode_token, jwt_required
from Integration.Core.response import FlaskResponse

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
file_handler = logging.FileHandler(app.config["USERS_LOG_FILE"])
formatter = logging.Formatter('%(asctime)s:%(module)s:%(levelname)s:%(message)s')
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)


#Set up CORS
CORS(app, resources={r"/*": {"origins": "*"}})



# Endpoint will get all the external software which can be connected with the current software
@app.route('/users/system/type', methods=['GET'])
@jwt_required()
def connection_system_type():
    token = request.headers.get('Authorization', '').split(' ')[1]
    result = is_token_valid(token)
    if result:
        connection_list = select_connection_list()
        if connection_list:
            response_data = {
                'list': connection_list,
            }
            response = FlaskResponse(isSuccess=True, message="Success!" , data=response_data)
            return jsonify(response.to_dict()), 200
        else:
            response = FlaskResponse(isSuccess=True, message="No record exists."),200
            return jsonify(response.to_dict()), 200
    else:
        response = FlaskResponse(isSuccess= False, message="Invalid token")
        return jsonify(response.to_dict()), 401
    


@app.route('/users/view', methods=['GET'])
@jwt_required()
@cross_origin()
def view_connections():
    token = request.headers.get('Authorization', '').split(' ')[1]
    result = is_token_valid(token)
    if result:
        token_decoded = decode_token(token)
        username = token_decoded['sub']
        connection_list = select_all_connections(username)
        if connection_list:
            response_data = {
                'list': connection_list,
            }
            response = FlaskResponse(
                isSuccess=True, message="Success!", data=response_data)
            return jsonify(response.to_dict()), 200
        else:
            response = FlaskResponse(
                isSuccess=True, message="No record exists.")
            return jsonify(response.to_dict()), 200
    else:
        response = FlaskResponse(isSuccess=False, message="Invalid token")
        return jsonify(response[0].to_dict()), 401
    

@app.route('/users/establish', methods=['POST'])
@cross_origin()
@jwt_required()
def establish_connection():
    
    token = request.headers.get('Authorization', '').split(' ')[1]
    result = is_token_valid(token)
    response_data = {}
    data = request.json
    if result:
        response_data = insert_connection(data.get('username'), data.get('user_id'), data.get('connection_list_id'), data.get('setup_params_meta'))
        response = FlaskResponse(
            isSuccess=True, data=response_data, message="Success!")
        return jsonify(response.to_dict()), 200
    else:
        response = FlaskResponse(isSuccess=False, message="Invalid token")
        return jsonify(response.to_dict()), 401