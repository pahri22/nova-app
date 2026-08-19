"""
==============================================================================
 NOVA A.I. — PREMIUM EXPERT PORTAAL  (portaal.py)
==============================================================================

 Live WebRTC avatar-consults via the official @d-id/client-sdk, served straight
 from Flask (no Vite, no npm build — the SDK loads from a CDN as an ES module).

 ARCHITECTURE (the smart part)
 -----------------------------
   Browser ──connect──▶  D-ID Agent      = the live FACE + voice (WebRTC stream)
   Browser ──/api/chat─▶ motor.py (5000) = YOUR brain (memory, kennisbank, ...)
   motor.py answer ──▶ manager.speak()  = avatar says YOUR text, live

 So motor.py stays the brain. D-ID only provides the live talking face. You can
 also stop rendering /talks videos (out_video_url) entirely — the live stream
 replaces them, which is faster and cheaper.

 WHAT YOU MUST DO ONCE (see SHOWROOM_README.md for the click-by-click guide)
 ---------------------------------------------------------------------------
   1. In D-ID Studio → Agents, create one Agent per expert using the matching
      photo from gezichten/. Pick its voice (set it to your ElevenLabs voice
      for an identical sound). Each saved Agent gives you an agent_id (agt_...).
   2. Generate a public, domain-restricted CLIENT KEY in D-ID Studio.
   3. Paste the client key + the 12 agent_ids into the CONFIG block below
      (or set them as environment variables).

 RUN
 ---
   Terminal 1:  python motor.py      # your brain on port 5000
   Terminal 2:  python portaal.py    # this portal on port 8501
==============================================================================
"""

import os
import json
import requests
from flask import Flask, render_template_string, send_from_directory, request, jsonify

app = Flask(__name__)

# ===========================================================================
#  CONFIG  — the only block you normally edit
# ===========================================================================

# Public, domain-restricted D-ID Client Key (NOT your secret Basic API key).
# Prefer an env var; falls back to the inline string for quick local tests.
DID_CLIENT_KEY = os.getenv("DID_CLIENT_KEY", "PLAK_HIER_JE_D-ID_CLIENT_KEY")

# Your 12 experts. Fill in "agent_id" once you create each Agent in D-ID Studio.
# Leave it as "" (empty) and the portal still works in TEXT-ONLY mode for that
# expert, so you can keep building before all agents exist.
EXPERTS = {
    "1":  {"naam": "Dokter Eva",        "rol": "Huisarts",            "agent_id": os.getenv("AGENT_1",  "")},
    "2":  {"naam": "mr. Visser",        "rol": "Advocaat",            "agent_id": os.getenv("AGENT_2",  "")},
    "3":  {"naam": "Coach Rico",        "rol": "Life Coach",          "agent_id": os.getenv("AGENT_3",  "")},
    "4":  {"naam": "Reisgids Lisa",     "rol": "Reisadviseur",        "agent_id": os.getenv("AGENT_4",  "")},
    "5":  {"naam": "Chef Jeroen",       "rol": "Chef-kok",            "agent_id": os.getenv("AGENT_5",  "")},
    "6":  {"naam": "Sjors Monteur",     "rol": "Automonteur",         "agent_id": os.getenv("AGENT_6",  "")},
    "7":  {"naam": "Adviseur Bas",      "rol": "Financieel adviseur", "agent_id": os.getenv("AGENT_7",  "")},
    "8":  {"naam": "Tech-Expert Max",   "rol": "IT-specialist",       "agent_id": os.getenv("AGENT_8",  "")},
    "9":  {"naam": "Klusjesman Willem", "rol": "Allround klusser",    "agent_id": os.getenv("AGENT_9",  "")},
    "10": {"naam": "Psycholoog Lotte",  "rol": "Psycholoog",          "agent_id": os.getenv("AGENT_10", "")},
    "11": {"naam": "Opvoedcoach Sanne", "rol": "Opvoedcoach",         "agent_id": os.getenv("AGENT_11", "")},
    "12": {"naam": "Loodgieter Henk",   "rol": "Loodgieter",          "agent_id": os.getenv("AGENT_12", "")},
}

