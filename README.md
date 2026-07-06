# Sarvam Web Reader

A Google Chrome extension that extracts text from the active webpage, translates it into Hindi using the Sarvam AI SDK, and converts the translated text into speech. The extension communicates with a local Python Flask backend that securely processes the requests and backs up the generated audio files directly to your machine.

---

## Project Structure

```text
sarvam-extension/
│
├── backend/
│   ├── app.py
│   ├── requirements.txt
│   └── .env
│
└── extension/
    ├── manifest.json
    ├── popup.html
    └── popup.js

```

---

## Prerequisites

Before setting up the project, ensure you have the following installed on your machine:

* Python 3.8 or higher
* Google Chrome Browser

You will also need a valid API Subscription Key from Sarvam AI.

---

## Installation and Setup

### 1. Backend Configuration

Navigate to the backend directory:

```bash
cd sarvam-extension/backend

```

Install the required Python dependencies:

```bash
pip install -r requirements.txt

```

Create a file named `.env` in the `backend/` directory and add your Sarvam AI subscription key:

```env
SARVAM_API_KEY=your_actual_sarvam_api_key_here

```

Start the Flask local development server:

```bash
python app.py

```

The server will start running on `[http://127.0.0.1:5000](http://127.0.0.1:5000)`. Keep this terminal window open.

### 2. Chrome Extension Configuration

1. Open Google Chrome and navigate to `chrome://extensions/`.
2. Enable **Developer mode** using the toggle switch in the top-right corner.
3. Click the **Load unpacked** button in the top-left corner.
4. Select the `extension/` directory of this project (the folder containing `manifest.json`).

The Sarvam Web Reader icon will now be visible in your extensions list.

---

## How to Use

1. Navigate to any English webpage or article in Chrome.
2. Click the Extension puzzle icon in your toolbar and select **Sarvam Web Reader**.
3. Click the **Process Current Page** button.
4. The extension will extract clean text from the page, send it to the Python backend, display the translated Hindi text in the popup window, and automatically begin playing the audio.

---

## Technical Details

### Audio Storage

Because Chrome extension popups close when clicking outside their window, audio playback can cut off. To prevent loss of data, the backend automatically decodes the base64 audio payload and saves a physical `.wav` file into a newly created `backend/saved_audios/` folder on your machine. Every request generates a distinct filename appended with a timestamp (`translation_YYYYMMDD_HHMMSS.wav`).

### Text Processing and Filtering

The frontend injection script clones the webpage DOM and strips structural layout elements such as navigation links, headers, footers, scripts, styles, advertisements, and buttons. This filters out user interface text and passes clean narrative blocks (`<p>`, `<h1>`, `<h2>`, `<h3>`) to the translation system, maintaining contextual accuracy.

### Logging

All request sizes, runtime checkpoints, API confirmations, and specific Sarvam SDK exceptions are written to the console and recorded permanently in a `backend/server.log` file.