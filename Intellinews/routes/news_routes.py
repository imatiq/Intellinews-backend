import Intellinews.controllers.news_controller as nc
from flask import Blueprint
from Intellinews.controllers.filters_controller import filter_news
from Intellinews.controllers.NewsSummery import summarize

news_bp = Blueprint('news_bp', __name__)  # 🔧 Fixed blueprint name
# Get all news
@news_bp.route('/get_all_news', methods=['GET'])
def getAllNews():
    return nc.get_all_news()

# 🔍 Search news using a query (e.g. from Postman)
@news_bp.route('/search_news_by_keyword', methods=['GET'])
def search_news():
    return nc.search_news_by_keyword()

@news_bp.route('/get_news_by_category', methods =["GET"])
def getNewsByCategory():
    return nc.search_news_by_category()

@news_bp.route('/get_news_by_date', methods=["GET"])
def news_by_date():
    return nc.get_news_by_date()

@news_bp.route('/filter_news', methods=["POST"])
def filterNews():
    return filter_news()

@news_bp.route('/summerize',methods=["POST"])
def gen_sum():
    return summarize()

