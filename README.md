# AquaBio Lab

An educational Streamlit app about water quality and human biology, adapted from the author's earlier EcoNano AI prototype.

## Features
- Dashboard with diagrams and charts
- Data from five Sargodha groundwater samples, with CSV download
- Body effects checker and biology quiz
- Illustrative water analyzer and what-if simulator
- Material explorer, sustainability page and research library

## Limitations
- Treatment scores are illustrative and are not experimental results.
- The high nitrite values need to be confirmed against the lab sheet.
- Five samples cannot describe all of Sargodha.
- The app does not decide whether water is safe to drink.

## Source
World Health Organization, Guidelines for Drinking-water Quality, 4th edition with addenda (2022). Some reference values follow Pakistan NSDWQ.

## Run
    pip install -r requirements.txt
    streamlit run app.py
