# Prompt 08 — v0 Frontend (with Application Modal)

## Instructions

1. Go to v0.app
2. Sign in, apply coupon: NVIDIA_V0 ($30 credit)
3. Paste the full prompt below into the v0 chat box
4. Deploy to Vercel
5. Set environment variable: NEXT_PUBLIC_API_URL=http://localhost:8000

---

## The v0 Prompt (paste this exactly)

Build a full-stack Next.js web app called "Compass — AI Benefits Navigator".

OVERALL DESIGN:
Dark theme. Background #0a0a0a. Accent color amber #f59e0b.
Two-column layout that stacks vertically on mobile.
Font: Inter for UI, JetBrains Mono for terminal panel.
Clean, flat surfaces. No gradients, no glassmorphism, no shadows.

LEFT COLUMN — Input and Results:

Header section:
- Large "🧭 Compass" with subtitle "AI Benefits Navigator" in muted gray
- Tagline below: "Describe your situation. We'll find every dollar you're owed."

Input section:
- Textarea (full width, 4 rows): placeholder "Describe your situation in plain
  language — your age, family, income, and what's changed recently..."
- Two buttons in a row:
  - "Find My Benefits" (primary, amber background, full width flex-grow)
  - "Try Demo" (secondary, outline style, fixed width)
- Loading state on button: spinner + "Agent is working..."

Results section (hidden until agent completes, then fades in):
- Summary bar: "You qualify for X programs · Est. $Y/month" in large amber text
- Eligibility cards — one per program, fade in with 150ms stagger:
  Each card contains:
    - Left: program name (bold white) + green "✓ Eligible" badge
    - Right: estimated monthly benefit in large amber (e.g. "$766/mo")
    - Below: benefit description in muted gray, small
    - Expandable "Documents needed" section (collapsed by default)
    - Two buttons: "Apply Online →" (links to apply_url) and
      "Prepare My Application" (opens application modal, amber outline style)
- At bottom of all cards:
  - Total: "Total estimated support: $1,366/month" large and amber
  - "Immediate Next Steps" numbered list in a subtle box

Right column — Agent Terminal:

Header: "Agent Reasoning" with a pulsing green dot when active (stops when done)

Terminal panel:
- Dark background #0d1117
- Monospace font (JetBrains Mono)
- Green text #22c55e for trace lines
- Each line types in character by character at 15ms/char speed
- Elapsed time stamp on each line: "[0.4s]" in muted gray
- Blinking cursor at bottom while agent is active
- When done: show "━━━ Analysis complete ━━━" in amber
- Subtle scanline effect using CSS repeating-linear-gradient

APPLICATION MODAL (the new feature):

Triggered by "Prepare My Application" button on any eligibility card.
Full-screen overlay with centered modal card (max-width 600px).

Modal header:
- Program name + "Pre-filled Application"
- Subtitle: "X% complete — filled from your situation"
- Progress bar showing completion percentage in amber
- Close button (X) top right

Modal body — two sections:

Section 1: "Pre-filled Fields" 
- Table of field name / value pairs
- Fields that are complete: white text with green checkmark
- Fields needing input (contain "needed" or placeholder): amber text with pencil icon
- Special flags (if any) shown as amber banner at top:
  e.g. "⚑ Qualifies for EXPEDITED processing (3 days) due to recent job loss"

Section 2: "What to Bring"
- Required documents list with checkbox icons
- Each item as a row with a subtle checkbox

Modal footer:
- "Apply Online →" button (primary, amber, links to application_url)
- "Copy All Fields" button (secondary, copies form fields as text)
- Small text: "Compass pre-filled X% of this form from your situation description"

DEMO SCENARIO (pre-load when "Try Demo" is clicked):
"I'm a 34-year-old single mom in San Jose with 2 kids ages 4 and 7.
I just lost my warehouse job. My only income is $800/month from gig work."

API INTEGRATION:

POST to process.env.NEXT_PUBLIC_API_URL + "/run"
Body: {"situation": textarea value}
Response: Server-Sent Events

Parse SSE events:
  type="trace"        → append text to terminal panel with typewriter effect
  type="result"       → render eligibility cards on left (fade in staggered)
  type="applications" → store drafts in state, enable "Prepare My Application" buttons
  type="done"         → stop loading, stop cursor blink
  type="error"        → show red error message with "Try Demo Mode" button

State management:
  isLoading: bool
  traceLines: string[]
  eligibilityPacket: object | null
  applicationDrafts: object | null  (keyed by program_id)
  selectedDraft: object | null      (currently open modal)
  startTime: number                 (for elapsed time stamps)

ERROR STATE:
If API fails, show inline message:
"Unable to reach the agent. The demo data is still available."
With button: "Load Demo Results" that populates hardcoded mock data client-side.

FOOTER:
Small centered text: "Built with NVIDIA Nemotron Nano-9b + Super-120b · LangGraph · Tavily · Vercel"

---

## After v0 Deploys

1. Note your Vercel URL — this is your submission URL
2. Set NEXT_PUBLIC_API_URL=http://localhost:8000 in Vercel env vars
3. Test locally: open http://localhost:3000
4. Click "Try Demo" — confirm all three phases work:
   - Terminal streams trace lines
   - Eligibility cards appear after trace
   - "Prepare My Application" button opens the modal

## The Two Wow Moments in the UI

WOW #1 — The terminal panel streaming trace
Point at it and say: "This is Nemotron reasoning over eligibility rules in real time.
Not retrieving — deciding."

WOW #2 — The application modal
Click "Prepare My Application" on the SNAP card.
Say: "The agent already knows everything the form asks for. Instead of making
Maria fill out the same information again in government language — Compass
fills it for her. She downloads this and walks into the office ready to go.
78% of the application is already done."

## Fallback: Single File HTML

If v0 is slow or broken, tell Claude Code:
"Create a single index.html with no framework. Dark theme, two-column layout,
textarea + submit button on left, SSE streaming terminal on right, eligibility
cards that fade in, and an application modal that opens when Prepare My Application
is clicked. Handle all three SSE event types: trace, result, applications.
Vanilla HTML/CSS/JS only. Must open directly in a browser."
