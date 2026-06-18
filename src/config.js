/**
 * ============================================================================
 *  NOVA A.I. AGENCY — SHOWROOM CONFIGURATION
 * ============================================================================
 *
 *  This is the ONLY file you normally need to edit.
 *
 *  WHERE DO THESE VALUES COME FROM?
 *  --------------------------------
 *  1. Go to D-ID Studio:  https://studio.d-id.com  ->  "Agents"
 *  2. Create one Agent per avatar (Doctor, Mechanic, Lawyer, Parenting Coach).
 *     Give each one a face image, a voice, and an LLM "brain"/instructions.
 *  3. Each saved Agent gets an Agent ID that looks like:  agt_xxxxxxxx
 *  4. Generate a CLIENT KEY (a public, browser-safe, domain-restricted key)
 *     from the Agents embed / "Share" panel. It looks like a long base64 string.
 *
 *  SECURITY NOTE
 *  -------------
 *  The CLIENT KEY is designed to be used in the browser and is domain-locked
 *  in D-ID's settings. It is NOT the same as your secret "Basic" API key from
 *  app.py — never put that secret key in front-end code.
 *
 *  For local dev you can paste the values straight in below, OR put them in a
 *  .env file (see .env.example) and they will be picked up automatically.
 * ============================================================================
 */

// Prefer a .env value if present, otherwise fall back to the inline string.
export const DID_CLIENT_KEY =
  import.meta.env.VITE_DID_CLIENT_KEY || "PASTE_YOUR_D-ID_CLIENT_KEY_HERE";

/**
 * The four avatars in the showroom.
 *  - id:          the D-ID Agent ID (agt_...)
 *  - name:        display name in the dropdown
 *  - role:        short subtitle / specialty
 *  - tagline:     one-liner shown on the idle screen
 *  - accent:      neon accent color for this agent's UI theme
 */
export const AGENTS = [
  {
    id: import.meta.env.VITE_AGENT_DOCTOR || "agt_PASTE_DOCTOR_ID",
    name: "Dr. Aria Vance",
    role: "AI Medical Consultant",
    tagline: "General health guidance, on demand.",
    accent: "#38bdf8",
  },
  {
    id: import.meta.env.VITE_AGENT_MECHANIC || "agt_PASTE_MECHANIC_ID",
    name: "Marco Diesel",
    role: "AI Master Mechanic",
    tagline: "Diagnose that engine noise in seconds.",
    accent: "#22d3ee",
  },
  {
    id: import.meta.env.VITE_AGENT_LAWYER || "agt_PASTE_LAWYER_ID",
    name: "Counsel Eli Stone",
    role: "AI Legal Advisor",
    tagline: "Plain-language answers to legal questions.",
    accent: "#818cf8",
  },
  {
    id: import.meta.env.VITE_AGENT_COACH || "agt_PASTE_COACH_ID",
    name: "Coach Nadia Bloom",
    role: "AI Parenting Coach",
    tagline: "Calm, practical support for parents.",
    accent: "#2dd4bf",
  },
];
