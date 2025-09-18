from flask import Flask
from Integration.Core.api_response import BadRequestResponse, InternalErrorResponse, AccessTokenErrorResponse, NotFoundResponse, ValidationFailureErrorResponse
from http import HTTPStatus

from Integration.Core.message import Messages

app = Flask(__name__)

def create_error_obj(err):
    return {
        "message": err.message,
        "error": getattr(err, 'errorObj', None)
    }

class GeneralError(Exception):
    def __init__(self, message, error=None):
        super().__init__(message)
        self.message = message
        self.error_obj = error

    def get_code(self):
        if isinstance(self, BadRequest):
            return 400
        if isinstance(self, NotFound):
            return 404
        if isinstance(self, Unauthorized):
            return 401
        if isinstance(self, ValidationFailure):
            return 422
        return 500

class BadRequest(GeneralError):
    pass

class Unauthorized(GeneralError):
    pass

class NotFound(GeneralError):
    pass

class ValidationFailure(GeneralError):
    pass

@app.errorhandler(Exception)
def handle_errors(err):
    if isinstance(err, GeneralError):
        code = err.get_code()
        error_object = create_error_obj(err)
        if code == HTTPStatus.BAD_REQUEST:
            response = BadRequestResponse(True, err.message).send()
        elif code == HTTPStatus.NOT_FOUND:
            response = NotFoundResponse(True, Messages.RECORD_NOT_FOUND.value).send()
        elif code == HTTPStatus.UNAUTHORIZED:
            response = AccessTokenErrorResponse(True, "Access token Unauthorized").send()
        elif code == HTTPStatus.UNPROCESSABLE_ENTITY:
            first_error_message = "Validation Error"
            if isinstance(error_object.get('error'), list) and error_object['error']:
                first_error_message = error_object['error'][0].get('msg', err.message)
            else:
                first_error_message = err.message
            response = ValidationFailureErrorResponse(True, first_error_message).send()
        else:
            response = InternalErrorResponse(True, error_object.get('error')).send()
        return response
    return InternalErrorResponse(True, str(err)).send()