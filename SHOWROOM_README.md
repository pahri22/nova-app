# Nova A.I. Agency — Live Showroom (Front-End)

A premium, dark-themed Vite + Vanilla JS front-end that starts **live WebRTC
video calls** with specialized A.I. avatars using the official
[`@d-id/client-sdk`](https://www.npmjs.com/package/@d-id/client-sdk).

> This is the customer-facing "showroom". It is separate from the Streamlit
> backend in `app.py` (which uses OpenAI + ElevenLabs + D-ID `/talks`). The
> showroom uses **D-ID Agents**, where D-ID hosts the avatar's face, voice, and
> brain and streams it live to the browser.

---

## 1. Prerequisites

- **Node.js 18+** and npm (check with `node -v`).
- A **D-ID account** with access to **Agents** (https://studio.d-id.com).

## 2. Create your 4 agents in D-ID Studio

1. Open **D-ID Studio → Agents → Create Agent**.
2. Build one agent per avatar: **Doctor, Mechanic, Lawyer, Parenting Coach**.
   Give each a face image, a voice, and its instructions/knowledge (the "brain").
3. Copy each saved agent's **Agent ID** (looks like `agt_xxxxxxxx`).
4. In the Agent's **Embed / Share** panel, generate a **Client Key** — a public,
   **domain-restricted** key meant for browser use.

> ⚠️ The Client Key is *not* the secret `Basic` API key from `app.py`. Never put
> that secret key in front-end code.

## 3. Add your credentials

Open **`src/config.js`** and paste your Client Key + 4 Agent IDs. You can also
tweak the display names, roles, and neon accent colors there.

(Optional) Prefer env vars? Copy `.env.example` to `.env` and fill it in instead.

## 4. Install & run

```bash
npm install
npm run dev
```

Vite prints a local URL (default **http://localhost:5173**) and opens it.
Pick an agent, click **Start Consult**, allow the page to play audio, and the
chat box appears once the call is live.

To make a production build:

```bash
npm run build      # outputs to dist/
npm run preview    # serve the build locally
```

---

## 5. Why you won't hit CORS errors

CORS pain usually comes from calling `https://api.d-id.com` **directly with your
secret `Basic` key** from the browser (as the REST API in `app.py` does
server-side). The showroom avoids that entirely:

- The `@d-id/client-sdk` connects to D-ID using your **Client Key**, and D-ID's
  servers explicitly allow these browser requests (CORS headers are returned).
- Authorization is **domain-restricted**, not origin-blocked — so make sure
  `http://localhost:5173` (and later your production domain) is added to the
  **allowed domains** for your Client Key in D-ID Studio. That's the one setting
  people forget; if the call fails to connect, check it first.
- Everything runs over the Vite dev server (a normal `http://localhost` origin),
  not from a `file://` page — never open `index.html` by double-clicking it.

If you *do* see a CORS or 401/403 error in the console:

1. Confirm the **Client Key** is correct and not the secret API key.
2. Confirm `localhost:5173` is in the key's **allowed domains** list.
3. Confirm each **Agent ID** is valid and belongs to the same account.

---

## 6. File map

| File | Purpose |
|------|---------|
| `index.html`       | Page structure (dropdown, video frame, chat). |
| `src/style.css`    | Dark navy/slate + neon-blue theme, FaceTime-style frame. |
| `src/main.js`      | D-ID SDK connection, call lifecycle, chat. |
| `src/config.js`    | **Your** Client Key + 4 Agent IDs (edit this). |
| `vite.config.js`   | Dev server config. |
| `app.py`           | Existing Streamlit backend (unrelated to the showroom). |

---

## 7. A note on architecture (worth a 2-min read)

Your `app.py` pipeline (OpenAI → ElevenLabs → D-ID `/talks`) renders a *video
file* after each message — great, but not a live call. The showroom uses D-ID
**Agents** for true real-time streaming, which means D-ID also handles the LLM
and voice.

If you'd rather keep your own OpenAI + ElevenLabs "brain" *and* have live
streaming, that's a different integration: D-ID's **Streaming API**
(`/talks/streams`) where your backend mints a stream and you feed it audio. It's
more wiring but keeps full control. Say the word and I'll build that variant too.
