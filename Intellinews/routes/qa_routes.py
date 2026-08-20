from flask import Blueprint
from Intellinews.controllers.qa_controller import ask_question
# from Intellinews.controllers.searching import semantic_search

qa_bp = Blueprint('qa_bp', __name__)  # 🔧 Fixed blueprint name
@qa_bp.route('/ask_query',methods=["GET"])
def ask_query():
    return ask_question()


# @qa_bp.route('/sematic_search',methods=["GET"])
# def search():
#     return semantic_search()