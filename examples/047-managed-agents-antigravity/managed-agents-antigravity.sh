# Install the Google GenAI SDK
$ uv pip install google-genai

# Set your API key
$ export GEMINI_API_KEY="your-api-key"

# Run the example
$ uv run managed-agents-antigravity.py
Interaction ID: int_01j9abc234def56789
Environment ID: env_01j9xyz890uvw12345

Turn 1 output:
I created `generate_fibonacci.py`, ran it to write the first 20 Fibonacci numbers to `fibonacci.txt`, and verified that all 20 lines match the sequence from 0 to 4181.

Turn 2 output:
Updated `fibonacci.txt` with a summary header showing 20 numbers and a total sum of 10945.

Workspace files:
- fibonacci.txt (workspace/fibonacci.txt, 148 bytes)
- generate_fibonacci.py (workspace/generate_fibonacci.py, 286 bytes)

Downloaded workspace/fibonacci.txt:
# First 20 Fibonacci numbers (count=20, sum=10945)
0
1
1
2
3
5
8
13
21
34
55
89
144
233
377
610
987
1597
2584
4181

Deleted environment: env_01j9xyz890uvw12345
