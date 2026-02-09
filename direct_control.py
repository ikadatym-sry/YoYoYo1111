from time import sleep
import requests
import json
amrIP = "192.168.0.147:8090"
mapID = 132
orient = {
    "con1": 1.6, #0.04
    "con2": 0.04,
    "con3": 4.743,
    "receive1": 0.01,
    "Charge": None
}
def move_robot(x, y, ori=None, move_type="standard"):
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
def get_point_coordinates(point_name, map_id):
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
def main():
    print("หาว 10 รอบ")
    print("ctrl + c to exit")
    print(f"points: {json.dumps(orient, indent=2)}")
    while True:
        try:
            user_input = input("\nEnter point name (con1, con2, con3, Charge): ").strip()
        except EOFError:
            break
        if user_input.lower() == 'exit':
            print("Exiting...")
            break
        if not user_input:
            continue
        move_type = "standard"
        if user_input == "Charge":
            sleep(8)
            move_type = "charge"
        manual_ori = orient.get(user_input)
        print(f"Processing: Point='{user_input}', Type='{move_type}', Ori={manual_ori}")
        coordinates = get_point_coordinates(user_input, mapID)
        if coordinates:
            move_robot(coordinates["x"], coordinates["y"], manual_ori, move_type=move_type)
        else:
            print(f"Could not find coordinates for point '{user_input}'")
if __name__ == "__main__":
    main()