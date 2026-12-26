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
