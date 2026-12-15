# Chatbot backend (Cloudflare Pages)

GitHub uploads this folder to the `vjc-ecg-chatbot` Pages project automatically whenever it (or `ecg-chatbot.html`)
changes on `main` (see `.github/workflows/deploy-chatbot.yml`; needs the `CLOUDFLARE_API_TOKEN` repository secret).
By hand: Create deployment > upload this folder.
It needs one binding: Workers AI, variable name `AI`.

- `_worker.js` answers `POST /api/chat` with Workers AI. It tries Llama 3.3 70B first, then Llama 4 Scout,
  then Llama 3.1 8B.
- `index.html` is a copy of `../ecg-chatbot.html`, so the pages.dev address shows the same chatbot as GitHub Pages.
  The GitHub upload copies it fresh each time.
