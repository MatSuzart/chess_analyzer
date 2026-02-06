# Chess Analyzer

This project refactors a chess player performance analysis system, replacing manual spreadsheet dependency with an automated data pipeline that collects data via scraping and APIs, followed by Exploratory Data Analysis (EDA) and Machine Learning (ML).

**Project Objective:**  
The main goal is to **study players, improve their performance, and help them prepare for specific openings** by analyzing historical games, results, and patterns.

## Features

* **FIDE Data Collection:** Retrieves the FIDE ID and basic player information (name, federation, ratings) via scraping from the official FIDE website.
* **Game Collection:** Uses the public APIs of Chess.com and Lichess to download all games (in PGN format) of a player for a specific year.
* **PGN Processing:** Filters games and extracts important metadata (result, color, ECO opening code, opening name).
* **Exploratory Data Analysis (EDA):** Generates a statistical summary of player performance (wins, losses, draws) and identifies the most problematic openings.
* **Machine Learning (ML) Analysis:** Applies a Logistic Regression model to identify which openings and colors most influence the probability of the player losing.

## Setup and Installation

The project requires Python 3.x and the following libraries:

```bash
# Install dependencies
sudo pip3 install pandas scikit-learn requests beautifulsoup4 python-chess matplotlib seaborn
