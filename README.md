# Imagine AI — Full-Stack GenAI Image Generation

A responsive full-stack AI image generation web app powered by **Cloudflare Workers AI — FLUX.1-schnell**.

## Features

- Modern responsive image-generation interface
- Prompt input with character counter and example prompts
- Flask backend connected to Cloudflare Workers AI
- Base64 image decoding and conversion to real JPEG
- Latest generated image is always saved as `static/generated/image1.jpg`
- Preview and download generated image
- API status indicator and user-friendly error messages

## Tech stack

- **Frontend:** HTML, CSS, JavaScript
- **Backend:** Python, Flask
- **GenAI model:** `@cf/black-forest-labs/flux-1-schnell`
- **Image processing:** Pillow
- **API client:** Requests

## 1. Prerequisites

- Python 3.10 or newer
- A Cloudflare account with Workers AI access
- Cloudflare Account ID and an API token with permission to use Workers AI

## 2. Set up the project

Open a terminal in this folder.

### Windows CMD

```cmd
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If your C: drive has limited space, set temporary and pip cache folders to a location on D: **before installing**:

```cmd
mkdir cache\tmp
mkdir cache\pip
set TEMP=%CD%\cache\tmp
set TMP=%CD%\cache\tmp
set PIP_CACHE_DIR=%CD%\cache\pip
pip install -r requirements.txt
```

## 3. Configure Cloudflare credentials

1. Copy `.env.example` and rename the copy to `.env`.
2. Open `.env`.
3. Replace the example values with your Cloudflare Account ID and API token.
4. Keep `.env` private. It is excluded by `.gitignore`; never commit or share it.

Example format:

```env
CLOUDFLARE_ACCOUNT_ID=your_actual_account_id
CLOUDFLARE_API_TOKEN=your_actual_api_token
PORT=5000
```

Do not include quotation marks around the values.

## 4. Run the application

```cmd
python app.py
```

Open this address in your browser:

**http://127.0.0.1:5000**

Enter a prompt and click **Generate image**. Your latest image is saved at:

`static/generated/image1.jpg`

Each successful generation overwrites the previous `image1.jpg`.

## 5. Project structure

```text
GenAI_Image_Generation/
│
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
│
├── templates/
│   └── index.html
│
└── static/
    ├── css/
    │   └── style.css
    ├── js/
    │   └── app.js
    └── generated/
        └── .gitkeep
```

## API routes

| Method | Route | Purpose |
|---|---|---|
| GET | `/` | Loads the web interface |
| GET | `/api/health` | Checks backend and credential configuration |
| POST | `/api/generate` | Generates an image from a prompt |
| GET | `/api/download` | Downloads the latest generated JPEG |

## Notes

- Image generation requires a working Cloudflare Workers AI account, valid API token, and available model access.
- The app stores only the latest generated image. It does not maintain a multi-image gallery.
- Run this development server locally. For public deployment, use a production WSGI server, configure HTTPS, and add suitable request limits and abuse protection.
