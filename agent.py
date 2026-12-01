"""A small, human-supervised macOS UI agent using an OpenAI-compatible vision API."""
import argparse
import base64
import json
import os
import sys
import time
import urllib.error
import urllib.request

import eyes

SYSTEM_PROMPT = """You control a macOS app through its accessibility controls. Given the task, screenshot, and numbered controls, return exactly one JSON object: {\"action\":\"press\",\"index\":0,\"reason\":\"...\"}, {\"action\":\"done\",\"reason\":\"...\"}, or {\"action\":\"stop\",\"reason\":\"...\"}. Only press a control when it clearly advances the task. Do not perform purchases, send messages, delete data, submit forms, or other consequential actions; stop and ask the user to do those manually. Never invent a control index."""


def ask_model(task, image_path, app_name, controls, api_key, model, base_url):
    with open(image_path, "rb") as image_file:
        image_data = base64.b64encode(image_file.read()).decode("ascii")
    safe_controls = [
        {"index": i, "role": item["role"], "label": item["label"], "bounds": item["bounds"]}
        for i, item in enumerate(controls)
    ]
    payload = {
        "model": model,
        "temperature": 0,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": [
                {"type": "text", "text": f"Task: {task}\nFrontmost app: {app_name}\nControls: {json.dumps(safe_controls)}"},
                {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{image_data}"}},
            ]},
        ],
    }
    req = urllib.request.Request(
        base_url.rstrip("/") + "/chat/completions",
        data=json.dumps(payload).encode(),
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=60) as response:
        result = json.loads(response.read())
    return json.loads(result["choices"][0]["message"]["content"])


def run(task, *, max_steps=10, api_key=None, model="gpt-4o-mini", base_url="https://api.openai.com/v1", confirm=True, delay=1.0):
    api_key = api_key or os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("Set OPENAI_API_KEY or pass --api-key.")
    for step in range(max_steps):
        app_name, controls = eyes.list_elements()
        image_path, _, _ = eyes.capture_for_vision()
        decision = ask_model(task, image_path, app_name, controls, api_key, model, base_url)
        action = decision.get("action")
        reason = str(decision.get("reason", ""))
        print(f"Step {step + 1}: {action}: {reason}")
        if action == "done":
            return True
        if action == "stop":
            return False
        if action != "press" or not isinstance(decision.get("index"), int):
            raise ValueError(f"Invalid model action: {decision!r}")
        index = decision["index"]
        if not 0 <= index < len(controls):
            raise ValueError(f"Model selected invalid control index {index}.")
        control = controls[index]
        print(f"Proposed: {control['role']} {control['label']!r}")
        if confirm and input("Press this control? [y/N] ").strip().lower() != "y":
            print("Stopped; no action taken.")
            return False
        eyes.press_element(control["el"])
        time.sleep(delay)
    print(f"Stopped after reaching max steps ({max_steps}).")
    return False


def main():
    parser = argparse.ArgumentParser(description="Human-supervised macOS accessibility UI agent")
    parser.add_argument("task", help="What you want the agent to do")
    parser.add_argument("--model", default=os.getenv("OPENAI_MODEL", "gpt-4o-mini"))
    parser.add_argument("--base-url", default=os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1"))
    parser.add_argument("--max-steps", type=int, default=10)
    parser.add_argument("--no-confirm", action="store_true", help="Allow presses without interactive confirmation (unsafe)")
    args = parser.parse_args()
    try:
        completed = run(args.task, max_steps=args.max_steps, model=args.model, base_url=args.base_url, confirm=not args.no_confirm)
    except (OSError, ValueError, KeyError, urllib.error.URLError) as exc:
        print(f"Agent stopped: {exc}", file=sys.stderr)
        return 1
    return 0 if completed else 2


if __name__ == "__main__":
    raise SystemExit(main())
