#gui.py (Gui)

from PyQt6.QtWidgets import ( #PyQT6 Widgets for window, button, text, labels, layout, etc.
    QApplication, 
    QMainWindow, 
    QPushButton, 
    QLineEdit, 
    QLabel, 
    QVBoxLayout, 
    QHBoxLayout, 
    QListWidget, 
    QWidget
)

from PyQt6.QtCore import ( 
    Qt, #Used for alignment flags(centering images)
    QUrl, #Used by QMediaPlayer to load music
    QSize #Used to resize GIF
)

from PyQt6.QtGui import(
    QPixmap, #Used to show images in QLabel
    QIcon, #Used to change the window Icon to TF2 themed
    QMovie #Used to play GIFs (Heavy, Spy)
)
from PyQt6.QtMultimedia import (
    QMediaPlayer, #Used to play music
    QAudioOutput #Used to control music volume
)

import requests #used to download item icons/profile picture from Steam
import os

# Resolve base directory where gui.py lives (AI SAVE, when I 
# restructured my project all directories got completely broken
# so directories are done by AI to prevent crashing)
import importlib.resources as res
import pathlib

def resolve(path: str) -> str: #<- The AI save
    """Safely resolve a resource path inside the tf2scraper package."""
    try:
        base = res.files("tf2scraper")
        full = base / path
        return str(pathlib.Path(full))
    except Exception as e:
        print(f"resolve() failed for {path}: {e}")
        return ""  # Returning empty string = safe fallback

#Import my api and parser for use in the GUI
from .api import fetch_inventory_no_libs, fetch_profile_info
from .parser import parse_inventory

#https://www.youtube.com/watch?v=Cc_zaUbF4LM layouts within layouts
#helped me understand how I could fulfill my vision of the app's layout

