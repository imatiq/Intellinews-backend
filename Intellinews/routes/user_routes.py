import Intellinews.controllers.user_controller as uc
from flask import Blueprint

user_bp = Blueprint('users', __name__)

@user_bp.route('/user_by_email', methods=['GET'])
def get_user_by_Email():
    return uc.get_user_by_email()

@user_bp.route('/create_users', methods=['POST'])
def create_user():
    return uc.create_user()

@user_bp.route('/user_auth', methods=['GET'])
def user_auth():
    return uc.user_auth()

@user_bp.route('/delete_user/<string:Email>',methods=["DELETE"])
def delete_user(email):
    return (uc.delete_user(email))

@user_bp.route('/patch_user/<int:id>', methods=['PATCH'])
def patch_user(id):
    return uc.patch_user(id)

@user_bp.route('/update_user/<int:id>', methods=['PUT'])
def update_user(id):
    return uc.update_user(id)
