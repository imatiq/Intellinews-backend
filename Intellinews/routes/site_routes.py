import Intellinews.controllers.site_controller as nc
from flask import Blueprint

news_sites_bp = Blueprint('news', __name__)


# Get all news sites
@news_sites_bp.route('/news-sites', methods=['GET'])
def all_news_sites():
    return nc.get_all_news_sites()


# Get news site by ID
@news_sites_bp.route('/news-sites/<int:nsid>', methods=['GET'])
def news_site(nsid):
    return nc.get_news_site(nsid)


# Create news site
@news_sites_bp.route('/news-sites', methods=['POST'])
def create_news():
    return nc.create_news_site()


# Update news site
@news_sites_bp.route('/news-sites/<int:NSid>/<int:isActive>', methods=['PUT'])
def update_site(NSid, isActive):
    return nc.update_news_site(NSid, isActive)


