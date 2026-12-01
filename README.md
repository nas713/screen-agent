# screen-agent

A minimal, human-supervised macOS UI agent. It combines `eyes.py` (screenshots and macOS Accessibility controls) with an OpenAI-compatible vision model to recommend and press accessible controls.

## Requirements

- macOS, Python 3.10+, and a frontmost application with exposed Accessibility controls.
- An OpenAI-compatible API endpoint/model that accepts image input and JSON-mode chat completions. Defaults to OpenAI `gpt-4o-mini`.
- Grant the terminal/Python process **Accessibility** and **Screen Recording** permissions in System Settings → Privacy & Security.

Install dependencies in a virtual environment:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
export OPENAI_API_KEY="..."
python agent.py "Open the Settings menu"
```

The agent asks before every UI press by default. Use `--max-steps N` to bound a run. For a compatible endpoint/model, set `OPENAI_BASE_URL` and `OPENAI_MODEL` (or pass `--base-url` and `--model`). Do not use on sensitive tasks. The agent intentionally does not support typing, arbitrary coordinate clicks, or consequential actions such as submitting forms, sending messages, purchases, or deletion. The `--no-confirm` flag disables per-action confirmation and is unsafe.

## Current limitations

This is an initial end-to-end vertical slice, not a general-purpose computer-use agent. It only presses controls surfaced by macOS Accessibility; some apps expose incomplete controls. The model request sends a screenshot (which may contain sensitive information) to the configured API. Test only in a non-sensitive app and review the provider's data handling. No automated macOS GUI integration test is included.
