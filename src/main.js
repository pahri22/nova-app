/**
 * ============================================================================
 *  NOVA A.I. AGENCY — SHOWROOM LOGIC
 *  Live WebRTC avatar calls via the official @d-id/client-sdk (Agents).
 * ============================================================================
 *
 *  HOW THE SDK WORKS (high level)
 *  ------------------------------
 *  - createAgentManager(agentId, { auth, callbacks, streamOptions })
 *      Opens a WebRTC session with a D-ID Agent. D-ID hosts the avatar's
 *      face, voice AND brain (the LLM you configured in Studio).
 *  - manager.connect()      -> negotiates the WebRTC peer connection.
 *  - onSrcObjectReady(stream)-> gives us a MediaStream to attach to <video>.
 *  - manager.chat(text)     -> sends the user's message to the agent's brain;
 *                              the avatar answers out loud on the video stream.
 *  - manager.disconnect()   -> tears the call down.
 *
 *  We never touch a raw RTCPeerConnection — the SDK does all of that.
 * ============================================================================
 */

import * as sdk from "@d-id/client-sdk";
import { DID_CLIENT_KEY, AGENTS } from "./config.js";

/* --------------------------- DOM references ------------------------------- */
const $ = (id) => document.getElementById(id);

const agentSelect   = $("agentSelect");
const agentRole     = $("agentRole");
const agentTagline  = $("agentTagline");
const startBtn      = $("startBtn");
const startLabel    = $("startBtnLabel");
const endBtn        = $("endBtn");
const statusLight   = document.querySelector(".status__light");
const statusText    = $("statusText");

const videoFrame    = $("videoFrame");
const agentVideo    = $("agentVideo");
const idleAvatar    = $("idleAvatar");
const idleName      = $("idleName");
const livePill      = $("livePill");
const livePillText  = $("livePillText");

const transcript    = $("transcript");
const transcriptBox = $("transcriptScroll");
const composer      = $("composer");
const chatInput     = $("chatInput");
const sendBtn       = $("sendBtn");

$("year").textContent = new Date().getFullYear();

/* ------------------------------- State ----------------------------------- */
let agentManager = null;     // active D-ID session
let isConnecting = false;
let selectedAgent = AGENTS[0];

/* --------------------------- UI helpers ---------------------------------- */
function setStatus(state, message) {
  statusLight.setAttribute("data-state", state);
  statusText.textContent = message;
}

function applyAccent(agent) {
  document.documentElement.style.setProperty("--accent", agent.accent);
}

function initials(name) {
  return name
    .split(" ")
    .filter(Boolean)
    .slice(0, 2)
    .map((w) => w[0])
    .join("")
    .toUpperCase();
}

function renderSelectedAgent(agent) {
  selectedAgent = agent;
  applyAccent(agent);
  agentRole.textContent = `${agent.name} · ${agent.role}`;
  agentTagline.textContent = agent.tagline;
  idleAvatar.textContent = initials(agent.name);
  idleName.textContent = agent.name;
}

function addBubble(role, text) {
  const div = document.createElement("div");
  div.className = `bubble bubble--${role}`;
  div.textContent = text;
  transcriptBox.appendChild(div);
  transcriptBox.scrollTop = transcriptBox.scrollHeight;
}

function showLive(isLive) {
  videoFrame.classList.toggle("is-live", isLive);
  livePill.hidden = !isLive;
  transcript.hidden = !isLive;
  composer.hidden = !isLive;
  endBtn.hidden = !isLive;
  startBtn.hidden = isLive;
}

/* ------------------------- Populate dropdown ----------------------------- */
AGENTS.forEach((agent, i) => {
  const opt = document.createElement("option");
  opt.value = String(i);
  opt.textContent = `${agent.name} — ${agent.role}`;
  agentSelect.appendChild(opt);
});
renderSelectedAgent(AGENTS[0]);

agentSelect.addEventListener("change", (e) => {
  // Switching agent mid-call is not supported — end the current call first.
  if (agentManager) endCall();
  renderSelectedAgent(AGENTS[Number(e.target.value)]);
});

/* --------------------- Pre-flight credential check ------------------------ */
function credentialsLookValid(agent) {
  const keyMissing = !DID_CLIENT_KEY || DID_CLIENT_KEY.includes("PASTE_");
  const idMissing = !agent.id || agent.id.includes("PASTE");
  if (keyMissing) {
    setStatus("error", "Add your D-ID Client Key in src/config.js");
    return false;
  }
  if (idMissing) {
    setStatus("error", `Add the Agent ID for ${agent.name} in src/config.js`);
    return false;
  }
  return true;
}

