#!/usr/bin/env python3
"""
Script to export data from Zoom S2S API endpoints to CSV format.
This script pulls data from various API endpoints and exports the array data to CSV files.
"""

import requests
import csv
import json
import sys
import os
from typing import Dict, List, Any, Optional
from datetime import datetime

# Configuration
API_BASE_URL = "http://127.0.0.1:5000"
PAGE_SIZE = 300
OUTPUT_DIR = "data"

# Define the endpoints and their corresponding data array keys
ENDPOINTS = {
    # Webinars endpoints
    "webinar_participants": {
        "url_template": "/past_webinars/{id}/participants",
        "data_key": "participants",
        "description": "Webinar Participants"
    },
    "webinar_panelists": {
        "url_template": "/webinars/{id}/panelists", 
        "data_key": "panelists",
        "description": "Webinar Panelists"
    },
    "webinar_details": {
        "url_template": "/webinars/{id}",
        "data_key": None,  # This returns a single object, not an array
        "description": "Webinar Details"
    },
    
    # Meetings endpoints
    "meeting_participants": {
        "url_template": "/past_meetings/{id}/participants",
        "data_key": "participants", 
        "description": "Meeting Participants"
    },
    "meeting_details": {
        "url_template": "/meetings/{id}",
        "data_key": None,  # This returns a single object, not an array
        "description": "Meeting Details"
    },
    
    # Users endpoints
    "users_list": {
        "url_template": "/users",
        "data_key": "users",
        "description": "Users List"
    },
    "user_details": {
        "url_template": "/users/{id}",
        "data_key": None,  # This returns a single object, not an array
        "description": "User Details"
    },
    "user_settings": {
        "url_template": "/users/{id}/settings",
        "data_key": None,  # This returns a single object, not an array
        "description": "User Settings"
    }
}

def make_api_request(endpoint: str, item_id: Optional[str] = None) -> Dict[str, Any]:
    """
    Make a request to the API endpoint and return the response data.
    
    Args:
        endpoint: The endpoint key from ENDPOINTS dictionary
        item_id: Optional ID for endpoints that require an ID parameter
        
    Returns:
        Dictionary containing the API response data
    """
    if endpoint not in ENDPOINTS:
        raise ValueError(f"Unknown endpoint: {endpoint}")
    
    endpoint_config = ENDPOINTS[endpoint]
    url_template = endpoint_config["url_template"]
    
    # Build the URL
    if item_id:
        url = f"{API_BASE_URL}{url_template.format(id=item_id)}"
    else:
        url = f"{API_BASE_URL}{url_template}"
    
    # Add page_size parameter for endpoints that support it
    if endpoint_config["data_key"]:  # Only for endpoints that return arrays
        url += f"?page_size={PAGE_SIZE}"
    
    print(f"Making request to: {url}")
    
    try:
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        print(f"Error making request to {url}: {e}")
        return None

def extract_data_from_response(response_data: Dict[str, Any], data_key: str) -> List[Dict[str, Any]]:
    """
    Extract the array data from the API response.
    
    Args:
        response_data: The API response data
        data_key: The key in the response that contains the array data
        
    Returns:
        List of dictionaries containing the array data
    """
    if not response_data:
        return []
    
    if data_key is None:
        # For single object responses, wrap it in a list
        return [response_data]
    
    if data_key not in response_data:
        print(f"Warning: '{data_key}' not found in response. Available keys: {list(response_data.keys())}")
        return []
    
    data_array = response_data[data_key]
    if not isinstance(data_array, list):
        print(f"Warning: '{data_key}' is not an array. Type: {type(data_array)}")
        return []
    
    return data_array

def write_to_csv(data: List[Dict[str, Any]], filename: str):
    """
    Write data to a CSV file.
    
    Args:
        data: List of dictionaries to write to CSV
        filename: Name of the output CSV file
    """
    if not data:
        print("No data to write to CSV")
        return
    
    # Ensure output directory exists
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    # Get all unique field names from all records
    fieldnames = set()
    for record in data:
        fieldnames.update(record.keys())
    
    fieldnames = sorted(list(fieldnames))
    
    # Write to the data directory
    filepath = os.path.join(OUTPUT_DIR, filename)
    with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)
    
    print(f"Successfully wrote {len(data)} records to {filepath}")

def export_endpoint_data(endpoint: str, item_id: Optional[str] = None, output_filename: Optional[str] = None):
    """
    Export data from a specific endpoint to CSV.
    
    Args:
        endpoint: The endpoint key from ENDPOINTS dictionary
        item_id: Optional ID for endpoints that require an ID parameter
        output_filename: Optional output filename. If not provided, will generate one
    """
    if endpoint not in ENDPOINTS:
        print(f"Unknown endpoint: {endpoint}")
        print(f"Available endpoints: {list(ENDPOINTS.keys())}")
        return
    
    endpoint_config = ENDPOINTS[endpoint]
    
    # Make the API request
    response_data = make_api_request(endpoint, item_id)
    if response_data is None:
        return
    
    # Extract the array data
    data_array = extract_data_from_response(response_data, endpoint_config["data_key"])
    
    if not data_array:
        print("No data found to export")
        return
    
    # Generate output filename if not provided
    if not output_filename:
        # Get current timestamp for filename suffix
        timestamp_suffix = datetime.now().strftime("%Y%m%d_%H%M%S")
        if item_id:
            output_filename = f"{endpoint}_{item_id}_{timestamp_suffix}.csv"
        else:
            output_filename = f"{endpoint}_{timestamp_suffix}.csv"
    else:
        # If custom filename provided, ensure it has timestamp suffix
        if not output_filename.endswith('.csv'):
            output_filename += '.csv'
        
        # Add timestamp suffix if not already present
        timestamp_suffix = datetime.now().strftime("%Y%m%d_%H%M%S")
        if f"_{timestamp_suffix}.csv" not in output_filename:
            # Remove .csv extension, add timestamp suffix, then add .csv back
            base_name = output_filename[:-4] if output_filename.endswith('.csv') else output_filename
            output_filename = f"{base_name}_{timestamp_suffix}.csv"
    
    # Write to CSV
    write_to_csv(data_array, output_filename)

def main():
    """
    Main function to handle command line arguments and execute the export.
    """
    if len(sys.argv) < 2:
        print("Usage: python export_to_csv.py <endpoint> [item_id] [output_filename]")
        print("\nAvailable endpoints:")
        for endpoint, config in ENDPOINTS.items():
            print(f"  {endpoint}: {config['description']}")
        print("\nExamples:")
        print("  python export_to_csv.py webinar_participants 98895415535")
        print("  python export_to_csv.py users_list")
        print("  python export_to_csv.py meeting_participants 123456789")
        return
    
    endpoint = sys.argv[1]
    item_id = sys.argv[2] if len(sys.argv) > 2 else None
    output_filename = sys.argv[3] if len(sys.argv) > 3 else None
    
    # Validate that item_id is provided for endpoints that need it
    if endpoint in ["webinar_participants", "webinar_panelists", "webinar_details", 
                   "meeting_participants", "meeting_details", "user_details", "user_settings"]:
        if not item_id:
            print(f"Error: {endpoint} requires an item_id parameter")
            return
    
    export_endpoint_data(endpoint, item_id, output_filename)

if __name__ == "__main__":
    main() 