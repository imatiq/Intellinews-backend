from flask import Blueprint
from Intellinews.controllers.BoobkMark_controller import add_bookmark,remove_bookmark,get_bookmarks

BookMark_bp = Blueprint('BookMark', __name__)

@BookMark_bp.route('/bookmark', methods=['POST'])
def add():
    return add_bookmark()

@BookMark_bp.route('/remove_bookmark', methods=['DELETE'])
def remove():
    return remove_bookmark()
@BookMark_bp.route('/get_bookmarks', methods=['GET'])
def get():
    return get_bookmarks()
