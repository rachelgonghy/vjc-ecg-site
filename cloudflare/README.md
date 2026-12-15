# Chatbot backend (Cloudflare Pages)

Upload this folder to the `vjc-ecg-chatbot` Pages project (Create deployment > upload folder).
It needs one binding: Workers AI, variable name `AI`.

- `_worker.js` answers `POST /api/chat` with Workers AI. It tries Llama 3.3 70B first, then Llama 4 Scout,
  then Llama 3.1 8B.
- `index.html` is a copy of `../ecg-chatbot.html`, so the pages.dev address shows the same chatbot as GitHub Pages.
  Copy it again after rebuilding the chatbot.
