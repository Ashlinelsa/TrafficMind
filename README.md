# TrafficMind – Intelligent Adaptive Traffic Management Agent

An intelligent traffic management simulation that dynamically adjusts traffic signals based on road congestion and emergency vehicle priority.

## Live Demo

[Open TrafficMind Live Dashboard](https://trafficmind-ghu4znb5y2wkuwdsqxssn9.streamlit.app/)

## GitHub Repository

https://github.com/Ashlinelsa/TrafficMind

## Features

- Four-way intersection simulation (North, South, East and West).
- Adaptive traffic signal selection based on congestion.
- Emergency vehicle prioritization.
- Vehicle generation and movement simulation.
- Green, yellow and all-red signal phases.
- Real-time traffic monitoring dashboard.
- Performance metrics and decision history.

## Technologies Used

- Python
- Streamlit
- Plotly
- Pandas
- NumPy
- Pytest

## Project Structure

- agent/ – Traffic agent, perception and decision-making.
- algorithms/ – Signal optimization, emergency priority and signal control.
- environment/ – Intersection, vehicle generation and traffic simulation.
- tests/ – Automated test cases.
- utils/ – Performance metrics.
- app.py – Streamlit dashboard.

## Run Locally

1. Clone the repository:

   git clone https://github.com/Ashlinelsa/TrafficMind.git

2. Navigate to the project:

   cd TrafficMind

3. Install dependencies:

   pip install -r requirements.txt

4. Run the application:

   streamlit run app.py

## Testing

Run the automated tests using:

   python -m pytest tests/ -v

## Project Type

Python-based Rule-Based Intelligent Agent and Traffic Simulation.
