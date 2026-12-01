"""
eyes.py  —  THE EYES of the robot.

Its only job: LOOK at the screen and report what's there.

Below, EVERY line of code has an explanation above it.

Two ways to "see":
  1. screenshot()     → take a picture of the screen.
  2. list_elements()  → ask macOS for the real list of buttons in the front app,
                        with names and exact positions. (The smart way.)

The "Accessibility" system (built for screen readers) is what lets us ask an app
for its buttons. That's why we don't have to guess from a picture.

Permissions needed ONCE (System Settings > Privacy & Security):
  - Accessibility     (to read the buttons)
  - Screen Recording  (to take a screenshot)
"""

# Load a toolbox for running a built-in Mac command (used for the screenshot).
import subprocess
# From Apple's "AppKit" toolbox, load NSWorkspace — it can tell us which app is in front.
from AppKit import NSWorkspace
# Load Apple's Accessibility toolbox and give it the short nickname "AX".
import ApplicationServices as AX


# ===========================================================================
# WAY 1 — take a screenshot (a picture of the screen).
# ===========================================================================

# Recipe: save a picture of the screen to a file. 'path' is where to save it.
def screenshot(path="/tmp/agent_screen.png"):
    # Run the built-in "screencapture" command. The list is the command + options:
    #   "screencapture" = the program, "-x" = no shutter sound, path = where to save.
    # check=True means "raise an error if it fails".
    subprocess.run(["screencapture", "-x", path], check=True)
    # Give back the path, so the caller knows where the picture is.
    return path


# ===========================================================================
# WAY 2 — ask macOS for the real list of buttons (the smart way).
# ===========================================================================

# Helper recipe: read ONE piece of info ("attribute") from an element.
# An "element" is one thing in an app: a button, text box, menu, etc.
def _attr(element, attribute_name):
    # Ask macOS for that attribute. It returns TWO things: an error code and the value.
    error_code, value = AX.AXUIElementCopyAttributeValue(element, attribute_name, None)
    # If error_code is 0, it worked -> give back the value. Otherwise give back None.
    return value if error_code == 0 else None


# Helper recipe: find the app currently in FRONT and get its top ("root") element.
def frontmost_app_element():
    # Ask the system for the app that's in front right now.
    app = NSWorkspace.sharedWorkspace().frontmostApplication()
    # Every running app has an ID number ("process identifier"). Get it.
    pid = app.processIdentifier()
    # Build the app's root accessibility element from that ID, and also return the
    # app's readable name (like "TextEdit"). Returning two things at once is fine.
    return AX.AXUIElementCreateApplication(pid), app.localizedName()


# Helper recipe: read WHERE an element is and HOW BIG it is.
# Returns (x, y, width, height), or None if it can't be found.
def _bounds(element):
    # Get the element's position (its top-left corner).
    position = _attr(element, AX.kAXPositionAttribute)
    # Get the element's size (width and height).
    size = _attr(element, AX.kAXSizeAttribute)
    # If either one is missing, we can't locate it -> give back None.
    if position is None or size is None:
        return None

    # Position and size come wrapped in a special container. These two lines
    # unwrap them into plain numbers. Each returns (ok?, the_value).
    ok1, point = AX.AXValueGetValue(position, AX.kAXValueCGPointType, None)
    ok2, dims = AX.AXValueGetValue(size, AX.kAXValueCGSizeType, None)
    # If unwrapping failed, give back None.
    if not (ok1 and ok2):
        return None

    # point.x, point.y = top-left corner. dims.width, dims.height = the size.
    # Bundle them into one group of four numbers and return it.
    return (point.x, point.y, dims.width, dims.height)


# A set (bag) of the element kinds we consider "clickable / useful".
# These "AX..." names are macOS's labels: AXButton = a button, etc.
CLICKABLE_ROLES = {
    "AXButton", "AXMenuItem", "AXMenuBarItem", "AXLink", "AXCheckBox",
    "AXRadioButton", "AXPopUpButton", "AXTextField", "AXTextArea", "AXTab",
}


# THE MAIN RECIPE: list every clickable thing in the front app.
# max_depth limits how deep we dig into nested elements (so it can't run forever).
def list_elements(max_depth=14):
    # Get the front app's root element and its name.
    root, app_name = frontmost_app_element()
    # Make an empty list; we'll add the buttons we find to it.
    found = []

    # Apps are like nested boxes: window -> panels -> buttons. This inner recipe
    # 'walk' visits an element, records it if useful, then visits its children.
    # A recipe that calls ITSELF to go deeper is called "recursion".
    def walk(element, depth):
        # Safety stop: if we've gone deeper than allowed, don't go further.
        if depth > max_depth:
            return

        # What KIND of element is this? (button, text field, ...)
        role = _attr(element, AX.kAXRoleAttribute)
        # Try to find its name, checking three possible spots in order:
        # title, then description, then value. 'or' uses the first non-empty one.
        label = (_attr(element, AX.kAXTitleAttribute)
                 or _attr(element, AX.kAXDescriptionAttribute)
                 or _attr(element, AX.kAXValueAttribute))

        # If this element is one of the clickable kinds we listed above...
        if role in CLICKABLE_ROLES:
            # ...find out where it is.
            where = _bounds(element)
            # Only keep it if we actually know its position.
            if where:
                # Add a dictionary describing this button to our 'found' list.
                found.append({
                    "role": str(role),                      # its kind, as text
                    "label": str(label) if label else "",   # its name (or empty)
                    "bounds": where,                         # (x, y, width, height)
                    "el": element,                           # the real element (to click it)
                })

        # Get this element's children (the things inside it), or an empty list.
        children = _attr(element, AX.kAXChildrenAttribute) or []
        # Visit each child the same way, one level deeper.
        for child in children:
            walk(child, depth + 1)

    # Start walking from the app's top element, at depth 0.
    walk(root, 0)
    # Give back the app's name and the full list of buttons we found.
    return app_name, found


