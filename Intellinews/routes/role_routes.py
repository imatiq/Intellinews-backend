from flask import Blueprint
import  Intellinews.controllers.role_controller as rc

# import Intellinews.controllers.news_controller as nc

userRole_bp = Blueprint('userRole_bp', __name__)
@userRole_bp.route('/users_count', methods=['GET'])
def total_users():
    return rc.get_total_users()

@userRole_bp.route('/admins_count', methods=['GET'])
def total_admins():
    return rc.get_total_admins()

@userRole_bp.route('/get_users', methods=['GET'])
def all_users():
    return rc.get_all_users()

@userRole_bp.route('/get_admins', methods=['GET'])
def all_admins():
    return rc.get_all_admins()
