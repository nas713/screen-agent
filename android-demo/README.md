# Android screen-agent interactive simulation

This is a browser-based concept demo, **not a native Android app**. It simulates the proposed Android agent flow on a sample banking screen: session consent, accessibility-tree inspection, choosing a bounded non-destructive action, and verifying the visible result.

## Run locally

Open `index.html` in a modern browser, or serve this directory:

```sh
cd android-demo
python3 -m http.server 8000
```

Then open http://localhost:8000. Click **Start session · simulate consent**, then **Run agent task**. Use **Inspect UI tree** to see the mocked accessibility snapshot. Reset returns the demo to its initial state.

## Important limitations

- The app screen, accessibility hierarchy, consent, and agent actions are simulated.
- It does not connect to Android, use `MediaProjection` or `AccessibilityService`, send data over a network, or control real apps.
- A real Android prototype requires a Kotlin app and testing on an emulator or device with user-granted permissions.
