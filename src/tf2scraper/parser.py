#parser.py (Code from Midterm, returns counts of items)

def parse_inventory(in_invJson):
    try:
        #initializing variables
        miscCount= 0 #items with no class, accounting for crates, tools, etc.
        multiClassCount = 0 #items usable by multiple classes (but not all)
        allClassCount = 0 #items usable by all 9 classes

        #mercenaries dictionary is created because each mercenary is bound to have a count,
        #declaring as seperate variables leads to unnecessary if/else statements
        mercenaries = { 
            "Scout": 0,
            "Soldier": 0,
            "Pyro": 0,
            "Demoman": 0,
            "Heavy": 0,
            "Engineer": 0,
            "Medic": 0,
            "Sniper": 0,
            "Spy": 0,
        }

    #==========GOAL: Print item count for each class, along with misc=============

    #-It's important to note that within the json file, an asset list represents each unique item someone owns identified by an "assetid".
    # It contains no readable details about the item beyond its basic identifiers(assetid,classid,instanceid).

    #-A description list explains what the item actually is. It's the readable portion of an items contents, providing the
    # name, quality, etc.
    #  
    #-Looping through just the assets would allow returning the counts of how many items are in a inventory, 
    # but it wouldn't include any details like name, quality, etc.
    # On the other hand, looping through only the descriptions key would return each UNIQUE item, but fails to account for
    # duplicates because it's purely a description of each item in the inventory. 
    # 
    #-The links between assets and dictionaries is "classid_instanceid":
    # -"classid" represents the type of item: (Scattergun)
    # -"instanceid" represents different types of items: (Ex. Unique, Strange, Etc.)
    # -"assetid" is what distinguishes items with these shared qualities from one another.

    #-----------------------------------------------------------------------
    #Construct a lookup table for descriptions
    #
    #-Descriptions contain the readable details of an item(name, quality, etc.)
    #-Each item gets indexed by "classid_instanceid" to be found in asset data later (accounting for dupes)
        lookup_table = {}

        #loop through the descriptions and store them
        for item in in_invJson["descriptions"]:
            classid = item["classid"] #type of item
            instanceid = item["instanceid"] #varient of item
            key = f"{classid}_{instanceid}" #creates the lookup key
            lookup_table[key] = item #stores the items description within the lookup_table

        #'expanded' saves an entry for each asset, so when the gui displays an inventory
        #several of the same item can be visibile. (AI suggested as way to connect assets to GUI)

        expanded = [] 

        #loop through the assets to account for multiples of an item
        for asset in in_invJson["assets"]:
            classid = asset["classid"]
            instanceid = asset["instanceid"]
            lookup_key = f"{classid}_{instanceid}" #builds the search term for the lookup_table

            #find the matching description for a given asset
            if lookup_key in lookup_table:
                desc = lookup_table[lookup_key]
            else: 
                #data was incorrectly structured
                print("Error")
                break

            #Get the market_name for an item, which is the base name for an item.
            #(Player's can rename items, which can cause confusion when looking through a list of expected items.)
            name = desc.get("market_hash_name", desc.get("name", "Unknown Item"))

            #Adds an entry to 'expanded' for each individual item that will be displayed in the GUI list.
            expanded.append({
                "name": name,
                "tags": desc.get("tags", []),
                "classid": classid,
                "instanceid": instanceid
            })

            tempClassCount = [] #resets list on a per item basis

            #Search through all the tags in a description, giving details like
            #class, quality, etc. In this case it's searching for Class.
            for tag in desc["tags"]:
                if tag["category"] == "Class": #check only for class
                    tempClassCount.append(tag["internal_name"]) #save the name of class into temp list

            #assign the classCount to the correct group depending on the tempClassCount size.

            if len(tempClassCount) == 1:
                merc = tempClassCount[0] #doesn't need to specify which class is inputted if only 1 is saved. [0] will be 1 of the 9 mercs.
                if merc in mercenaries:
                    mercenaries[merc] +=1 #add to the count of merc saved in temp list

            elif len(tempClassCount) > 1 and len(tempClassCount) < 9:
                multiClassCount +=1 #adds to multiclass count (wearable by 2-8 but not all)
            elif len(tempClassCount) == 9:
                allClassCount +=1 #adds to allclass count (wearable by all 9)
            else:
                miscCount += 1 #adds to miscCount where no class can equip (crate, tool, etc)


        #Counting total Number of items in a player's inventory
        totalCount = 0
        for merc in mercenaries:
            totalCount += mercenaries[merc] #loop through all mercs, adding their values to total
        totalCount += (miscCount + multiClassCount + allClassCount) #add all other values
        #print(f"The total number of items in the players' inventory: {totalCount}")

    # build dictionary of counts for GUI use 
        class_counts = {
            "mercenary_counts": mercenaries,
            "miscCount": miscCount,
            "multiClassCount": multiClassCount,
            "allClassCount": allClassCount,
            "totalCount": totalCount
    }

        # Builds an icon map to quickly find the icon for each item 
        # Key = "classid_instanceid"
        # Worked with AI to get this map
        icon_map = {}
        for item in in_invJson.get("descriptions", []):
            key = f"{item['classid']}_{item['instanceid']}"
            icon = item.get("icon_url", "")
            if icon:
                icon_map[key] = "https://steamcommunity-a.akamaihd.net/economy/image/" + icon

        return {
            "expanded": expanded,
            "class_counts": class_counts,
            "icon_map": icon_map,
        }
    
    except Exception as e:
        #Returns error if anything goes wrong during parsing
        print("parser error:", e)
        raise
