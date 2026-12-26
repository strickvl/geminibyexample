> Part of [Gemini by Example](https://geminibyexample.com/).
> Index: [llms.txt](https://geminibyexample.com/llms.txt) · Full context: [llms-full.txt](https://geminibyexample.com/llms-full.txt) · Web page: [017-content-translation/](https://geminibyexample.com/017-content-translation/)

# Content translation

Translate multi-paragraph text into another language with Gemini 3.5 Flash-Lite for fast, high-throughput localization.

## Code

```python
# Import the Google GenAI SDK.
from google import genai

# Initialize the client using `GEMINI_API_KEY` from the environment.
client = genai.Client()

# Prepare a multi-paragraph English snippet to translate.
source_text = """
Gemini models can process text, images, audio, and video through a single API.
Because the Interactions API manages state and response formats uniformly, you can
swap models without rewriting your application code.

For high-volume tasks like translating release notes or product descriptions,
Gemini 3.5 Flash-Lite delivers low latency and strong multilingual accuracy at a
fraction of the cost of larger models.
""".strip()

# Translate the content using Gemini 3.5 Flash-Lite.
interaction = client.interactions.create(
    model="gemini-3.5-flash-lite",
    system_instruction=(
        "Translate the provided English text into natural Simplified Chinese. "
        "Preserve paragraph breaks and return only the translation."
    ),
    input=source_text,
    generation_config={"max_output_tokens": 500},
)

# Print the translated text.
print(interaction.output_text)
```

## Running the Example

```shell
# Install the Google GenAI SDK
$ uv pip install google-genai

# Set your API key
$ export GEMINI_API_KEY="your-api-key"

# Run the example
$ uv run content-translation.py
Gemini 模型可以通过单一 API 处理文本、图像、音频和视频。由于 Interactions API 统一管理状态和响应格式，您可以在不重写应用程序代码的情况下切换模型。

对于翻译发行说明或产品描述等大批量任务，Gemini 3.5 Flash-Lite 以远低于大型模型的成本，提供低延迟和出色的多语言准确性。
```

## Further Information

- [Gemini API Docs: Text Generation](https://aistudio.google.com/docs/text-generation)
- [Gemini API Docs: Models](https://aistudio.google.com/docs/models)
