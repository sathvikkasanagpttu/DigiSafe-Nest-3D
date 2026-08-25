# DigiSafe Nest — 3D Cyber Safety (macOS)

A browser-based cyber-safety experience with a dark neon 3D interface, animated holographic shield, particle field, risk scanner, dashboard, learning academy and quiz.

## Run on Mac

1. Extract the ZIP.
2. Open `start_mac.command` by double-clicking it. If macOS blocks it, right-click → Open, or run `chmod +x start_mac.command` once in Terminal.
3. The launcher creates a local Python virtual environment, installs the two small Flask dependencies, starts the server and opens Chrome/Safari at `http://127.0.0.1:5000/`.
4. Keep the Terminal window open while using the app.

## Important fix

The frontend assets are explicitly served at `/style.css` and `/app.js`. This avoids the blank/unformatted page that occurs when Flask returns `index.html` but the browser requests root-relative assets that were not routed.

## Features

- 3D animated holographic security shield and orbit rings
- 4K/high-DPI responsive layout
- Animated particle background and glassmorphism panels
- Website risk analysis with SQLite history
- Risk matrix and recent activity dashboard
- Cyber Safety Academy modules
- Interactive phishing-awareness quiz
- Local browser extension scaffold (Manifest V3)
- No MySQL server required

## Requirements

- macOS
- Python 3
- A modern browser such as Chrome, Safari or Edge
- Internet access is optional for the Google Fonts import; the interface otherwise runs locally.
