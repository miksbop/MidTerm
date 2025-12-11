#api.py (Gets profile data from Steam)

import requests #library for HTTP requests
import xml.etree.ElementTree as ET #XML parser for reading Steam's XML profile data (AI Suggested)

#Fetch steam inventory JSON by using requests, followed slides from November 10th
def fetch_inventory_no_libs(steamid64, appid=440, contextid=2, lang="english", count=2000):
    
    url = f"https://steamcommunity.com/inventory/{steamid64}/{appid}/{contextid}?l={lang}&count={count}"
    try:
        response = requests.get(url, headers = {"User": "tf2Scraper"}, timeout=1000) #sends GET request to url, headers helped with steam rate limitting (suggested fix by AI)
        response.raise_for_status() # Raise errors
        data = response.json() #Parses data as JSON
        return data #returns as dict
    
    #Error handling based on slides, covers several bases
    except requests.exceptions.HTTPError as errh:
        print("HTTP Error:", errh)
    except requests.exceptions.ConnectionError as errc:
        print("Connection Error:", errc)
    except requests.exceptions.Timeout as errt:
        print("Timeout Error:", errt)
    except requests.exceptions.RequestException as err:
        print("Something went wrong:", err)

def fetch_profile_info(steamid64):

    #Fetches the profile XML, returning the username and avatar
    #Returns on success: { "username": <str>, "avatar": <str avatar URL> }

    #XML endpoint for steamprofiles (AI Assistance)
    url = f"https://steamcommunity.com/profiles/{steamid64}/?xml=1"
    headers = {"User": "tf2Scraper"}
    try:
        response = requests.get(url, headers = {"User": "tf2Scraper"}, timeout= 1000)
        response.raise_for_status()
        raw = response.content
        #Parses the data into an XML tree
        tree = ET.fromstring(raw) 
        #Store the player name
        persona = tree.findtext("steamID") or tree.findtext("steamID64") or "Unknown" 
        avatar = tree.findtext("avatarFull") or tree.findtext("avatar") or ""

        #Store data in a dictionary so XML isn't needed in other parts of app
        return {"username": persona, "avatar": avatar}
    except requests.exceptions.HTTPError as errh:
        print("HTTP Error:", errh)
    except requests.exceptions.ConnectionError as errc:
        print("Connection Error:", errc)
    except requests.exceptions.Timeout as errt:
        print("Timeout Error:", errt)
    except requests.exceptions.RequestException as err:
        print("Something went wrong:", err)