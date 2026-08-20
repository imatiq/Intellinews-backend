from flask import Blueprint
import Intellinews.controllers.category_controller as cc

category_bp = Blueprint('category', __name__)

@category_bp.route('/get_categories', methods=['GET'])
def getCatgories():
    return cc.get_categories()


# Create new category
@category_bp.route('/create_category', methods=['POST'])
def CreateCategory():
    return cc.create_category()


# Delete category
@category_bp.route('/delete_category/<int:cid>', methods=['DELETE'])
def DeleteCategory(cid):
    return cc.delete_category(cid)


@category_bp.route('/get_news_by_category', methods=['GET'])
def getNewsByCategory():
    return cc.get_news_by_category()


