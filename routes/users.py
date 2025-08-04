from flask import Flask, g, jsonify, request, Blueprint
import requests
from dotenv import load_dotenv
import os

#  Load and access environment variables from .env
load_dotenv()     
ZOOM_API_BASE_URL = "https://api.zoom.us/v2"

# Create a Blueprint for the meetings routes
users_bp = Blueprint('users', __name__)

# Define the routes

# List users
# https://developers.zoom.us/docs/api/rest/reference/user/methods/#operation/users
@users_bp.route('/users', methods=['GET'])
def get_users():
    headers=g.header_config
    try:
        response = requests.get(f"{ZOOM_API_BASE_URL}/users", headers=headers)
        response.raise_for_status()
        data = response.json()
        return jsonify(data)
    except requests.RequestException as err:
        return jsonify({
            'error': str(err),
            'message': "Error getting users"
        }), 500

# Get a user
# https://developers.zoom.us/docs/api/rest/reference/user/methods/#operation/user
@users_bp.route('/users/<user_id>', methods=['GET'])
def get_user(user_id):
    headers=g.header_config
    try:
        response = requests.get(f"{ZOOM_API_BASE_URL}/users/{user_id}", headers=headers)
        response.raise_for_status()
        data = response.json()
        return jsonify(data)
    except requests.RequestException as err:
        return jsonify({
            'error': str(err),
            'message': f"Error getting user with ID: {user_id}"
        }), 500

# Get user settings
# https://developers.zoom.us/docs/api/rest/reference/user/methods/#operation/userSettings
@users_bp.route('/users/<user_id>/settings', methods=['GET'])
def get_user_settings(user_id):
    headers=g.header_config
    try:
        response = requests.get(f"{ZOOM_API_BASE_URL}/users/{user_id}/settings", headers=headers)
        response.raise_for_status()
        data = response.json()
        return jsonify(data)
    except requests.RequestException as err:
        return jsonify({
            'error': str(err),
            'message': f"Error getting user settings for user with ID: {user_id}"
        }), 500

