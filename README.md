# Smart Waste Management System

A Python and SQLite project that tracks dustbins and shows alerts when they are almost full.

## Features
- Add new bins
- View all bins and their fill levels
- Update the fill level of a bin
- Show alerts for bins that are 80% or more full
- Collect a bin (saves the date and resets the fill level to 0)
- Show a report of total bins, full bins and collections

## Technologies Used
- Python 3.15
- SQLite (built-in database)

## How to Run
1. Install Python.
2. Open the project folder in a terminal.
3. Run: python main.py

## Project Structure
- main.py: menu and all features
- database.py: database connection and table creation

## Note
This project simulates sensor data. The fill level is entered manually, because real IoT sensors are not used.

## Author
Meena
## Version
1.0.0

## Requirements
- Python 3.10 or newer
- No extra packages (see requirements.txt)

## Run the tests
python -m unittest -v

## Backup
Copy waste.db to a safe place regularly.