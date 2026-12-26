# Install the Google GenAI SDK
$ uv pip install google-genai

# Set your API key
$ export GEMINI_API_KEY="your-api-key"

# Run the example
$ uv run deep-research-agent.py
Planning started: int_01abc234def56789

Proposed research plan:
 1. Trace Google TPU hardware generations from TPU v1 (2016) through Ironwood (2025).
 2. Compare matrix-multiply architectures, HBM bandwidth, and pod-scale ICI interconnects.
 3. Analyze how TPU pods shaped large-scale transformer pre-training and inference efficiency.

Research started: int_02xyz890uvw12345

Research report:
 # The Evolution of Google TPUs and Their Impact on AI Training
 ...
 Google introduced TPU v1 in 2016 as an inference accelerator before adding bfloat16 training support in TPU v2 and liquid-cooled pod scaling in TPU v3...
