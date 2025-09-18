from enum import Enum

class Messages(Enum):
    ADDED = "Saved successfully."
    UPDATED = "Updated successfully."
    DELETED = "Deleted successfully."
    TRYAGAIN = "Please try again."
    ERROR_NOT_FOUND = "The requested record was not found."
    ERROR_INVALID_INPUT = "The input provided is invalid."
    INFO_PROCESSING = "Processing your request, please wait."
    ERROR_INVALID_TOKEN = "Invalid token"
    SUCCESS = "Success"
    FAILURE = "Failure"
    RECORD_NOT_FOUND = "No record exists."
    USER_BLOCKED = "Blocked user, please contact administrator."
    USER_INACTIVE = "Inactive user, please contact administrator."
    USERNAMEEXISTS = "Username in use."
    INVALID_AUTHENTICATION = "Invalid username or password"
    EMAIL_SEND_FAILURE = "Email could not be sent"