/* ---------------------------- Start a call ------------------------------- */
async function startCall() {
  if (isConnecting || agentManager) return;
  if (!credentialsLookValid(selectedAgent)) return;

  isConnecting = true;
  startBtn.disabled = true;
  startLabel.textContent = "Connecting…";
  setStatus("connecting", "Establishing secure WebRTC stream…");

  const auth = { type: "key", clientKey: DID_CLIENT_KEY };

  /**
   * SDK callbacks. These fire as the WebRTC session progresses.
   */
  const callbacks = {
    // The live MediaStream is ready — attach it to our <video> element.
    onSrcObjectReady(stream) {
      agentVideo.srcObject = stream;
      return stream;
    },

    // 'connecting' | 'connected' | 'disconnected' | 'closed' | 'failed'
    onConnectionStateChange(state) {
      if (state === "connected") {
        isConnecting = false;
        showLive(true);
        setStatus("connected", `Live with ${selectedAgent.name}`);
        livePillText.textContent = "LIVE";
        chatInput.focus();
        // Audio needs a user gesture; the Start click counts, so unmute.
        agentVideo.muted = false;
        agentVideo.play?.().catch(() => {});
      } else if (state === "connecting") {
        setStatus("connecting", "Negotiating connection…");
      } else if (["disconnected", "closed", "failed"].includes(state)) {
        if (state === "failed") setStatus("error", "Connection failed. Try again.");
        teardownUI();
      }
    },

    // 'START' (avatar started speaking) | 'STOP' (finished)
    onVideoStateChange(state) {
      const talking = state === "START";
      livePillText.textContent = talking ? "SPEAKING" : "LIVE";
    },

    // New transcript lines. type is 'user' | 'answer' (and 'partial' chunks).
    onNewMessage(messages, type) {
      if (type === "partial") return; // ignore streaming partials in the UI
      const last = messages[messages.length - 1];
      if (!last) return;
      const role = last.role === "user" ? "user" : "agent";
      addBubble(role, last.content);
    },

    onError(error, errorData) {
      console.error("[D-ID] error:", error, errorData);
      setStatus("error", "Something went wrong — check the console.");
    },
  };

  // streamWarmup keeps an idle loop ready so the avatar appears instantly.
  const streamOptions = { compatibilityMode: "auto", streamWarmup: true };

  try {
    agentManager = await sdk.createAgentManager(selectedAgent.id, {
      auth,
      callbacks,
      streamOptions,
    });
    await agentManager.connect();
  } catch (err) {
    console.error("[D-ID] failed to start:", err);
    setStatus("error", "Could not start the consult — check console & config.");
    isConnecting = false;
    startBtn.disabled = false;
    startLabel.textContent = "Start Consult";
    agentManager = null;
  }
}

/* ----------------------------- End a call -------------------------------- */
function teardownUI() {
  showLive(false);
  agentVideo.srcObject = null;
  startBtn.disabled = false;
  startLabel.textContent = "Start Consult";
  isConnecting = false;
}

async function endCall() {
  try {
    await agentManager?.disconnect();
  } catch (err) {
    console.warn("[D-ID] disconnect issue:", err);
  } finally {
    agentManager = null;
    teardownUI();
    setStatus("idle", "Consult ended. Ready when you are.");
  }
}

/* ------------------------------ Send chat -------------------------------- */
async function sendMessage(text) {
  const message = text.trim();
  if (!message || !agentManager) return;
  chatInput.value = "";
  sendBtn.disabled = true;
  try {
    // Ask the agent's configured brain to respond (spoken on the stream).
    await agentManager.chat(message);
  } catch (err) {
    console.error("[D-ID] chat error:", err);
    addBubble("agent", "⚠️ I couldn't process that. Please try again.");
  } finally {
    sendBtn.disabled = false;
    chatInput.focus();
  }
}

/* ------------------------------ Wire events ------------------------------ */
startBtn.addEventListener("click", startCall);
endBtn.addEventListener("click", endCall);
composer.addEventListener("submit", (e) => {
  e.preventDefault();
  sendMessage(chatInput.value);
});

// Be tidy: close the WebRTC session if the tab is closed.
window.addEventListener("beforeunload", () => agentManager?.disconnect());

setStatus("idle", "Ready when you are.");
