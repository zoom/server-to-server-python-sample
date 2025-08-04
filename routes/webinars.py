from flask import Flask, g, jsonify, request, Blueprint
import requests
from dotenv import load_dotenv
import os

#  Load and access environment variables from .env
load_dotenv()     
ZOOM_API_BASE_URL = "https://api.zoom.us/v2"

# Create a Blueprint for the webinars routes
webinars_bp = Blueprint('webinars', __name__)

# Define the routes

# Get a webinar
# https://developers.zoom.us/docs/api/rest/reference/zoom-api/methods/#operation/webinar
@webinars_bp.route('/webinars/<webinar_id>', methods=['GET'])
def get_webinar(webinar_id):
    headers=g.header_config
    try:
        response = requests.get(f"{ZOOM_API_BASE_URL}/webinars/{webinar_id}", headers=headers)
        response.raise_for_status()
        data = response.json()
        return jsonify(data)
    except requests.RequestException as err:
        return jsonify({
            'error': str(err),
            'message': f"Error getting webinar with ID: {webinar_id}"
        }), 500

# List webinar panelists
# https://developers.zoom.us/docs/api/rest/reference/zoom-api/methods/#operation/webinarPanelists
@webinars_bp.route('/webinars/<webinar_id>/panelists', methods=['GET'])
def get_webinar_panelists(webinar_id):
    headers=g.header_config
    try:
        # Get query parameters
        page_size = request.args.get('page_size', '30')
        
        # Build URL with parameters
        url = f"{ZOOM_API_BASE_URL}/webinars/{webinar_id}/panelists"
        params = {'page_size': page_size}
        
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()
        data = response.json()
        return jsonify(data)
    except requests.RequestException as err:
        return jsonify({
            'error': str(err),
            'message': f"Error getting webinar panelists for webinar with ID: {webinar_id}"
        }), 500
        
# List webinar participants
# https://developers.zoom.us/docs/api/meetings/#tag/webinars/get/past_webinars/{webinarId}/participants
@webinars_bp.route('/past_webinars/<webinar_id>/participants', methods=['GET'])
def get_webinar_participants(webinar_id):
    headers=g.header_config
    try:
        # Get query parameters
        page_size = request.args.get('page_size', '300')
        
        # Build URL with parameters
        url = f"{ZOOM_API_BASE_URL}/past_webinars/{webinar_id}/participants"
        params = {'page_size': page_size}
        
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()
        data = response.json()
        return jsonify(data)
    except requests.RequestException as err:
        return jsonify({
            'error': str(err),
            'message': f"Error getting webinar participants for webinar with ID: {webinar_id}"
        }), 500