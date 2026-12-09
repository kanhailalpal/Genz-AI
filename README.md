# GENESIS AI — Starter v1

A small desktop chat app that calls an OpenAI-compatible chat-completions API.
This is an API-powered assistant prototype, not a newly trained frontier model.

## Requirements
- Windows, macOS, or Linux
- Python 3.8 or newer
- Internet connection
- An API endpoint, model name, and authorised API key

The app uses only Python's standard library. No `pip install` is required.
On Windows, install Python from https://www.python.org/downloads/ and enable
"Add Python to PATH" during installation.

## Important account and cost note
Because the developer is under 18, a parent or guardian must create/manage any
API account, review the provider's terms, billing, and usage limits, and
authorise use of the key. API calls can incur charges. Start with a low spending
limit and never share the key.

## Run on Windows
1. Extract this ZIP file.
2. Double-click `run_windows.bat`.
3. Enter the authorised API key in the API key box.
4. Keep the default API base URL if using the OpenAI API.
5. Use the exact model name enabled for the API account.
6. Type a message and press Send (or Ctrl+Enter).

The API key is held in memory only while the app is open. It is not written to
a file. Closing the app clears it from this app's memory.

## Run from a terminal
```bash
python genesis_ai.py
```

## Settings
- API base URL defaults to `https://api.openai.com/v1`.
- Model defaults to `gpt-4.1-mini`; change it to a model available to the
  authorised API account.
- For another OpenAI-compatible provider, use its documented HTTPS base URL
  and model name. Compatibility varies by provider.

## First version limitations
- Conversation history exists only until you click New chat or close the app.
- No file uploads, web search, voice, or long-term memory yet.
- The system prompt is a starting instruction, not model training.
- Do not paste passwords, private records, or sensitive personal information.
