"""Command-line entry point for the macOS screen agent."""

import argparse
import json

import eyes


def main():
    parser = argparse.ArgumentParser(
        description="Inspect the frontmost macOS app or capture the screen."
    )
    commands = parser.add_subparsers(dest="command", required=True)

    screenshot_parser = commands.add_parser("screenshot", help="Save a screen capture")
    screenshot_parser.add_argument("--output", default="/tmp/agent_screen.png")

    elements_parser = commands.add_parser(
        "elements", help="List accessible controls in the frontmost app"
    )
    elements_parser.add_argument("--max-depth", type=int, default=14)

    grid_parser = commands.add_parser("grid", help="Capture a screenshot with coordinate grid")
    grid_parser.add_argument("--output", default="/tmp/agent_grid.png")
    grid_parser.add_argument("--step", type=int, default=100)

    vision_parser = commands.add_parser(
        "vision", help="Capture a clean image and report its dimensions"
    )
    vision_parser.add_argument("--output", default="/tmp/agent_vision.png")

    args = parser.parse_args()

    if args.command == "screenshot":
        print(eyes.screenshot(args.output))
    elif args.command == "elements":
        app_name, elements = eyes.list_elements(max_depth=args.max_depth)
        print(json.dumps({"app": app_name, "elements": [
            {key: value for key, value in item.items() if key != "el"}
            for item in elements
        ]}, indent=2, default=list))
    elif args.command == "grid":
        path, point_size = eyes.capture_grid(args.output, step=args.step)
        print(json.dumps({"path": path, "screen_points": point_size}))
    elif args.command == "vision":
        path, pixel_size, point_size = eyes.capture_for_vision(args.output)
        print(json.dumps({"path": path, "pixels": pixel_size, "screen_points": point_size}))


if __name__ == "__main__":
    main()
