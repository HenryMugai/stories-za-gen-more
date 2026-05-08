from flask import Blueprint, jsonify

engagement_bp = Blueprint('engagement', __name__)


# Test route
@engagement_bp.route("/test", methods=["GET"])
def test_engagement():
    return jsonify({
        "message": "Engagement routes working 🚀"
    })