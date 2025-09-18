class FlaskResponse:
    def __init__(self, isSuccess=True, data=None, error=None, message=None):
        self.isSuccess = isSuccess
        self.data = data
        self.error = error if error is not None else [] 
        self.message = message

    def to_dict(self):
        return {
            'isSuccess': self.isSuccess,
            'response_data': self.data,
            'error': self.error,
            'message': self.message
        }
   
    def add_error(self, error):
        self.error.append(error)