# Pinned SDK version (verified working). Bump deliberately when you want to.
DID_SDK_URL = "https://esm.sh/@d-id/client-sdk@1.2.3"

# motor.py (your brain) endpoint.
MOTOR_URL = os.getenv("MOTOR_URL", "http://127.0.0.1:5000/chat")


# ===========================================================================
#  ROUTES
# ===========================================================================

@app.route("/")
def home():
    return render_template_string(
        HTML_TEMPLATE,
        experts=EXPERTS,
        experts_json=json.dumps(EXPERTS),
        client_key=DID_CLIENT_KEY,
        sdk_url=DID_SDK_URL,
    )


@app.route("/gezichten/<path:filename>")
def serve_gezichten(filename):
    return send_from_directory("gezichten", filename)


@app.route("/api/chat")
def proxy_chat():
    """Front-end -> motor.py (your brain). We only need the TEXT back now;
    the live avatar handles the visuals. If motor.py also returns an
    'audio_url' (e.g. your ElevenLabs MP3, publicly reachable), we use it so
    the avatar speaks in your exact voice."""
    agent_id = request.args.get("agent_id")
    vraag = request.args.get("vraag")
    try:
        res = requests.get(MOTOR_URL, params={"agent_id": agent_id, "vraag": vraag}, timeout=60)
        return jsonify(res.json()), res.status_code
    except Exception:
        return jsonify({"error": "A.I. Motor is niet bereikbaar! Draait motor.py in terminal 1?"}), 500


# ===========================================================================
#  FRONT-END  (premium dark/gold theme, live D-ID stream)
# ===========================================================================

