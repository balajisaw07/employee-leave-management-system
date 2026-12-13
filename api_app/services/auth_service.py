from flask_jwt_extended import create_access_token


def create_user_token(employee):
    return create_access_token(identity=str(employee.id), additional_claims={
        "role": employee.role,
        "email": employee.email,
    })
