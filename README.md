# ODI Cricket Dashboard

## Run
    pip install -r requirements.txt
    streamlit run app.py

## Dataset
- File: `data/matches.csv` (1,237 one day internationals, 24 columns)
- Source: https://github.com/rfordatascience/tidytuesday/tree/main/data/2021/2021-11-30
- Original data: ESPNcricinfo, via GitHub user hassannasir
- License: the TidyTuesday repository is CC0; confirm with the instructor that this is acceptable, as the data was collected from ESPNcricinfo

## Cleaning
- Converted match dates from text to dates, using the first day of two-day matches.
- Merged "wicket"/"wickets" style spellings in margin type.
- Extracted balls remaining as a number.
- Added total runs and whether the toss winner won.
- Left numeric blanks empty where a value does not apply.

## My interpretation
_Write in your own words what you found and why it matters._
