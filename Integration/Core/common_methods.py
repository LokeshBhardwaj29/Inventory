from datetime import datetime, timezone
import uuid
from flask import jsonify
from flask_jwt_extended import decode_token
import jwt
from Integration import app
from Integration.Core.api_response import AccessTokenErrorResponse, FailureMsgResponse
from Integration.Core.db_utils import MySQlClient

blacklisted_tokens = set()

def is_token_valid(access_token):
    response = check_token_validity(access_token, blacklisted_tokens)
    if isinstance(response, AccessTokenErrorResponse):
        return False
    elif isinstance(response, FailureMsgResponse):
        return False
    else:
        return True

def check_token_validity(jwt_token, blacklisted_tokens):
    try:
        decoded_token = decode_token(jwt_token)
        now = datetime.now(timezone.utc)

        if 'exp' in decoded_token and 'iat' in decoded_token:
            if decoded_token['exp'] > now.timestamp():
                jti = decoded_token.get('jti')
                if jti and jti in blacklisted_tokens:
                    return AccessTokenErrorResponse(True, "Token is blacklisted")
                return True
            else:
                return AccessTokenErrorResponse(True, "Token has expired")
        else:
            return FailureMsgResponse(True, 'Token is missing expiration or issue time')

    except jwt.ExpiredSignatureError:
        return AccessTokenErrorResponse(True, "Token has expired")
    except jwt.InvalidTokenError:
        return AccessTokenErrorResponse(True, "Invalid token")
    except Exception as e:
        return AccessTokenErrorResponse(True, str(e))




def is_data_valid(data, keys):
    """
    Checks if specific keys in the request data are not empty.

    Args:
    - data: Dictionary containing request data.
    - keys: List of keys to check.

    Returns:
    - True if all specified keys are present in 'data' and are not empty.
    - False otherwise.
    """
    if not data:
        return False  # If data is empty or None
    
    for key in keys:
        # Check if the key is present in data and its corresponding value is not empty
        if key not in data:
            return False
    
    return True  # All specified keys are present and non-empty

def get_logged_in_username(access_token):
    try:
        token_decoded = decode_token(access_token)
        return token_decoded['sub']
    except Exception as e:
        return str(e)


def get_id_by_username(username):
    db_client = MySQlClient() 
    try: 
        sql_query = """ select id,role_id from users where username = '{}' """
        result =  db_client.execute_select_query(sql_query.format(username))
        return result[0]['id'],result[0]['role_id']
    except Exception as e:
        return str(e)
    finally:
        if db_client.is_connected():
            db_client.close()


def get_logged_in_user_info(access_token):
    try:
        # Get the username from the access token
        username = get_logged_in_username(access_token)
        
        if isinstance(username, Exception):
            raise username
        
        # Get the user ID by username
        user_id, role_id = get_id_by_username(username)
        
        if isinstance(user_id, Exception):
            raise user_id
        
        return {"username": username, "user_id": user_id, "role_id": role_id}
    except Exception as e:
        return {"error": str(e)}

def get_random_id():
    return str(uuid.uuid4())