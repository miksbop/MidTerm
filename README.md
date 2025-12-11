# TF2 Item Scraper
## Project Summary

README.md written with assistance from AI. Helps visualize file directories.
TF2 Item Scraper is a program that loads a player's Team Fortress 2 inventory using the Steam Web API and displaying it with a PyQt6 GUI.

The program shows:

- Steam profile information  
- Full item list  
- Item icons and qualities  
- Class-based item counts  
- Dynamic GIF animations  
- Live filtering/search  
- Error-handling for private or missing profiles  

The application is packaged as a Python module using `pyproject.toml` and can be built with:

python -m build

## Project Goals (Shifted slightly since initial plan)
	
Initially, the goal was to take my midterm project (a terminal-based TF2 inventory scraper) and build upon it by making it a GUI app

Final goals:

- Display a steam user's tf2 inventory in a list
- Include item images and profile pictures  
- Style the GUI to resemble TF2’s aesthetic  
- Allow searching, loading, and clearing inventories  
- Count items per class and category  
- Implement fallback-safe resource loading  



## Installation Requirements

All dependencies are listed in `pyproject.toml`.

Main packages:

- `PyQt6`
- `requests`

Install them manually if needed:

pip install PyQt6 
pip install requests



## Running the Program

gui contains main()
After installing dependencies, run:

cd src
python -m tf2scraper.gui

This launches the full PyQt6 application.  
No code modification is required.

## Project Structure

tf2scraper/
│
├── src/
│ ├── tf2scraper/
│ │ ├── init.py
│ │ ├── gui.py
│ │ ├── api.py
│ │ ├── parser.py
│ │ ├── class_icons/
│ │ └── music/
│
├── pyproject.toml
├── README.md
├── LICENSE
└──/ 

## Packaging Notes / Conditions  
To run the program correctly:

- No external images or folders are required — all resources (icons, GIFs, music) are packaged via `pyproject.toml`.
- An **internet connection is required** to retrieve Steam profile and item data.
- If images or GIFs fail to load, the program safely falls back and continues running
