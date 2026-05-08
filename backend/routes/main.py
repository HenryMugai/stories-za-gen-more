from flask import Blueprint, render_template

main_bp = Blueprint('main', __name__)

@main_bp.route("/")
def home():
    return render_template("index.html")


@main_bp.route("/experience")
def experience():
    return render_template("experience.html")


@main_bp.route("/result")
def result():
    return render_template("result.html")