# Health Tracker Desktop App

A simple and modern desktop application for tracking daily health metrics.

## Features

- Log daily health data: Weight, Sleep, Mood, Stress, and Exercise.
- View a 7-day trends graph for all metrics.
- See a complete history of all your logged data.
- Export your data to a CSV file.
- Save the trends graph as an image file.
- Enable daily reminders to log your data.
- Analyze your data with the included Jupyter Notebook.

## Getting Started

### Prerequisites

- Python 3.6 or higher
- pip (Python package installer)

### Installation

1. Clone the repository to your local machine:
   ```bash
   git clone <repository_url>
   ```
2. Navigate to the project directory:
   ```bash
   cd <project_directory>
   ```
3. Install the required dependencies:
   ```bash
   pip install customtkinter matplotlib plyer pandas notebook
   ```

## How to Use the Application

1. Run the application:
   ```bash
   python main.py
   ```
2. The application will open, and a `health_tracker.db` file will be created in the project directory.

## How to Use the Jupyter Notebook

1. Make sure you have run the main application at least once to create the database file.
2. Start the Jupyter Notebook server:
   ```bash
   jupyter notebook
   ```
3. In the Jupyter Notebook interface, open the `analysis.ipynb` file.
4. Run the cells in the notebook to analyze your data.
