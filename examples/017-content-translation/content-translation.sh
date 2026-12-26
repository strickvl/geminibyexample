# Install the Google GenAI SDK
$ uv pip install google-genai

# Set your API key
$ export GEMINI_API_KEY="your-api-key"

# Run the example
$ uv run content-translation.py
Gemini 模型可以通过单一 API 处理文本、图像、音频和视频。由于 Interactions API 统一管理状态和响应格式，您可以在不重写应用程序代码的情况下切换模型。

对于翻译发行说明或产品描述等大批量任务，Gemini 3.5 Flash-Lite 以远低于大型模型的成本，提供低延迟和出色的多语言准确性。