def load_icon(path, size=(20, 20)): #function to load an icon (AI helped with scaling)
    full_path = resolve(path)
    pix = QPixmap(full_path)
    if pix.isNull():
        print(f"Failed to load icon: {full_path}")
        return None
    return pix.scaled(size[0], size[1], Qt.AspectRatioMode.KeepAspectRatio)


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

    #following tutorials at https://www.pythonguis.com/tutorials/pyqt6-creating-your-first-window/
    #worked with AI to help fulfill extra aspects like adding music

        # Music player
        self.audio_output = QAudioOutput()
        self.music_player = QMediaPlayer()
        self.music_player.setAudioOutput(self.audio_output)

        # Load the file (must be .mp3 or .wav)
        self.audio_output.setVolume(0.1)
        self.music_player.setLoops(QMediaPlayer.Loops.Infinite)

        # SAFE music loading
        self.safe_load_music("music/upgrade.mp3")

        #Prepare to store icons and items
        self.icon_map = {} 
        self.expanded_items = []

        #window appearence
        self.setWindowIcon(QIcon(resolve("class_icons/tf2_logo.png"))) #window icon
        self.apply_tf2_theme() #css styling (css blueprint set by AI, edited by me to match my vision)
        self.setWindowTitle("TF2 Item Scraper")
        self.setFixedSize(900,700) #desired size of window

        #container to be central widget
        container = QWidget()
        self.setCentralWidget(container)

        #Stacks Widgets Vertically (QV)
        parentLayout = QVBoxLayout(container) #Stacks Widgets Vertically (QV)

        #//Start of Top Portion of Application (ID input and Submit Button), Each layout container is stacked horizontally (QH)
        top_layout = QHBoxLayout()
        label64 = QLabel("SteamID64") #Label
        top_layout.addWidget(label64)

        #UserInput for steamID
        self.userInput = QLineEdit()
        self.userInput.setPlaceholderText("Enter a valid SteamID64")
        self.userInput.setFixedWidth(360)
        self.userInput.returnPressed.connect(self.load_inventory) #allows pressing enter to submit

        #Get Inventory Button
        self.getInvButton = QPushButton("Load Inventory")
        self.getInvButton.clicked.connect(self.load_inventory)

        #add left side top_layout widgets (input, button)
        top_layout.addWidget(self.userInput)
        top_layout.addWidget(self.getInvButton)

        #add name and profile picture (built into layout for structure)
        profile_layout = QHBoxLayout()
        top_layout.addLayout(profile_layout)
        self.profile_name = QLabel("User not loaded: ")
        self.profile_name.setStyleSheet("font-weight: bold; font-style: 14px;") #signifies empty
        
        #profile picture frame
        self.profile_picture = QLabel()
        self.profile_picture.setFixedSize(32,32)
        self.profile_picture.setScaledContents(True) #Scales image to label
        self.profile_picture.setStyleSheet("border: 2px dotted gray;")
        

        #add right side top_layout widgets (profile name, profile picture)

        profile_layout.addWidget(self.profile_name)
        profile_layout.addWidget(self.profile_picture)
        profile_layout.addStretch()

        parentLayout.addLayout(top_layout)
        top_layout.addStretch() #Removes empty space between elements, addStretch() suggested by AI
        #/ End of top_level setup

        #search bar for searching through a player's items in their inventory
        self.search_bar = QLineEdit()
        self.search_bar.setPlaceholderText("Search items...")
        self.search_bar.setFixedWidth(200)
        self.search_bar.textChanged.connect(self.filter_items) #textChanged response makes search feel more reactive
        self.search_bar.hide() #keep search bar hidden when no inventory is loaded
        self.inventory_label= QLabel("Inventory:")
        parentLayout.addWidget(self.inventory_label)
        parentLayout.addWidget(self.search_bar)
        

        #/start of middle_layout setup (Item list and Item Display)
        middle_layout = QHBoxLayout()
        parentLayout.addLayout(middle_layout)

        middle_left_layout = QVBoxLayout()
        middle_layout.addLayout(middle_left_layout)

        #/start of left side of middle layer (Inventory List)
        self.inv_label = QLabel("") #Loading
        middle_left_layout.addWidget(self.inv_label)

        #Qlist used to show a player's inventory
        self.list = QListWidget()
        self.list.itemSelectionChanged.connect(self.item_selected) #reacts to player selecting an item
        middle_left_layout.addWidget(self.list)
        #/end of left side of middle layer

        #/start of right side of middle layer (Item Preview + Item Name)
        middle_right_layout = QVBoxLayout()

        #widgets
        self.descLabel = QLabel("Item Display:")
        self.item_name = QLabel("MannFinder™ 2025")
        self.item_quality = QLabel("")
        self.item_name.setAlignment(Qt.AlignmentFlag.AlignBottom)

        # Item preview label
        self.item_picture = QLabel()
        self.item_picture.setFixedSize(300, 300)
        self.item_picture.setScaledContents(True)
        self.item_picture.setStyleSheet("border: 2px solid #E5964B;")

        # Load GIFs once (GIF implimentation assisted by AI)
        # GIF intention:
        # Heavy spins when no inventory is loaded
        # Spy dances when inventory loaded is private or non-existant

        self.spin_heavy = self.safe_load_gif("class_icons/spin_heavy2.gif", QSize(300, 300))
        self.dance_spy = self.safe_load_gif("class_icons/dance_spy.gif", QSize(178, 200))

        # Initial movie assignment
        if self.spin_heavy:
            self.item_picture.setMovie(self.spin_heavy)
            self.spin_heavy.start()
        else:
            self.item_picture.clear()  # GIF failed; leave it blank
            
        #widget additions
        middle_right_layout.addWidget(self.descLabel)
        middle_right_layout.addWidget(self.item_picture)
        middle_right_layout.addWidget(self.item_name)
        middle_right_layout.addWidget(self.item_quality)

        #clear button

        self.clearButton = QPushButton("Clear")
        middle_right_layout.addWidget(self.clearButton)
        self.clearButton.setMaximumWidth(100)
        self.clearButton.clicked.connect(self.clear_items)
        self.clearButton.hide() #hidden until inventory is loaded


        middle_layout.addLayout(middle_right_layout)
        middle_right_layout.addStretch()

        #/end of middle layout

        #/Start of class counts at bottom, split between 4 vertical layouts. Class icon displayed next to count

        #1. OFFENSE CLASSES
        self.counts_sum = QLabel("Counts of items belonging to each class:")
        parentLayout.addWidget(self.counts_sum)

        self.bottom_layout = QHBoxLayout()
        parentLayout.addLayout(self.bottom_layout)

        # Offense column (Scout, Soldier, Pyro)
        self.off_class = QVBoxLayout()
        self.scout_layer = QHBoxLayout()
        self.soldier_layer = QHBoxLayout()
        self.pyro_layer = QHBoxLayout()

        self.scout_icon = QLabel()
        self.safe_set_icon(self.scout_icon, "class_icons/scout_icon.png")

        self.soldier_icon = QLabel()
        self.safe_set_icon(self.soldier_icon, "class_icons/soldier_icon.png")

        self.pyro_icon = QLabel()
        self.safe_set_icon(self.pyro_icon, "class_icons/pyro_icon.png")

        self.count_scout = QLabel("Scout: 0")
        self.count_soldier = QLabel("Soldier: 0")
        self.count_pyro = QLabel("Pyro: 0")

        self.scout_layer.addWidget(self.count_scout)
        self.scout_layer.addWidget(self.scout_icon)

        self.soldier_layer.addWidget(self.count_soldier)
        self.soldier_layer.addWidget(self.soldier_icon)

        self.pyro_layer.addWidget(self.count_pyro)
        self.pyro_layer.addWidget(self.pyro_icon)

        self.off_class.addLayout(self.scout_layer)
        self.off_class.addLayout(self.soldier_layer)
        self.off_class.addLayout(self.pyro_layer)

        self.bottom_layout.addLayout(self.off_class)

        # Defense classes (Demo, Heavy, Engineer)
        self.col2 = QVBoxLayout()

        self.demo_layer = QHBoxLayout()
        self.heavy_layer = QHBoxLayout()
        self.engie_layer = QHBoxLayout()

        self.demo_icon = QLabel()
        self.safe_set_icon(self.demo_icon, "class_icons/demo_icon.png")

        self.heavy_icon = QLabel()
        self.safe_set_icon(self.heavy_icon, "class_icons/heavy_icon.png")

        self.engi_icon = QLabel()
        self.safe_set_icon(self.engi_icon, "class_icons/engi_icon.png")

        self.count_demo = QLabel("Demoman: 0")
        self.count_heavy = QLabel("Heavy: 0")
        self.count_engie = QLabel("Engineer: 0")

        self.demo_layer.addWidget(self.count_demo)
        self.demo_layer.addWidget(self.demo_icon)

        self.heavy_layer.addWidget(self.count_heavy)
        self.heavy_layer.addWidget(self.heavy_icon)

        self.engie_layer.addWidget(self.count_engie)
        self.engie_layer.addWidget(self.engi_icon)

        self.col2.addLayout(self.demo_layer)
        self.col2.addLayout(self.heavy_layer)
        self.col2.addLayout(self.engie_layer)

        self.bottom_layout.addLayout(self.col2)

        #Support Classes (Medic, Sniper, Spy)
        self.col3 = QVBoxLayout()

        self.medic_layer = QHBoxLayout()
        self.sniper_layer = QHBoxLayout()
        self.spy_layer = QHBoxLayout()

        self.medic_icon = QLabel()
        self.safe_set_icon(self.medic_icon, "class_icons/med_icon.png")

        self.sniper_icon = QLabel()
        self.safe_set_icon(self.sniper_icon, "class_icons/sniper_icon.png")

        self.spy_icon = QLabel()
        self.safe_set_icon(self.spy_icon, "class_icons/spy_icon.png")

        self.count_medic = QLabel("Medic: 0")
        self.count_sniper = QLabel("Sniper: 0")
        self.count_spy = QLabel("Spy: 0")

        self.medic_layer.addWidget(self.count_medic)
        self.medic_layer.addWidget(self.medic_icon)

        self.sniper_layer.addWidget(self.count_sniper)
        self.sniper_layer.addWidget(self.sniper_icon)

        self.spy_layer.addWidget(self.count_spy)
        self.spy_layer.addWidget(self.spy_icon)

        self.col3.addLayout(self.medic_layer)
        self.col3.addLayout(self.sniper_layer)
        self.col3.addLayout(self.spy_layer)

        self.bottom_layout.addLayout(self.col3)

        #Misc Counts (Crate Icon)
        self.col4 = QVBoxLayout()

        self.crate_icon = QLabel()
        self.safe_set_icon(self.crate_icon, "class_icons/crate_icon.png")
        self.count_misc = QLabel("Misc: 0")
        self.count_multiclass = QLabel("Multi-Class: 0")
        self.count_allclass = QLabel("All-Class: 0")
        self.count_total = QLabel("Total Items: 0")

        self.col4.addWidget(self.crate_icon)
        self.col4.addWidget(self.count_misc)
        self.col4.addWidget(self.count_multiclass)
        self.col4.addWidget(self.count_allclass)
        self.col4.addWidget(self.count_total)

        self.bottom_layout.addLayout(self.col4)

        
        #load inventory function
    def load_inventory(self):
        self.item_picture.setStyleSheet("border: 2px solid #FFA500;") #Changes item frame to solid to communicate loaded
        steam_id = self.userInput.text().strip() #stores steamid from user input and removes whitespaces
        if not steam_id:
            self.inv_label.setText("Please enter a valid SteamID64.")
            return

        # Clear old data (that way when inventory is loaded, all prior data is scrapped)
        self.list.clear()
        self.item_picture.clear()
        self.item_name.setText("Waiting for item selection...")
        self.item_quality.setText("")
        self.search_bar.clear() 
        self.clear_classes() #prevents incorrect counts when swapping from real account to nonexistant
        self.expanded_items = []
        self.icon_map = {}

        #Communicate an inventory is being processed
        self.inv_label.setText("Loading...") 
        self.getInvButton.setEnabled(False) #prevent spam
        self.getInvButton.setText("Loading...")

        QApplication.processEvents() #Allows load to work as expected, (AI Assistance)

        try:
            # 1) Profile info (username + avatar) (Loading assisted by AI)
            profile = fetch_profile_info(steam_id)
            if profile:
                self.profile_name.setText(profile["username"])
                avatar_url = profile.get("avatar", "")
                if avatar_url:
                    try:
                        r = requests.get(avatar_url, timeout=10)
                        px = QPixmap()
                        px.loadFromData(r.content)
                        px = px.scaled(32, 32, Qt.AspectRatioMode.KeepAspectRatio) #scaled to 32x32 for GUI
                        self.profile_picture.setPixmap(px)
                        self.profile_picture.setStyleSheet("border: 2px solid #FFA500;") #I had idea that profile border goes from dotted to solid when an inventory is loaded
                    except Exception as e:
                        print("Error loading avatar:", e)
                        self.profile_picture.clear()
                else:
                    self.profile_picture.clear()
            else:
                self.profile_name.setText("User not loaded:")
                self.profile_picture.clear()

            # 2) Inventory JSON
            inv_json = fetch_inventory_no_libs(steam_id)
            #Search bar and clear button show on inventory load
            self.search_bar.show()
            self.clearButton.show()

            #If Inventory is private or not a real profile, then:
            if not inv_json or "assets" not in inv_json:
                self.list.clear() #prevents inventory from staying saved when shifting from a public profile to private
                self.inv_label.setText("DENIED: Private or Missing Steam Profile")
                self.item_picture.setStyleSheet("border: 2px dotted #FFA500;") #dotted item border when no item is loaded
                self.search_bar.hide() #hides search bar if no inventory could be loaded (no reason to search an empty list)

                #switches heavy with Spy GIF
                # Switch to Spy GIF safely
                if self.dance_spy:  # GIF loaded successfully
                    if self.spin_heavy:
                        self.spin_heavy.stop()

                    self.item_picture.setMovie(self.dance_spy)
                    self.item_picture.setScaledContents(False)
                    self.item_picture.setAlignment(Qt.AlignmentFlag.AlignCenter)
                    self.dance_spy.start()
                else:
                    # Fallback: no GIF available
                    self.item_picture.clear()

                self.item_name.setText(f"{self.profile_name.text()}'s inventory is hidden. Could it be a spy?")
                self.count_spy.setText("Spy: 1")
                return

            # 3) Parse inventory (this will also print class counts into counts_summary)
            parsed = parse_inventory(inv_json)
            self.expanded_items = parsed.get("expanded", [])
            self.icon_map = parsed.get("icon_map", {})

            #item counts (AI assisted with writing it out several times for each class)
            class_counts = parsed.get("class_counts", {})
            mercs = class_counts.get("mercenary_counts", {})

            self.count_scout.setText(f"Scout: {mercs.get('Scout', 0)}")
            self.count_soldier.setText(f"Soldier: {mercs.get('Soldier', 0)}")
            self.count_pyro.setText(f"Pyro: {mercs.get('Pyro', 0)}")

            self.count_demo.setText(f"Demoman: {mercs.get('Demoman', 0)}")
            self.count_heavy.setText(f"Heavy: {mercs.get('Heavy', 0)}")
            self.count_engie.setText(f"Engineer: {mercs.get('Engineer', 0)}")

            self.count_medic.setText(f"Medic: {mercs.get('Medic', 0)}")
            self.count_sniper.setText(f"Sniper: {mercs.get('Sniper', 0)}")
            self.count_spy.setText(f"Spy: {mercs.get('Spy', 0)}")

            self.count_misc.setText(f"Misc: {class_counts.get('miscCount', 0)}")
            self.count_multiclass.setText(f"Multi-Class: {class_counts.get('multiClassCount', 0)}")
            self.count_allclass.setText(f"All-Class: {class_counts.get('allClassCount', 0)}")
            self.count_total.setText(f"Total Items: {class_counts.get('totalCount', 0)}")
