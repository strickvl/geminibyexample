# Install the Google GenAI SDK and `httpx` for downloading the sample PDF
$ uv pip install google-genai httpx

# Run the script (requires a local `budget.xlsx` file for Part 2)
$ uv run pdf-csv-analysis.py
PDF Analysis:
 - **Vendor:** Sunny Farm
- **Recipient:** Denny Gunawan (221 Queen St, Melbourne VIC 3000)
- **Total Amount:** $39.60 ($36.00 subtotal plus $3.60 GST)

Spreadsheet Analysis:
 - **Q1–Q4 Planned Budget:** $148,500 across 6 departments (Sheet 1, A1:F30).
- **Formula check:** Cell `F18` sums `B18:D18` instead of `B18:E18`, omitting Q4 spend for Infrastructure.
