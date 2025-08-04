from flask import Flask, g, jsonify, request, Blueprint
import requests
from dotenv import load_dotenv
import os

#  Load and access environment variables from .env
load_dotenv()     
ZOOM_API_BASE_URL = "https://api.zoom.us/v2"

# Create a Blueprint for the meetings routes
meetings_bp = Blueprint('meetings', __name__)

# Define the routes

# Get a meeting
# https://developers.zoom.us/docs/api/rest/reference/zoom-api/methods/#operation/meeting
@meetings_bp.route('/meetings/<meeting_id>', methods=['GET'])
def get_meeting(meeting_id):
    headers=g.header_config
    try:
        response = requests.get(f"{ZOOM_API_BASE_URL}/meetings/{meeting_id}", headers=headers)
        response.raise_for_status()
        data = response.json()
        return jsonify(data)
    except requests.RequestException as err:
        return jsonify({
            'error': str(err),
            'message': f"Error getting meeting with ID: {meeting_id}"
        }), 500

# Get past meeting participants
#https://developers.zoom.us/docs/api/rest/reference/zoom-api/methods/#operation/pastMeetingParticipants
@meetings_bp.route('/past_meetings/<meeting_id>/participants', methods=['GET'])
def get_meeting_participants(meeting_id):
    headers=g.header_config
    try:
        response = requests.get(f"{ZOOM_API_BASE_URL}/past_meetings/{meeting_id}/participants", headers=headers)
        response.raise_for_status()
        data = response.json()
        return jsonify(data)
    except requests.RequestException as err:
        return jsonify({
            'error': str(err),
            'message': f"Error getting participants for meeting with ID: {meeting_id}"
        }), 500
