# Bodet Scorepad Message Parser (over TCP) 

This repo is based on https://github.com/christoph-ernst/bodet-scorepad-parser

A Python script to automatically receive and parse messages from a Bodet scoreboard (TCP) and send it to Vmix (HTTP)


The script runs as a TCP server, listening for incoming messages, processing them based on predefined formats, and storing relevant match data. It also ensures message validation using LRC (Longitudinal Redundancy Check).



## Running the Script

**VMIX**

- replace the file "penalty_backgrounds_template.gtzip"
- add  the four JSON files "images-home1", "images-home2", "images-away1" and "images-away2" as Data Sources (JSON) in the Data Sources Manager with the names: "penalty-background-home1", "penalty-background-home2", "penalty-background-away1", "penalty-background-away2"
- setup all four penalty images in the title editor of penalty_backgrounds_template.gtzip according to the [example image](https://github.com/MrMichael3/bodet-scorepad-parser/tree/main/graphics/vmix_how_to_setup_database.jpg)

**Bodet Scorepad**

- setup the network [Guide from Bodet](https://static.bodet-sport.com/images/stories/EN/support/Pdfs/manuals/Scorepad/608264-Network%20output%20and%20protocols-Scorepad.pdf)

**Script**

 - set network and port
 - run bodet-network.py






  
## License
This project is licensed under the GNU GENERAL PUBLIC LICENSE Version 3. See the LICENSE file for details.