# ------------------------------
            # Fill list with item names (expanded list contains unique assets)
            for item in self.expanded_items:
                name = item.get("name", "Unnamed Item")
                self.list.addItem(name)

            self.inv_label.setText(f"Loaded {len(self.expanded_items)} items.") #prints nicely how many items were loaded

        except Exception as e:
            self.inv_label.setText("Error loading inventory.")
            print("Error in load_inventory:", e)

        finally:
            self.getInvButton.setEnabled(True) #Re-enables inventory load button
            self.getInvButton.setText("Load Inventory")

    #function for when an item is selected in the inventory list
    def item_selected(self):
        item = self.list.currentItem()
        if not item:
            return
        
        name = item.text()
        self.item_name.setText(name)

        # Find its description entry
        for desc in self.expanded_items:
            if desc.get("name") == name:
                # Quality (Saved for the color of the border, as TF2 Items have colors associated with their rarity)
                quality = ""
                for tag in desc.get("tags", []):
                    if tag.get("category") == "Quality":
                        quality = tag.get("localized_tag_name", "Unknown")
                        break
                if quality:
                    self.item_quality.setText(f"Quality: {quality}")
                else:
                    self.item_quality.setText("Quality: Unknown")

                # Icon
                key = f"{desc['classid']}_{desc['instanceid']}"
                icon_url = self.icon_map.get(key, None)

                #Switches icon border depending on the selected item's rarity
                if quality == "Unique":
                    self.item_picture.setStyleSheet("border: 2px solid #FFD700;")
                elif quality == "Unusual":
                    self.item_picture.setStyleSheet("border: 2px solid #8650AC;")
                elif quality =="Vintage":
                    self.item_picture.setStyleSheet("border: 2px solid #476291;")
                elif quality =="Mercenary":
                    self.item_picture.setStyleSheet("border: 2px solid #4B69FF;")
                elif quality == "Strange":
                    self.item_picture.setStyleSheet("border: 2px solid #CF6A32;")
                elif quality == "Haunted":
                    self.item_picture.setStyleSheet("border: 2px solid #38F3AB;")
                elif quality == "Collector's":
                    self.item_picture.setStyleSheet("border: 2px solid red;")
                else:
                    self.item_picture.setStyleSheet("border: 2px solid #B2B2B2;")
                if icon_url: #Loads item image
                    try:
                        r = requests.get(icon_url, timeout=10)
                        px = QPixmap()
                        px.loadFromData(r.content)
                        px = px.scaled(300,300,Qt.AspectRatioMode.KeepAspectRatio)
                        self.item_picture.setPixmap(px)
                    except Exception as e:
                        print("Error loading item icon:", e)
                        self.item_picture.clear()
                else:
                    self.item_picture.clear()
                break

