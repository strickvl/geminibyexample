# PDF & Office Document Analysis
# Analyze PDFs with page slicing and content layers, and inspect native Excel spreadsheets with cell ranges and formulas.

import base64

import httpx
from google import genai

# Initialize the client using your `GEMINI_API_KEY` environment variable
client = genai.Client()

# Part 1: PDF analysis with page slicing and explicit content layers.
# Download a sample invoice PDF and encode it inline.
pdf_url = "https://www.princexml.com/samples/invoice/invoicesample.pdf"
response = httpx.get(pdf_url)
response.raise_for_status()
pdf_b64 = base64.b64encode(response.content).decode("utf-8")

pdf_interaction = client.interactions.create(
    model="gemini-helium",
    input=[
        {
            "type": "document",
            "data": pdf_b64,
            "mime_type": "application/pdf",
            "processing": {
                "type": "static",
                "page_options": {
                    "start_page": 1,
                    "end_page": 3,
                    "content_layers": ["page_image", "page_text"],
                },
            },
        },
        {
            "type": "text",
            "text": "Identify the main vendor, recipient, and total amount on this invoice.",
        },
    ],
)
print("PDF Analysis:\n", pdf_interaction.output_text)

# Part 2: Native Excel (`.xlsx`) analysis via the Files API.
# Inspect a specific sheet, cell range, and both evaluated values and underlying formulas.
sheet_file = client.files.upload(file="budget.xlsx")

sheet_interaction = client.interactions.create(
    model="gemini-helium",
    input=[
        {
            "type": "document",
            "uri": sheet_file.uri,
            "mime_type": sheet_file.mime_type,
            "processing": {
                "type": "static",
                "spreadsheet_options": {
                    "sheet_index": 1,
                    "visible_cells": "A1:F30",
                    "content_layers": ["data", "formulas"],
                },
            },
        },
        {
            "type": "text",
            "text": "Summarize the budget totals and flag any broken or inconsistent formulas.",
        },
    ],
)
print("\nSpreadsheet Analysis:\n", sheet_interaction.output_text)
