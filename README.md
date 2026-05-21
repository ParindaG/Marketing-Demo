# Agentic Campaign Optimization Engine

A Streamlit workshop application demonstrating how AI agents can autonomously analyze marketing campaign data, identify underperforming segments, rewrite ad copy, and reallocate budgets.

## Project Structure

- `app/main.py`: Streamlit application entrypoint
- `data/generate_data.py`: Dummy marketing data generation and Excel export
- `data/marketing_data.xlsx`: Generated example dataset (created by running the generator)
- `requirements.txt`: Python dependencies

## Setup

1. Create and activate a Python virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Generate the dummy dataset:

```bash
python data/generate_data.py
```

4. Run the Streamlit app:

```bash
streamlit run app/main.py
```

## Workshop Focus

- Demonstrates campaign monitoring
- Identifies poor performance with anomaly detection
- Simulates an AI agent writing optimized ad copy
- Recommends budget reallocation to improve conversions