# Helper recipe: given a box (x, y, width, height), find its CENTER point.
# We click the center so we hit the middle of the button.
def center(bounds):
    # Unpack the four numbers into separate variables.
    x, y, width, height = bounds
    # Center x = left edge + half the width. Center y = top edge + half the height.
    return (x + width / 2.0, y + height / 2.0)


# Helper recipe: click a control by its IDENTITY (better than by position).
# We tell the actual button "press yourself" — no chance of missing.
def press_element(element):
    # Perform the "press" action on that element.
    AX.AXUIElementPerformAction(element, AX.kAXPressAction)


# ===========================================================================
# WAY 3 — the COORDINATE / PIXEL way (what you asked for).
#
# Instead of asking the app for its buttons, we take a PICTURE of the screen
# and draw a grid of coordinate numbers onto it. Then a person (or later, an AI
# model) just reads a coordinate like (400, 300), and we click that point.
#
# IMPORTANT DETAIL — "points" vs "pixels":
#   On a Retina screen the PICTURE is twice as wide as the CLICK coordinates.
#   (e.g. the photo is 3024 wide, but clicks use 1512.) So we must convert.
#   We draw the grid labels in CLICK coordinates ("points"), so whatever number
#   you read off the grid is exactly what you pass to a click — no math for you.
# ===========================================================================

# Load Quartz here too (used to find the screen's click-coordinate size).
import Quartz


# Helper recipe: get the main screen's size in POINTS (the click coordinate space).
def screen_point_size():
    # CGMainDisplayID() = the ID of the main screen.
    main = Quartz.CGMainDisplayID()
    # These give the width and height in points (what clicks use).
    return Quartz.CGDisplayPixelsWide(main), Quartz.CGDisplayPixelsHigh(main)


# THE MAIN PIXEL RECIPE: take a screenshot and draw a coordinate grid on it.
#   path = where to save the gridded picture
#   step = how far apart the grid lines are, in points (every 100 by default)
# Returns: (path to the gridded image, (screen width, screen height) in points)
def capture_grid(path="/tmp/agent_grid.png", step=100):
    # Pillow is the image toolbox. We load the 3 pieces we need.
    from PIL import Image, ImageDraw

    # 1. Take a normal screenshot (a picture), saved to a temporary file.
    raw_path = screenshot("/tmp/agent_raw.png")
    # 2. Open that picture so we can draw on it. .convert("RGB") = normal colors.
    img = Image.open(raw_path).convert("RGB")
    # The picture's size in PIXELS (can be 2x the click size on Retina).
    px_w, px_h = img.size
    # The screen's size in POINTS (what clicks actually use).
    pt_w, pt_h = screen_point_size()
    # How many pixels equal one point. On Retina this is 2.0; on older screens 1.0.
    scale = px_w / pt_w

    # Make a "pen" we can draw lines and text with on the picture.
    draw = ImageDraw.Draw(img)

    # --- draw the VERTICAL lines (going down), labeled with the x coordinate ---
    x = 0                       # start at the left edge (x = 0 points)
    while x <= pt_w:            # keep going until we pass the right edge
        X = x * scale           # convert this point value to a pixel position
        # Draw a thin red line from top to bottom at that pixel column.
        draw.line([(X, 0), (X, px_h)], fill=(255, 0, 0), width=1)
        # Write the x number (in points) near the top of that line.
        draw.text((X + 2, 2), str(x), fill=(255, 0, 0))
        x += step               # move right by 'step' points and repeat

    # --- draw the HORIZONTAL lines (going across), labeled with the y coordinate ---
    y = 0                       # start at the top edge (y = 0 points)
    while y <= pt_h:            # keep going until we pass the bottom edge
        Y = y * scale           # convert this point value to a pixel position
        # Draw a thin red line from left to right at that pixel row.
        draw.line([(0, Y), (px_w, Y)], fill=(255, 0, 0), width=1)
        # Write the y number (in points) near the left of that line.
        draw.text((2, Y + 2), str(y), fill=(255, 0, 0))
        y += step               # move down by 'step' points and repeat

    # Save the gridded picture to the chosen path.
    img.save(path)
    # Give back where we saved it, and the screen size in points.
    return path, (pt_w, pt_h)


# Take a CLEAN screenshot (no grid) for the vision model to look at.
# Returns: (path, (pixel width, pixel height), (point width, point height))
def capture_for_vision(path="/tmp/agent_vision.png"):
    from PIL import Image
    # Take the screenshot.
    screenshot(path)
    # Read its pixel size.
    img = Image.open(path)
    px_size = img.size                  # (width, height) in pixels
    pt_size = screen_point_size()       # (width, height) in points
    return path, px_size, pt_size
