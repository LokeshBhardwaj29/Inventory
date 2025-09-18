from datetime import datetime
from flask import jsonify, request
from flask_cors import CORS, cross_origin
from Integration import app
import logging
import logging.config
from Integration.Admin.db_utils_role import select_roles
from Integration.Admin.db_utils_users import *
from Integration.Core.api_error import Unauthorized, ValidationFailure
from Integration.Core.api_response import FailureMsgResponse, InternalErrorResponse, SuccessResponse
from Integration.Core.common_methods import *
from Integration.Core.db_utils import MySQlClient
from flask_jwt_extended import decode_token, jwt_required
from Integration.Core.message import Messages
from Integration.Core.response import FlaskResponse

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
file_handler = logging.FileHandler(app.config["ROLES_LOG_FILE"])
formatter = logging.Formatter('%(asctime)s:%(module)s:%(levelname)s:%(message)s')
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)


#Set up CORS
CORS(app, resources={r"/*": {"origins": "*"}})


@app.route('/roles/getall', methods=['GET'])
@jwt_required()
def select_all_roles():
    token = request.headers.get('Authorization', '').split(' ')[1]
    result = is_token_valid(token)
    if result:
        result =  select_roles()
        if isinstance(result, str): 
            return FailureMsgResponse(True,result).send()
        elif len(result) > 0:
            response_data = {
                'list': result            
            }
            return SuccessResponse(False,Messages.SUCCESS.value,response_data).send()
        else:
            return FailureMsgResponse(True,Messages.RECORD_NOT_FOUND.value).send()          

    else:
        raise Unauthorized(Messages.ERROR_INVALID_TOKEN.value)



