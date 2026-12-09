# Stem Splitter

A web app that splits any song into four separate audio tracks (vocals, drums, bass and other instruments) using Meta's [Demucs](https://github.com/facebookresearch/demucs) AI model. Upload an MP3 or WAV, wait a minute or two, then play each stem on its own and download it.

**Demo video (2 min):** https://youtu.be/x17hTfXMXms

![Upload screen](screenshots/1-upload.png)

## What it does

1. **Upload:** drag and drop (or browse for) an MP3 or WAV file.
2. **Processing:** the app separates the song and shows live progress for each of the four stems, with a cancel option.
3. **Results:** each stem gets its own player with a waveform, a play button and a download button, so you can listen to the vocals, drums, bass or other instruments individually.

| Processing | Results |
|---|---|
| ![Processing screen](screenshots/2-processing.png) | ![Results screen](screenshots/3-results.png) |

## How it works

- **Separation model:** Demucs, a pretrained open-source model from Meta. I did not train it. It does the actual source separation.
- **Backend (Python, FastAPI):** receives the uploaded file, runs it through Demucs, and serves the four resulting stems back to the app. This was my first time building a backend API.
- **Frontend (Svelte + Vite):** a three-step interface (Upload, Processing, Results) with per-stem audio players, waveforms and downloads, styled with Tailwind CSS.
- **Stack:** Python, FastAPI, Demucs, Svelte 5, Vite, Tailwind CSS 4

## How I built it

I want to be upfront about the process, since this was my first time working with an API and a backend.

- **Backend:** I used Claude as a tutor. I asked it to explain how a backend API works, how to run a model like Demucs behind one, and why things broke, then wrote and ran the code and tested it myself with real audio files.
- **Frontend:** I described the interface I wanted in Stitch (an AI UI design tool), then gave the design to Claude to implement. I reviewed each version, wrote down what I didn't like (layout, spacing, states, wording) and fixed it through follow-up prompts until it matched what I had in mind.
- **My role:** I decided what the product does and how the flow should feel, directed and reviewed the design, connected the frontend to the backend, and tested everything end to end.

## Running it locally

This app needs the Python backend running, so it runs on your own computer rather than as a static website (GitHub Pages can't run Python or Demucs).

Requirements: Python 3.[VERSION]+, Node.js, [ffmpeg, if you had to install it]

```bash
git clone https://github.com/olabode2006/stem-splitter.git
cd stem-splitter

# Backend (terminal 1)
python -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
cd backend
uvicorn main:app --reload

# Frontend (terminal 2)
cd frontend
npm install
npm run dev
```

Then open the local address shown in the frontend terminal and upload a file.

## What I learned

- How a backend API works: receiving a file upload, running a long job and returning results
- How to run a pretrained deep learning model (Demucs) on audio files
- How to design a clear multi-step flow (upload, progress, results) and refine it through iteration
- How to work with AI tools as a collaborator: asking for explanations, reviewing what they produce, and testing it myself

## Limitations and next steps

- Supports MP3 and WAV files only
- Separation takes about one to two minutes per song and the tab needs to stay open
- Next: deploy the backend so there is a live demo, not only a local one

## Credits

Source separation by [Demucs](https://github.com/facebookresearch/demucs) (Meta AI Research). Interface designed with Stitch and built with Claude.
