import json


def run_inventory_play():

    # Load the text file for the inventory to display it. with() statement is used to automatically close an open file
    with open("tf2_inventory.txt", "r") as in_tfile:
        in_invTxt = in_tfile.read()
        #with has an impled __exit()__ method that is working behind the scenes to close
        #the file at the end of the code block.

    # Load the JSON file
    with open("tf2_inventory.json", "r") as in_jfile:
        in_invJson = json.load(in_jfile)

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

#==print results=====
    for merc in mercenaries:
        print(f"{merc}: {mercenaries[merc]}") #loops through dictionary to print each mercenary count
    
    #printing all others

    print(f"Misc: {miscCount}")
    print(f"Multi Class: {multiClassCount}")
    print(f"All Class: {allClassCount}")

    #Counting total Number of items in a player's inventory
    totalCount = 0
    for merc in mercenaries:
        totalCount += mercenaries[merc] #loop through all mercs, adding their values to total
    totalCount += (miscCount + multiClassCount + allClassCount) #add all other values
    print(f"The total number of items in the players' inventory: {totalCount}")
#===End of Class Counts===============

#===GOAL: Search if a user has a given item in their inventory===
    item = input("Input an item to search for:")
    print(f"You're searching for: {item}")
    for desc in in_invJson["descriptions"]: #loops through descriptions to search for item name
            if desc["market_name"] == item: #if the inputted item matches a stored name in the inv file, print item
                print(f"Player has item: {item}.")
                exists = True #set the item existence to true, otherwise once it finds the item it'll also print "Player doesn't have item".
                break
            else: #if item doesn't exist, set exists to false, but continue looping until all items are searched through
                exists = False    
    if exists == False: 
        print(f"Player doesn't have item: {item}")

if __name__ == "__main__":
    run_inventory_play()