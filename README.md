# NL2-to-Fusion-track

Imports a NoLimits 2 CSV file into Autodesk Fusion as a 3D model. If you don't have the Pro version of NoLimits 2, you can export your LWO and convert to CSV at https://nl2csv.traincarts.net/.

## IMPORTANT 

> [!IMPORTANT]
> As of Dec 1, 2026 this project is still under development. Currently it will:
> * Prompt for CSV file
> * Create splines for Left, Right, Bottom and Guide Rails
> * Create construction planes at each section.
> * Create a profile on the first plane with a circle and some construction geometry.


## Prerequisites

* [NoLimits 2](https://store.steampowered.com/app/301320/NoLimits_2_Roller_Coaster_Simulation/) 
* *Optional*: [Pro License](https://store.steampowered.com/app/305170/NoLimits_2_Roller_Coaster_Simulation_Professional_License/)
* [Autodesk Fusion](https://www.autodesk.com/products/fusion-360/personal)

## Creating CSV (using NoLimits 2)

* Open your track in NoLimits 2
* Go to 'Advanced' then 'Light Pattern Creator'
* Set the format to 'NoLimits 2'
* Click the 'Generate Object' button
* Save the .LWO file
* Open web browser to https://nl2csv.traincarts.net/
* Convert your NoLimits 2 .LWO file into a .CSV

## Creating CSV (using NoLimits 2 Pro)

* ??? NOT SURE OF STEPS YET.



## Importing CSV in Autodesk Fusion

* Create a new Hybrid Sketch in Fusion

  * Click 'Home' icon in upper left of Fusion.
  * Click '+ New' button (or 'New...' button)
  * Choose 'Hybrid Design'
  * Ensure Unit System is set to 'millimeter (mm), gram (g)'
  * Click 'Create New'

* Import the Add-in (you only need to do this once)

  * Click 'Utilities' menu
  * Click the 'ADD-INS' button to open the 'Script and Add-Ins'
  * Click the '+ v' button
  * Choose 'Script or add-in from device'
  * Navigate to the folder where the repo is (containing manifest file)
  * Choose 'Select Folder'
  * Right click on 'RollerCoasterMaker' and choose 'Favorite'
  * Click 'Close'

* Run the Add-in to import a track

  * Click 'Utilities' menu
  * Click the 'ADD-INS' button to open the 'Script and Add-Ins'
  * Click the 'Favorites' button if not already selected.
  * Click the '>' button on the row labeled 'RollerCoasterMaker'
  * Navigate and select your CSV file
  * Click 'Open'

