from rest_framework.exceptions import APIException

class CustomValidationError(APIException):
    status_code = 400
    default_detail = 'Validation error occurred.'
