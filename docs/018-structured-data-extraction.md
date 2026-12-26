> Part of [Gemini by Example](https://geminibyexample.com/).
> Index: [llms.txt](https://geminibyexample.com/llms.txt) · Full context: [llms-full.txt](https://geminibyexample.com/llms-full.txt) · Web page: [018-structured-data-extraction/](https://geminibyexample.com/018-structured-data-extraction/)

# Structured Data Extraction from PDFs

Extract schema-enforced JSON directly from a PDF invoice using Pydantic and the Interactions API.

## Code

```python
import base64

import httpx
from google import genai
from pydantic import BaseModel


# Define clean Pydantic models for the invoice schema
class LineItem(BaseModel):
    name: str
    unit_price: float
    quantity_kg: float


class Invoice(BaseModel):
    sender: str
    recipient: str
    address: str
    subtotal: float
    gst: float
    total: float
    items: list[LineItem]


# Download a sample PDF invoice and base64-encode it for inline input
pdf_url = "https://www.princexml.com/samples/invoice/invoicesample.pdf"
response = httpx.get(pdf_url)
response.raise_for_status()
pdf_b64 = base64.b64encode(response.content).decode("utf-8")

# Initialize the client using your `GEMINI_API_KEY` environment variable
client = genai.Client()

# Enforce the Pydantic JSON Schema directly via `response_format`—no regex parsing needed
interaction = client.interactions.create(
    model="gemini-helium",
    input=[
        {"type": "document", "data": pdf_b64, "mime_type": "application/pdf"},
        {
            "type": "text",
            "text": "Extract the invoice header, totals, and line items with numeric prices.",
        },
    ],
    response_format={
        "type": "text",
        "mime_type": "application/json",
        "schema": Invoice.model_json_schema(),
    },
)

# Validate the JSON output directly into the Pydantic model
invoice = Invoice.model_validate_json(interaction.output_text)
print(invoice.model_dump_json(indent=2))
```

## Running the Example

```shell
# Install the Google GenAI SDK, `httpx`, and Pydantic
$ uv pip install google-genai httpx pydantic

# Run the script
$ uv run structured-data-extraction.py
{
  "sender": "SUNNY FARM",
  "recipient": "Denny Gunawan",
  "address": "221 Queen St, Melbourne VIC 3000",
  "subtotal": 36.0,
  "gst": 3.6,
  "total": 39.6,
  "items": [
    {
      "name": "Apple",
      "unit_price": 5.0,
      "quantity_kg": 1.0
    },
    {
      "name": "Orange",
      "unit_price": 1.99,
      "quantity_kg": 2.0
    },
    {
      "name": "Watermelon",
      "unit_price": 1.69,
      "quantity_kg": 3.0
    },
    {
      "name": "Mango",
      "unit_price": 9.56,
      "quantity_kg": 2.0
    },
    {
      "name": "Peach",
      "unit_price": 2.99,
      "quantity_kg": 1.0
    }
  ]
}
```

## Further Information

- [Gemini API Docs: Document Processing](https://aistudio.google.com/docs/document-processing)
- [Gemini API Docs: Structured Output](https://aistudio.google.com/docs/structured-output)
