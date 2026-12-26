# Gemini by Example

> Gemini is Google's family of multimodal AI models for text, reasoning, code, images, audio, video, and agents. Visit the [official documentation](https://aistudio.google.com/docs) to learn more.

Gemini by Example is a hands-on introduction to the Google Gemini API in Python using annotated code examples, inspired by [gobyexample.com](https://gobyexample.com).

Examples assume Python `>=3.11`, the latest [`google-genai`](https://pypi.org/project/google-genai/) SDK (`>=3.12.0`), and a `GEMINI_API_KEY` environment variable. Introductory examples use `gemini-helium` (free and paid tiers), flagship reasoning/tool/caching examples use `gemini-4-neon` (paid tier), and budget high-throughput examples use `gemini-3.5-flash-lite`.

Every example page below is available directly as clean Markdown (`.md`). For a single-file dump of all examples suitable for coding agents and IDEs, see [llms-full.txt](https://geminibyexample.com/llms-full.txt) (also mirrored at [llms-ctx.txt](https://geminibyexample.com/llms-ctx.txt)).

## Getting Started

- [API keys, setup & model choices](https://geminibyexample.com/000-api-keys-and-setup.md): Understand Gemini API key types, environment variable precedence, `v1` vs `v1beta` endpoints, and which model to pick across free and paid tiers.

## Text & Reasoning

- [Basic text generation](https://geminibyexample.com/001-basic-generation.md): Send a simple prompt to Gemini using the Interactions API and print the response.
- [Streaming text](https://geminibyexample.com/002-streaming-text.md): Stream text from Gemini as tokens arrive using the Interactions API.
- [System prompt](https://geminibyexample.com/003-system-prompt.md): Guide Gemini's persona, tone, and constraints with a system instruction.
- [Multi-turn conversations](https://geminibyexample.com/034-multi-turn-conversations.md): Maintain conversation history across turns either server-side with `previous_interaction_id` or client-side with `store=False`.
- [Mid-Conversation Instructions & Dynamic Tools](https://geminibyexample.com/050-mid-conversation-instructions.md): Inject updated developer instructions and add or remove tools mid-conversation with `system_input` without invalidating the prompt cache.
- [Content translation](https://geminibyexample.com/017-content-translation.md): Translate multi-paragraph text into another language with Gemini 3.5 Flash-Lite for fast, high-throughput localization.
- [Reasoning models](https://geminibyexample.com/019-reasoning-models.md): Configure Gemini's thinking depth and inspect both thought summaries and the final answer.
- [Structured output](https://geminibyexample.com/020-structured-output.md): Constrain Gemini to return valid JSON matching a Pydantic schema using `response_format`.
- [Background execution & long decode](https://geminibyexample.com/035-background-execution-long-decode.md): Run long-output generation asynchronously with `background=True` and poll until multi-hop Long Decode completes.

## Images

- [Image question answering](https://geminibyexample.com/004-image-q-a.md): Analyze images with Gemini by sending inline base64 data or a remote image URL with media resolution control.
- [Image generation](https://geminibyexample.com/005-image-generation.md): Generate high-resolution images with Nano Banana 3, Gemini's native image model that replaces Imagen.
- [Editing images](https://geminibyexample.com/006-editing-images.md): Edit an existing image and apply multi-turn follow-up refinements with Nano Banana 3.
- [Advanced image editing with Nano Banana 3](https://geminibyexample.com/044-advanced-image-editing.md): Generate layered editable SVGs and apply hard mask-based image edits using Nano Banana 3.
- [Bounding boxes](https://geminibyexample.com/007-bounding-boxes.md): Detect objects in an image with structured JSON output and convert normalized coordinates to pixel coordinates.
- [Image segmentation](https://geminibyexample.com/008-image-segmentation.md): Extract a subject onto a transparent RGBA PNG cutout using Nano Banana 3 native background removal.

## Audio, Speech & Music

- [Audio Understanding (Q&A & Summarization)](https://geminibyexample.com/009-audio-q-a.md): Ask questions about inline audio clips and summarize larger recordings with the Files API and segment slicing.
- [Audio Transcription](https://geminibyexample.com/010-audio-transcription.md): Transcribe speech with speaker diarization, word-level timestamps, and custom vocabulary using the dedicated `gemini-transcribe-1` model.
- [Native text-to-speech](https://geminibyexample.com/042-text-to-speech.md): Synthesize expressive single-speaker and multi-speaker audio with Gemini native TTS models.
- [Real-time voice and ephemeral tokens (Live API)](https://geminibyexample.com/045-live-api-realtime.md): Mint a short-lived ephemeral token for client apps and stream live audio with transcripts over WebSockets.
- [Music generation and stem editing with Lyria 4](https://geminibyexample.com/051-music-generation-lyria.md): Generate full 48 kHz stereo songs and edit individual instrument stems across turns using Lyria 4.

## Video

- [Video Understanding (Q&A & Summarization)](https://geminibyexample.com/012-video-q-a.md): Upload a video with the Files API, wait for processing, and run both summarization and visual Q&A with `gemini-helium`.
- [Video Transcription & Timestamps](https://geminibyexample.com/014-video-transcription.md): Generate a timestamped transcript of spoken audio and visual events from a video segment using `gemini-helium`.
- [YouTube Video Summarization](https://geminibyexample.com/015-youtube-video-summarization.md): Summarize a public YouTube video directly from its URL using the Interactions API.
- [Video generation and editing](https://geminibyexample.com/043-video-generation-editing.md): Generate video with synchronized native audio and refine it across turns using Gemini Omni.

## Documents & Managed RAG

- [PDF & Office Document Analysis](https://geminibyexample.com/016-pdf-csv-analysis.md): Analyze PDFs with page slicing and content layers, and inspect native Excel spreadsheets with cell ranges and formulas.
- [Structured Data Extraction from PDFs](https://geminibyexample.com/018-structured-data-extraction.md): Extract schema-enforced JSON directly from a PDF invoice using Pydantic and the Interactions API.
- [Managed RAG with File Search](https://geminibyexample.com/036-file-search-rag.md): Index documents into a managed File Search store, query them with metadata filters, and inspect inline citations.

## Tools, Grounding & Agents

- [Tool Use & Function Calling](https://geminibyexample.com/021-tool-use-function-calling.md): Declare a Python function as a tool, execute the model's function call, and return the result in a stateful Interactions API loop.
- [Dynamic Tool Retrieval](https://geminibyexample.com/049-tool-retrieval.md): Defer loading large tool catalogs with `defer_loading` and `tool_search` so the model pulls full JSON schemas only for the functions it needs.
- [Code Execution & Agentic Vision](https://geminibyexample.com/022-code-execution.md): Run sandboxed Python inside Gemini to compute exact results, save generated charts, and zoom into image details.
- [Model Context Protocol (MCP)](https://geminibyexample.com/023-mcp-model-context-protocol.md): Connect Gemini to remote MCP servers via the Interactions API and local stdio MCP servers with native `ClientSession` support.
- [Grounding with Google Search](https://geminibyexample.com/024-grounded-responses.md): Ground Gemini responses in live Google Search results and inspect returned sources and URL citations.
- [URL context tool](https://geminibyexample.com/037-url-context.md): Let Gemini fetch and read specific web pages directly, then inspect retrieval statuses and inline URL citations.
- [Grounding with Google Maps](https://geminibyexample.com/038-google-maps-grounding.md): Ground location-aware responses in live Google Maps data using latitude/longitude coordinates and place citations.
- [Combining Tools & Structured Output](https://geminibyexample.com/039-combining-tools-structured-output.md): Combine built-in tools like Google Search and URL Context with Pydantic structured output, or mix Google Search with custom function calls.
- [Decisions API: Zero-Token Routing & Scoring](https://geminibyexample.com/040-decisions-api.md): Evaluate binary, multi-class, and rubric-score questions in a single forward pass with zero generated output tokens using the `v1beta` Decisions API.
- [Deep Research Agent](https://geminibyexample.com/041-deep-research-agent.md): Run an asynchronous multi-step web research workflow with collaborative planning using the `v1beta` Deep Research agent.
- [Managed Agents & Antigravity Agent](https://geminibyexample.com/047-managed-agents-antigravity.md): Run an autonomous coding agent inside a remote Ubuntu Linux sandbox, continue work across turns, inspect and download generated files, and clean up the environment.
- [Computer Use Agent](https://geminibyexample.com/048-computer-use.md): Drive a real Chromium browser with Playwright by pairing screenshots with the built-in `computer_use` tool and a bounded action loop.

## Tokens, Models & Caching

- [Model context windows](https://geminibyexample.com/025-model-context-windows.md): Query the input and output token limits of Gemini models dynamically using the Models API.
- [Token counting](https://geminibyexample.com/026-token-counting.md): Count text and multimodal input tokens before sending a request, then inspect the billed token usage returned by the Interactions API.
- [Context caching](https://geminibyexample.com/028-context-caching.md): Reduce latency and input token costs on repeated queries over large documents using Gemini 4 implicit context caching.

## Production & Ecosystem

- [Rate limits and retries](https://geminibyexample.com/029-rate-limits-retries.md): Configure automatic exponential backoff retries and request timeouts for transient API errors and rate limits.
- [Async concurrent requests](https://geminibyexample.com/030-async-requests.md): Send multiple requests to the Gemini Interactions API concurrently using `asyncio` and the SDK's native async client.
- [Batch API & Service Tiers (Flex / Priority)](https://geminibyexample.com/046-batch-and-service-tiers.md): Trade off cost and latency using the asynchronous Batch API (50% off), synchronous Flex inference (50% off), and low-latency Priority inference.
- [Event-driven webhooks](https://geminibyexample.com/052-webhooks.md): Receive push notifications for background interactions and batch jobs with static webhooks, dynamic per-request webhooks, and HMAC-SHA256 verification.
- [Multimodal and text embeddings](https://geminibyexample.com/031-embeddings.md): Generate normalized text and multimodal embeddings in a shared vector space using `gemini-embedding-2`.
- [Safety settings and filters](https://geminibyexample.com/032-safety-filters.md): Configure per-category safety thresholds on the Interactions API and inspect interaction status cleanly.
- [OpenAI SDK compatibility](https://geminibyexample.com/053-openai-compatibility.md): Call Gemini chat completions, reasoning controls, Pydantic structured outputs, and embeddings through the OpenAI Python SDK.
- [Using Gemini with LiteLLM](https://geminibyexample.com/033-litellm.md): Call Gemini models through LiteLLM's unified interface, including structured outputs backed by Pydantic.

## Resources

- [Full Single-File Context (llms-full.txt)](https://geminibyexample.com/llms-full.txt)
- [Official Gemini API Documentation](https://aistudio.google.com/docs)
- [Source Code](https://github.com/strickvl/geminibyexample)
- [Author's Blog](https://mlops.systems)
- [Author's LinkedIn](https://linkedin.com/in/strickvl)

Last updated: December 26, 2026
