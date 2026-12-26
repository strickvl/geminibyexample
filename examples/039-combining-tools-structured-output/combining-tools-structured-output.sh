# Install the Google GenAI SDK and Pydantic
$ uv pip install google-genai pydantic

# Set your API key
$ export GEMINI_API_KEY="your-api-key"

# Run the example
$ uv run combining-tools-structured-output.py
Product: Python 3.14
Headline: Python 3.14 introduces deferred annotation evaluation, template strings, and faster free-threaded execution.
- Deferred evaluation of annotations by default (PEP 649)
- Template string literals (t-strings) for safe custom string processing
- Improved free-threaded CPython performance and incremental garbage collection

Function call: get_local_inventory({'sku': 'HEADSET-PRO-2'})

Combined answer:
 Recent studio headset reviews highlight active noise cancellation accuracy and low-latency wireless monitoring as top buyer priorities. In our Delft warehouse, SKU HEADSET-PRO-2 is currently in stock with 19 units available.
