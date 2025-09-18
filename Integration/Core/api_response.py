from http import HTTPStatus
class ApiResponse:
    def __init__(self, status_code, is_error, status, message):
        self.status_code = status_code
        self.is_error = is_error
        self.status = status
        self.message = message
    def prepare(self):
        response_data = self.prepare_json_response()
        return response_data
    def send(self):
        return self.prepare(), self.status_code
    def prepare_json_response(self):
        clone = self.__dict__.copy()
        return {k: v for k, v in clone.items() if v is not None}
class SuccessResponse(ApiResponse):
    def __init__(self, is_error, message="Success", data=None):
        super().__init__(HTTPStatus.OK, is_error, HTTPStatus.OK.phrase, message)
        if data:
            self.response_data = data
    def send(self):
        return super().send()
class AuthFailureResponse(ApiResponse):
    def __init__(self, is_error, message="Authentication Failure"):
        super().__init__(HTTPStatus.UNAUTHORIZED, is_error, HTTPStatus.UNAUTHORIZED.phrase, message)
class NotFoundResponse(ApiResponse):
    def __init__(self, is_error, message="Not Found", data=None):
        super().__init__(HTTPStatus.NOT_FOUND, is_error, HTTPStatus.NOT_FOUND.phrase, message)
        if data:
            self.response_data = data
    def send(self):
        return super().send()
class ForbiddenResponse(ApiResponse):
    def __init__(self, is_error, message="Forbidden"):
        super().__init__(HTTPStatus.FORBIDDEN, is_error, HTTPStatus.FORBIDDEN.phrase, message)
class BadRequestResponse(ApiResponse):
    def __init__(self, is_error, message="Bad Parameters", data=None):
        super().__init__(HTTPStatus.BAD_REQUEST, is_error, HTTPStatus.BAD_REQUEST.phrase, message)
        if data:
            self.response_data = data
    def send(self):
        return super().send()
class InternalErrorResponse(ApiResponse):
    def __init__(self, is_error, message="Internal Error", data=None):
        super().__init__(HTTPStatus.INTERNAL_SERVER_ERROR, is_error, HTTPStatus.INTERNAL_SERVER_ERROR.phrase, message)
        if data:
            self.response_data = data
    def send(self):
        return super().send()
class SuccessMsgResponse(ApiResponse):
    def __init__(self, is_error, message):
        super().__init__(HTTPStatus.OK, is_error, HTTPStatus.OK.phrase, message)
class FailureMsgResponse(ApiResponse):
    def __init__(self, is_error, message):
        super().__init__(HTTPStatus.BAD_REQUEST, is_error, HTTPStatus.BAD_REQUEST.phrase, message)
class AccessTokenErrorResponse(ApiResponse):
    def __init__(self, is_error, message="Access Token Unauthorized", data=None):
        super().__init__(HTTPStatus.UNAUTHORIZED, is_error, HTTPStatus.UNAUTHORIZED.phrase, message)
        if data:
            self.response_data = data
    def send(self):
        return super().send()
class ValidationFailureErrorResponse(ApiResponse):
    def __init__(self, is_error, message="Validation Error", error=None, data=None):
        super().__init__(HTTPStatus.UNPROCESSABLE_ENTITY, is_error, HTTPStatus.UNPROCESSABLE_ENTITY.phrase, message)
        if error:
            self.error = error
        if data:
            self.response_data = data
    def send(self):
        return super().send()
class TokenRefreshResponse(ApiResponse):
    def __init__(self, is_error, message, access_token, refresh_token):
        super().__init__(HTTPStatus.OK, is_error, HTTPStatus.OK.phrase, message)
        self.access_token = access_token
        self.refresh_token = refresh_token
    def send(self):
        return super().send()