#CSS Styling function, blueprint laid out by AI, edited by me to match my GUI vision
    def apply_tf2_theme(self):
        self.setStyleSheet("""
        /* ============================
        GLOBAL COLORS
        ============================ */
        QWidget {
            background-color: #2E2A26;     
            color: #E6D8B8;              
            font-family: "Tw Cen MT";
            font-size: 14px;
        }

        QLabel {
            color: #E6D8B8;
            font-weight: bold;
        }

        /* ============================
        BUTTONS 
        ============================ */
        QPushButton {
            background-color: #E5964B;     
            border: 2px solid #7A6A53;     
            border-radius: 6px;
            padding: 6px 12px;  
            color: #F0E6D2;
            font-weight: bold;
        }

        QPushButton:hover { 
            background-color: #B66A52;
        }

        QPushButton:disabled {
            background-color: #4B3A36;
            color: #7A6A53;
        }

        /* ============================
        INPUT FIELD
        ============================ */
        QLineEdit {
            background-color: #3C362F;
            border: 2px solid #7A6A53;
            border-radius: 4px;
            padding: 4px;
            color: #F0E6D2;
        }

        QLineEdit:focus {
            border: 2px solid #E5964B;
        }

        /* ============================
        LIST WIDGET (inventory list)
        ============================ */
        QListWidget {
            background-color: #3C362F;
            border: 2px solid #7A6A53;
            padding: 4px;
        }

        QListWidget::item {
            padding: 6px;
            color: #E6D8B8;
        }

        QListWidget::item:selected {
            background-color: #B66A52;
            color: #F0E6D2;
            border: none;
        }

    /* ============================
       ITEM IMAGE BORDER
       ============================ */
        QLabel#itemPicture {
            border: 3px solid #7A6A53;
            background-color: #1F1A17;
            border-radius: 8px;
        }
        """)

    #function for clearing each classes counts
    def clear_classes(self):
        self.count_scout.setText("Scout: 0")
        self.count_soldier.setText("Soldier: 0")
        self.count_pyro.setText("Pyro: 0")

        self.count_demo.setText("Demoman: 0")
        self.count_heavy.setText("Heavy: 0")
        self.count_engie.setText("Engineer: 0")

        self.count_medic.setText("Medic: 0")
        self.count_sniper.setText("Sniper: 0")
        self.count_spy.setText("Spy: 0")

        self.count_misc.setText("Misc: 0")
        self.count_multiclass.setText("Multi-Class: 0")
        self.count_allclass.setText("All-Class: 0")
        self.count_total.setText("Total Items: 0")

    #function for when clear item button is used
    def clear_items(self):
        # Clear list
        self.list.clear()

        #Clear inventory after selection
        self.expanded_items = []
        self.icon_map = {}
        # Reset item text
        self.item_name.setText("MannFinder™ 2025")
        self.item_quality.setText("")

        # Reset border color
        self.item_picture.setStyleSheet("border: 2px solid #E5964B;")
        self.profile_picture.setStyleSheet("border: 2px dotted gray;")

        # Restore spinning heavy GIF
        # Restore spinning heavy GIF (only if available)
        if self.dance_spy:
            self.dance_spy.stop()

        if self.spin_heavy:
            self.item_picture.setMovie(self.spin_heavy)
            self.spin_heavy.start()
        else:
            self.item_picture.clear()

        # Hide UI extras
        self.clearButton.hide()
        self.search_bar.hide()

        #clearSteamID
        self.userInput.clear()
        #Reset misc stuff
        self.inv_label.setText("")
        self.profile_name.setText("User not loaded:")
        self.profile_picture.clear()
        self.search_bar.clear()
        self.search_bar.hide()

        self.clear_classes()

    #Function for filtering inventory when searching
    def filter_items(self, text):
        text = text.lower()
        self.list.clear()

        for item in self.expanded_items:
            name = item.get("name", "").lower()
            if text in name:
                self.list.addItem(item.get("name", "Unnamed Item"))

    #when packaging, I experienced several crashes the way I originally had image loading set up (no fallback if file directory failed).
    #It was much better idea to have a fallback if the images aren't packaged correctly, so I made a function with help from AI to
    #safely load icons and gifs
    def safe_set_icon(self, label: QLabel, path: str, size=(20, 20)): 
        #Attempts to load an icon, and clears the label if it fails
        px = load_icon(path, size)
        if px is None:
            label.clear()
        else:
            label.setPixmap(px)
    
    def safe_load_music(self, path: str):
        full_path = resolve(path)
        if not full_path:
            print(f"Music file not found: {path}")
            return  # no crash, just skip music

        url = QUrl.fromLocalFile(full_path)
        if not url.isValid():
            print(f"Invalid music URL: {full_path}")
            return

        try:
            self.music_player.setSource(url)
            self.music_player.play()
        except Exception as e:
            print(f"Error loading music: {e}")

    def safe_load_gif(self, path: str, size: QSize):
        """Safely loads a GIF. Returns a QMovie or None if loading fails."""
        full_path = resolve(path)
        try:
            movie = QMovie(full_path)
            if movie.isValid():
                movie.setScaledSize(size)
                return movie
            else:
                print(f"GIF load failed (invalid): {full_path}")
                return None
        except Exception as e:
            print(f"Error loading GIF {full_path}: {e}")
            return None

def main():
    app = QApplication([])
    # Create a Qt widget, which will be our window.
    window = MainWindow()
    window.show() 
    # Start the event loop.
    app.exec()

if __name__ == "__main__":
    main()