HTML_TEMPLATE = r"""
<!DOCTYPE html>
<html lang="nl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Nova A.I. — Premium Expert Portaal</title>
    <link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22><text y=%22.9em%22 font-size=%2290%22>👑</text></svg>">
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg-color: #0B0C10; --card-bg: #1F2833; --panel: #161C24;
            --accent-gold: #C5A059; --accent-copper: #B38867;
            --text-main: #FFFFFF; --text-muted: #9CA3AF; --line: #2C3539;
            --good: #34d399; --bad: #ff4d4d;
        }
        * { box-sizing: border-box; }
        body {
            font-family: 'Inter', sans-serif; background:
              radial-gradient(900px 500px at 80% -10%, rgba(197,160,89,0.10), transparent 60%),
              var(--bg-color);
            color: var(--text-main); margin: 0; padding: 24px;
            display: flex; flex-direction: column; align-items: center; min-height: 100vh;
        }
        h1 { color: var(--accent-gold); font-weight: 700; margin: 0 0 4px; text-transform: uppercase; letter-spacing: 3px; text-align: center; }
        .subtitle { color: var(--text-muted); margin-bottom: 32px; font-weight: 300; text-align: center; }

        /* ---- Wachtkamer (grid van experts) ---- */
        .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 16px; width: 100%; max-width: 860px; }
        .card { background: var(--card-bg); border: 1px solid var(--line); border-radius: 14px; padding: 18px; text-align: center; cursor: pointer; transition: all .25s ease; }
        .card:hover { border-color: var(--accent-gold); transform: translateY(-4px); box-shadow: 0 14px 28px rgba(197,160,89,.14); }
        .card img { width: 88px; height: 88px; border-radius: 50%; object-fit: cover; border: 2px solid var(--accent-copper); margin-bottom: 10px; }
        .card h3 { margin: 6px 0 2px; font-size: 15px; }
        .card span { font-size: 12px; color: var(--text-muted); }

        /* ---- Consult-studio ---- */
        .chat-container { width: 100%; max-width: 520px; background: var(--card-bg); border-radius: 18px; padding: 22px; box-shadow: 0 18px 40px rgba(0,0,0,.5); display: none; text-align: center; border: 1px solid var(--accent-gold); margin-top: 12px; }
        .btn-back { background: #343A40; color: #fff; border: none; margin-bottom: 14px; float: left; padding: 8px 14px; font-size: 12px; border-radius: 8px; cursor: pointer; }
        .expert-header { display: flex; align-items: center; justify-content: center; gap: 10px; margin-bottom: 16px; clear: both; }
        .expert-header h2 { margin: 0; color: var(--accent-gold); font-size: 22px; }
        .live-badge { font-size: 11px; color: var(--bad); font-weight: 700; border: 1px solid var(--bad); padding: 3px 8px; border-radius: 5px; white-space: nowrap; display: none; }
        .live-badge.on { display: inline-block; animation: blink 2s infinite; }
        @keyframes blink { 50% { opacity: .25; } }

        /* FaceTime-achtig kader voor de live stream */
        .videoframe { position: relative; width: 100%; aspect-ratio: 4/5; max-height: 420px; border-radius: 16px; overflow: hidden; background:#000; border: 1px solid var(--accent-copper); box-shadow: 0 0 50px -18px rgba(197,160,89,.6); margin: 0 auto 14px; }
        .videoframe video { position:absolute; inset:0; width:100%; height:100%; object-fit: cover; background:#000; }
        .videoframe .poster { position:absolute; inset:0; width:100%; height:100%; object-fit: cover; filter: brightness(.55); transition: opacity .5s; }
        .videoframe.live .poster { opacity: 0; }
        .frame-status { position:absolute; left:0; right:0; bottom:0; padding: 10px; font-size: 13px; color:#fff; background: linear-gradient(transparent, rgba(0,0,0,.75)); }

        .speaking-dot { display:inline-block; width:8px; height:8px; border-radius:50%; background: var(--good); margin-right:6px; vertical-align: middle; box-shadow:0 0 8px var(--good); }
        .speaking-dot.talking { animation: pulse 1s infinite; }
        @keyframes pulse { 50% { transform: scale(1.5); } }

        .loader { display: none; margin: 12px 0; color: var(--accent-gold); font-size: 14px; font-weight: 300; }

        /* Chat-invoer verschijnt PAS na verbinding */
        .input-group { display: none; margin-top: 6px; gap: 10px; }
        .input-group.show { display: flex; }
        input[type=text] { flex: 1; padding: 13px; border-radius: 9px; border: 1px solid #455A64; background: var(--bg-color); color:#fff; font-size: 14px; }
        input[type=text]:focus { border-color: var(--accent-gold); outline: none; }
        .send-btn { background: linear-gradient(135deg, var(--accent-gold), var(--accent-copper)); color:#000; border:none; padding: 13px 20px; border-radius: 9px; font-weight: 600; cursor:pointer; }
        .send-btn:hover { opacity:.92; }
        .send-btn:disabled { opacity:.5; cursor:not-allowed; }

        .chat-log { margin-top: 18px; max-height: 200px; overflow-y: auto; text-align: left; background: var(--bg-color); padding: 14px; border-radius: 10px; font-size: 14px; display: none; border: 1px solid var(--line); }
        .notice { background: rgba(197,160,89,.08); border:1px solid rgba(197,160,89,.4); color: var(--accent-gold); font-size: 13px; padding: 10px 12px; border-radius: 10px; margin-bottom: 12px; text-align:left; display:none; }
    </style>
</head>
<body>

    <!-- ============ WACHTKAMER ============ -->
    <div id="main-portal" style="width:100%; display:flex; flex-direction:column; align-items:center;">
        <h1>Nova A.I.</h1>
        <p class="subtitle">Premium On-Demand AI Adviesbureau</p>
        <div class="grid">
        {% for id, e in experts.items() %}
            <div class="card" onclick="openExpert('{{ id }}')">
                <img src="/gezichten/{{ id }}.jpg" alt="{{ e.naam }}">
                <h3>{{ e.naam }}</h3>
                <span>{{ e.rol }}</span>
            </div>
        {% endfor %}
        </div>
    </div>

    <!-- ============ CONSULT-STUDIO ============ -->
    <div id="chat-studio" class="chat-container">
        <button class="btn-back" onclick="closeExpert()">← Terug naar wachtkamer</button>
        <div class="expert-header">
            <h2 id="expert-name">Expert</h2>
            <span class="live-badge" id="live-badge">🔴 LIVE</span>
        </div>

        <div class="notice" id="notice"></div>

        <div class="videoframe" id="videoframe">
            <img class="poster" id="poster" alt="">
            <video id="video-player" autoplay playsinline></video>
            <div class="frame-status" id="frame-status">
                <span class="speaking-dot" id="speaking-dot"></span><span id="frame-status-text">Niet verbonden</span>
            </div>
        </div>

        <div id="loader" class="loader">Expert denkt na… ⏳</div>

        <div class="input-group" id="input-group">
            <input type="text" id="user-input" placeholder="Typ hier je vraag…">
            <button class="send-btn" id="send-btn" onclick="verstuurVraag()">Vraag</button>
        </div>

        <div id="chat-log" class="chat-log"></div>
    </div>

    <!-- ============ LOGICA ============ -->
    <script type="module">
        import * as sdk from "{{ sdk_url }}";

        const CLIENT_KEY = "{{ client_key }}";
        const EXPERTS = {{ experts_json | safe }};

        let manager = null;       // actieve D-ID sessie
        let currentId = null;
        let isLiveAvatar = false; // false => tekst-only fallback

        const $ = (id) => document.getElementById(id);

        // ---- UI helpers ----
        function setFrameStatus(text, color) {
            $("frame-status-text").textContent = text;
            if (color) $("frame-status-text").style.color = color;
        }
        function showNotice(msg) {
            const n = $("notice");
            if (!msg) { n.style.display = "none"; return; }
            n.textContent = msg; n.style.display = "block";
        }

        // ---- Verbinden met een expert ----
        window.openExpert = async function (id) {
            currentId = id;
            const expert = EXPERTS[id];

            $("main-portal").style.display = "none";
            $("chat-studio").style.display = "block";
            $("expert-name").textContent = expert.naam;
            $("poster").src = "/gezichten/" + id + ".jpg";
            $("chat-log").innerHTML = "";
            $("chat-log").style.display = "none";
            $("videoframe").classList.remove("live");
            $("live-badge").classList.remove("on");
            $("input-group").classList.remove("show");
            showNotice("");

            const keyOk = CLIENT_KEY && !CLIENT_KEY.startsWith("PLAK_HIER");
            const idOk = expert.agent_id && expert.agent_id.length > 3;

            // --- Geen live agent geconfigureerd? Val terug op tekst-only ---
            if (!keyOk || !idOk) {
                isLiveAvatar = false;
                $("input-group").classList.add("show");   // typen mag direct
                setFrameStatus("Tekst-modus (live avatar nog niet ingesteld)");
                showNotice(!keyOk
                    ? "⚙️ Stel je D-ID CLIENT KEY in (boven in portaal.py) om de live avatar te activeren. Tekst werkt nu al."
                    : "⚙️ Voor " + expert.naam + " is nog geen D-ID agent_id ingevuld. Maak de agent aan in D-ID Studio. Tekst werkt nu al.");
                $("user-input").focus();
                return;
            }

            // --- Live avatar opzetten ---
            isLiveAvatar = true;
            setFrameStatus("Verbinden met live avatar…", "var(--accent-gold)");
            $("loader").style.display = "block";

            const auth = { type: "key", clientKey: CLIENT_KEY };
            const callbacks = {
                onSrcObjectReady(stream) { $("video-player").srcObject = stream; },
                onConnectionStateChange(state) {
                    if (state === "connected") {
                        $("loader").style.display = "none";
                        $("videoframe").classList.add("live");
                        $("live-badge").classList.add("on");
                        $("input-group").classList.add("show");
                        setFrameStatus("Live verbonden", "var(--good)");
                        $("video-player").muted = false;
                        $("user-input").focus();
                    } else if (state === "connecting") {
                        setFrameStatus("Verbinden…", "var(--accent-gold)");
                    } else if (["disconnected", "closed", "failed"].includes(state)) {
                        $("videoframe").classList.remove("live");
                        $("live-badge").classList.remove("on");
                        if (state === "failed") setFrameStatus("Verbinding mislukt", "var(--bad)");
                    }
                },
                onVideoStateChange(state) {
                    const talking = state === "START";
                    $("speaking-dot").classList.toggle("talking", talking);
                    setFrameStatus(talking ? "Aan het woord…" : "Live verbonden", talking ? "var(--accent-gold)" : "var(--good)");
                },
                onError(error, data) {
                    console.error("[D-ID]", error, data);
                    setFrameStatus("Fout — zie console", "var(--bad)");
                },
            };
            const streamOptions = { compatibilityMode: "auto", streamWarmup: true };

            try {
                manager = await sdk.createAgentManager(expert.agent_id, { auth, callbacks, streamOptions });
                await manager.connect();
            } catch (err) {
                console.error("[D-ID] verbinden mislukt:", err);
                $("loader").style.display = "none";
                isLiveAvatar = false;
                $("input-group").classList.add("show"); // tekst blijft werken
                setFrameStatus("Live avatar niet beschikbaar — tekst werkt wel", "var(--bad)");
                showNotice("Kon geen live verbinding maken. Check je CLIENT KEY, het agent_id, en of je domein is toegestaan in D-ID Studio. (Microfoon/HTTPS? Zie README.)");
            }
        };

        // ---- Terug ----
        window.closeExpert = async function () {
            try { await manager?.disconnect(); } catch (e) {}
            manager = null;
            const v = $("video-player"); v.srcObject = null;
            $("main-portal").style.display = "flex";
            $("chat-studio").style.display = "none";
        };

        // ---- Vraag versturen ----
        window.verstuurVraag = async function () {
            const input = $("user-input");
            const vraag = input.value.trim();
            if (!vraag) return;

            const log = $("chat-log");
            log.style.display = "block";
            log.innerHTML = `<div style="color:var(--accent-gold); margin-bottom:8px;"><b>Jij:</b> ${vraag}</div>` + log.innerHTML;
            input.value = "";
            $("send-btn").disabled = true;
            $("loader").style.display = "block";

            try {
                // 1) JOUW brein (motor.py) levert de TEKST
                const res = await fetch(`/api/chat?agent_id=${currentId}&vraag=${encodeURIComponent(vraag)}`);
                const data = await res.json();
                if (data.error) { showNotice("Fout uit motor: " + data.error); return; }

                const antwoord = data.chat_text || "(geen antwoord)";
                log.innerHTML = `<div style="color:#fff; margin-bottom:14px; border-bottom:1px solid var(--line); padding-bottom:8px;"><b>${EXPERTS[currentId].naam}:</b> ${antwoord}</div>` + log.innerHTML;

                // 2) De LIVE avatar spreekt jouw antwoord uit
                if (isLiveAvatar && manager) {
                    if (data.audio_url) {
                        // Exacte ElevenLabs-stem: avatar lipsynct op jouw audio
                        await manager.speak({ type: "audio", audio_url: data.audio_url });
                    } else {
                        // Anders: laat de agent-stem (D-ID/ElevenLabs in Studio) de tekst zeggen
                        await manager.speak({ type: "text", input: antwoord });
                    }
                }
            } catch (err) {
                console.error(err);
                showNotice("Verbinding met motor.py verbroken. Draait terminal 1 nog?");
            } finally {
                $("send-btn").disabled = false;
                $("loader").style.display = "none";
                input.focus();
            }
        };

        // Enter = versturen
        $("user-input").addEventListener("keypress", (e) => { if (e.key === "Enter") window.verstuurVraag(); });

        // Net afsluiten bij sluiten tab
        window.addEventListener("beforeunload", () => manager?.disconnect());
    </script>
</body>
</html>
"""

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8501)
