import urllib.request
import json
import inventoryPlay #import custom module

#====GOAL: Save steam inv to file=====
# Function to fetch a Steam inventory using only Python's standard libraries, used AI for assistance with api query/save to log.
def fetch_inventory_no_libs(steamid64, appid, contextid, lang="english", count=1000):
    """
    Fetches a public Steam inventory without using external libraries.
    """
    # Construct the request URL with parameters
    url = f"https://steamcommunity.com/inventory/{steamid64}/{appid}/{contextid}?l={lang}&count={count}"
    
    req = urllib.request.Request(url)

    try:
        # Open the URL, read the response, and decode to string
        with urllib.request.urlopen(req, timeout=200) as response:
            data = response.read().decode("utf-8")
            data = json.loads(data)  # Parse JSON into a Python dict
    except Exception as e:
        print(f"[ERROR] Request failed: {e}")
        return None

    # If inventory is missing or private, exit
    if not data or ("assets" not in data and "descriptions" not in data):
        print("[INFO] Inventory might be private or empty.")
        return None

    # Extract asset list and description lookup dictionary
    assets = data.get("assets", [])
    descriptions = { (d["classid"], d["instanceid"]): d for d in data.get("descriptions", []) }

    # Return structured inventory info
    return {"items": assets, "descriptions": descriptions, "raw": data}


# Print inventory items in a readable format
def print_inventory_items(result):
    items = result["items"]
    descriptions = result["descriptions"]

    if not items:
        print("No items found.")
        return

    print(f"\nFound {len(items)} items:\n")
    for asset in items:
        # Look up class/instance ids to get item details
        classid = asset.get("classid")
        instanceid = asset.get("instanceid")
        amount = asset.get("amount", "1")
        desc = descriptions.get((classid, instanceid), {})
        name = desc.get("market_hash_name") or desc.get("name") or "Unknown Item"
        print(f"{name} x {amount}")


# Save both readable text and raw JSON to files
def save_inventory_to_file(result, filename="inventory_log.txt"):
    # Save readable text file
    with open(filename, "w") as f:
        items = result["items"]
        descriptions = result["descriptions"]

        if not items:
            f.write("No items found.\n")
        else:
            f.write(f"Found {len(items)} items:\n\n")
            for asset in items:
                classid = asset.get("classid")
                instanceid = asset.get("instanceid")
                amount = asset.get("amount", "1")
                desc = descriptions.get((classid, instanceid), {})
                name = desc.get("market_hash_name") or desc.get("name") or "Unknown Item"
                f.write(f"{name} x {amount}\n")

    # Save raw JSON with matching base filename
    json_filename = filename.rsplit(".", 1)[0] + ".json"
    with open(json_filename, "w") as jf:
        json.dump(result["raw"], jf, indent=2)

    print(f"[INFO] Inventory saved to {filename} and {json_filename}")


# Run only if script is executed directly
if __name__ == "__main__":

    printAgain = input("Do you want to print a new log file? (y or n)")

    if printAgain == ("y"):
        steam_name = input("Enter your steamID64")
        steamid64 = str(steam_name)  #GOAL: Allow searching any users tf2 steam inventory, with the stiuplation that it requires them to know their steamid64
        #Use https://steamid.io/ to find steamid64
        appid = 440     # AppID for Team Fortress 2
        contextid = 2   # Inventory context (usually 2 for TF2)

    # Fetch and save inventory
        result = fetch_inventory_no_libs(steamid64, appid, contextid)
        if result:
            print_inventory_items(result)  # Display in console
            save_inventory_to_file(result, "tf2_inventory.txt")   # Save readable + JSON
            save_inventory_to_file(result, "tf2_inventory2.txt")  # Save again under another name
        else:
            print("Could not fetch inventory.")

        invChoice = input("Do you also want to run inventoryPlay now? (y or n)")
        if invChoice == "y":
            inventoryPlay.run_inventory_play()
    else:
        inventoryPlay.run_inventory_play()
