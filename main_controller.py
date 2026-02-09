import requests
import json
import threading
from flask import Flask, request, jsonify
amrIP = "192.168.100.85:8090"
mapID = 26
serverIP = "0.0.0.0"
serverPort = 5000
test111 = {
    "testcon3": {"name": "con3", "ori": 4.743},
    "A1": {"name": "con1", "ori": 0.04},
    "B2": {"name": "con2", "ori": 0.04},
    "C3": {"name": "Charge"}
}
app = Flask(__name__)
def moveAMR(x, y, ori=None, move_type="standard"):
    url = f"http://{amrIP}/chassis/moves"
    payload = {
        "creator": "AerkKungCNX",
        "type": move_type,
        "target_x": x,
        "target_y": y
    }
    if ori is not None:
        payload["target_ori"] = ori
    if move_type == "charge":
        payload["charge_retry_count"] = 3
        print(f"Sending '{move_type}' command to coordinate ({x:.3f}, {y:.3f})...")
    elif ori is not None:
        print(f"Sending '{move_type}' command to coordinate ({x:.3f}, {y:.3f}) with orientation {ori:.2f}...")
    else:
        print(f"Sending '{move_type}' command to coordinate ({x:.3f}, {y:.3f}) (no orientation specified)...")
    try:
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()
        print(f"Robot command sent successfully! Response: {response.json()}")
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error sending move command to robot: {e}")
        return None
def alibabaraga(point_name, map_id):
    map_url = f"http://{amrIP}/maps/{map_id}?format=json"
    print(f"Looking for coordinates of point '{point_name}' on map ID {map_id}...")
    try:
        response = requests.get(map_url, timeout=5)
        response.raise_for_status()
        map_data = response.json()
        overlays_string = map_data.get("overlays")
        if not overlays_string:
            print("Error: 'overlays' data not found in map response.")
            return None
        overlays_data = json.loads(overlays_string)
        for feature in overlays_data.get("features", []):
            geometry = feature.get("geometry", {})
            properties = feature.get("properties", {})
            if geometry.get("type") == "Point" and properties.get("name") == point_name:
                coords = geometry.get("coordinates")
                if coords and len(coords) == 2:
                    print(f"Found point '{point_name}' at coordinates: {coords}")
                    return {"x": coords[0], "y": coords[1]}
        print(f"Error: Point '{point_name}' could not be found on map {map_id}.")
        return None
    except requests.exceptions.RequestException as e:
        print(f"Error fetching map data: {e}")
        return None
    except json.JSONDecodeError:
        print("Error: Failed to parse the 'overlays' JSON string.")
        return None
def move_to_point(point_name, device_id, manual_ori):
    print(f"\n--- Trigger received from device {device_id}, moving to '{point_name}' with manual ori: {manual_ori} ---")
    coordinates = alibabaraga(point_name, mapID)
    if coordinates:
        move_type = "standard"
        if device_id == "C3":
            move_type = "charge"
            print("Device C3 detected, setting move type to 'charge'.")
        moveAMR(coordinates["x"], coordinates["y"], manual_ori, move_type=move_type)
    else:
        print(f"--- Move to '{point_name}' failed. ---")
@app.route('/trigger', methods=['POST'])
def handle_trigger():
    device_id = request.form.get("device_id")
    if not device_id:
        return jsonify({"error": "device_id is required"}), 400
    point_info = test111.get(device_id)
    if not point_info:
        return jsonify({"error": f"Device ID '{device_id}' not recognized"}), 404
    point_name = point_info["name"]
    manual_ori = point_info.get("ori")
    print(f"Trigger from {device_id} received. Corresponding point: {point_name}, Manual Ori: {manual_ori}")
    move_thread = threading.Thread(target=move_to_point, args=(point_name, device_id, manual_ori))
    move_thread.start()
    return jsonify({"status": "ok", "message": f"Command received to move robot to {point_name}"}), 200
print(f"Script name is: {__name__}")
if __name__ == "__main__":
    print("ง่วงนอนชิบหาย")
    print(f"Points: {test111}")
    print(f"Listening for ESP on {serverIP}:{serverPort}/trigger")
    app.run(host=serverIP, port=serverPort, threaded=True)
    print("หยุด webserver ละจ้าาา")
else:
    print("Script is being imported, not run directly. Server will not start naja") #in case import main_controller.py by another program