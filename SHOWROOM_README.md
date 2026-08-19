# Nova A.I. — Premium Expert Portaal (`portaal.py`)

A premium dark/gold Flask portal that gives each expert a **live WebRTC talking
avatar** via the official [`@d-id/client-sdk`](https://www.npmjs.com/package/@d-id/client-sdk),
**while keeping `motor.py` as the brain.**

```
Browser ──connect──▶  D-ID Agent      = live FACE + voice (WebRTC)
Browser ──/api/chat─▶ motor.py (5000) = YOUR brain (memory, kennisbank…)
motor answer ──────▶ manager.speak()  = avatar says YOUR text, live
```

The SDK is loaded straight from a CDN inside the page, so there is **no npm and
no build step** — it fits your Flask-on-Hetzner setup as-is.

---

## 1. Create your 12 D-ID Agents (one-time, required for live avatars)

The live avatar needs a D-ID **Agent** per expert. You have the photos already
in `gezichten/`, so:

1. Go to **https://studio.d-id.com → Agents → Create Agent**.
2. Upload the matching photo (`gezichten/1.jpg` → Dokter Eva, etc.).
3. Pick the **voice**. Tip: choose the **same ElevenLabs voice** you use in
   `motor.py` so the avatar sounds identical.
4. Save — copy the **Agent ID** (looks like `agt_xxxxxxxx`).
5. Repeat for all 12. Then, in the Agent embed/share panel, generate a public
   **Client Key** and add your portal's address to its **allowed domains**
   (e.g. `http://167.233.65.212:8501`, and later your real domain).

> The Client Key is browser-safe and domain-locked. It is **not** your secret
> `Basic` D-ID API key — never put that one in the front-end.

## 2. Paste your credentials

Open `portaal.py` → the **CONFIG** block near the top:

- `DID_CLIENT_KEY` — your client key.
- `EXPERTS[...]["agent_id"]` — the 12 agent IDs.

Or set them as environment variables (`DID_CLIENT_KEY`, `AGENT_1` … `AGENT_12`).

**You can start before all agents exist:** any expert without an `agent_id`
automatically falls back to **text-only mode**, so the portal still runs.

## 3. Run it (two terminals, same as before)

```bash
# Terminal 1 — your brain
python motor.py        # serves http://127.0.0.1:5000/chat

# Terminal 2 — this portal
python portaal.py      # serves http://0.0.0.0:8501
```

Open the portal, click an expert → it connects the live avatar → the chat box
appears once connected → type a question → `motor.py` answers and the avatar
speaks it live.

## 4. What `motor.py` should return

The portal calls `GET /chat?agent_id=<id>&vraag=<text>` and expects JSON:

```jsonc
{
  "chat_text": "Het antwoord van de expert…",   // REQUIRED — shown + spoken
  "audio_url": "https://.../answer.mp3"          // OPTIONAL — your ElevenLabs
}                                                 //   MP3 (public). If present,
                                                  //   the avatar lip-syncs to it.
```

If you provide `audio_url`, the avatar speaks your **exact** ElevenLabs audio.
If you omit it, the avatar speaks `chat_text` using the voice you set on the
Agent in D-ID Studio. **Either way you no longer need to render `out_video_url`
(`/talks` videos)** — that slow, credit-costing step is replaced by the live
stream. You can strip it out of `motor.py` to save credits and time.

---

## 5. Why you won't get CORS errors — and the ONE real gotcha (HTTPS)

- The SDK talks to D-ID with your **Client Key**, and D-ID returns proper CORS
  headers for it, so there's no CORS proxy to worry about. Just make sure your
  portal's address is in the key's **allowed domains** in D-ID Studio.
- **The real catch on your server is HTTPS, not CORS.** Browsers only allow the
  **microphone** (your “Spraak” button / speech recognition — the
  `not-allowed` error in your screenshots) on a **secure context**: `https://`
  or `localhost`. A bare `http://167.233.65.212:8501` is *not* secure, so the
  mic is blocked there.
  - **Receiving** the avatar's video/audio works fine over plain `http`.
  - **Microphone input** needs one of:
    1. **Quick test:** SSH-tunnel the port to your laptop and open it on
       `localhost` (a secure context):
       `ssh -L 8501:localhost:8501 root@167.233.65.212` → browse
       `http://localhost:8501`.
    2. **Proper fix:** put a domain in front of the server with HTTPS
       (Caddy or nginx + Let's Encrypt). Then mic + everything works for real users.

If a live connection fails, check, in order: (1) Client Key correct & not the
secret key, (2) portal domain in the key's allowed list, (3) the `agent_id` is
valid and from the same D-ID account.

---

## 6. File map

| File | Purpose |
|------|---------|
| `portaal.py`     | The premium portal + live D-ID integration (edit the CONFIG block). |
| `motor.py`       | Your brain (port 5000). Not in this repo — lives on your server. |
| `gezichten/`     | Expert face photos `1.jpg … 12.jpg`. |
| `app.py`         | Older Streamlit experiment — unrelated to the portal. |

> Note: this repo previously held a Vite/`@d-id/client-sdk` scaffold. We removed
> it after deciding on **client-sdk inside Flask**, so there's now one clear path.
