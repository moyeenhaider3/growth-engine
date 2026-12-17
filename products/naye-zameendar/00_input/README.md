# Naye Zameendar — Product Input & Reference Dossier (`00_input`)

## 1. Product Name & Positioning Statement

**Product Name:** **Naye Zameendar** (`naye-zameendar`)  
**Positioning Statement:** An invite-only, buyer-side AI land discovery club for India that helps Indian families, business owners, and overseas NRIs spot emerging high-growth land areas early—using multi-year satellite history, highway and job-hub mapping, flood-height elevation checks, and state `.gov.in` land portals—before broker commissions or stalled projects consume hard-earned capital.

> **Important Scope Clarification:** Naye Zameendar researches emerging geographical growth areas and buyer-side verification signals across India's 28 States and 8 Union Territories. It is **not** a land broker, does **not** list or sell individual plots, and does **not** promise or guarantee price appreciation.

---

## 2. Table of Contents

1. [Product Name & Positioning Statement](#1-product-name--positioning-statement)
2. [Table of Contents](#2-table-of-contents)
3. [What the Product Is](#3-what-the-product-is)
4. [Primary Problems It Solves](#4-primary-problems-it-solves)
5. [Target Personas](#5-target-personas)
6. [Key Capabilities by Persona & Role](#6-key-capabilities-by-persona--role)
7. [Main User Workflows](#7-main-user-workflows)
8. [Setup & Onboarding Flows](#8-setup--onboarding-flows)
9. [Daily Usage Flows](#9-daily-usage-flows)
10. [Pricing, Free Features & Paid Features](#10-pricing-free-features--paid-features)
11. [Privacy & Permissions](#11-privacy--permissions)
12. [Security & Consent Behavior](#12-security--consent-behavior)
13. [Accessibility Features](#13-accessibility-features)
14. [Supported Platforms](#14-supported-platforms)
15. [Current Limitations & Pending Integrations](#15-current-limitations--pending-integrations)
16. [Legal, Advisory & Product Disclaimers](#16-legal-advisory--product-disclaimers)
17. [Source Links & Version Information](#17-source-links--version-information)

---

## 3. What the Product Is

Naye Zameendar is a full-stack Progressive Web Application (React 19 + TypeScript + Express + Firebase Auth/Firestore + Google Maps + Gemini AI) built around three distinct surfaces inside one codebase:

1. **Public Discovery & Private Access Landing Page:** Zero-API interactive showcase featuring a 2019-vs-2026 satellite expansion slider, an interactive 5-Map stack explorer, a filterable atlas of 19 pre-seeded growth areas across India, an interactive Bengaluru North sample report & downloadable A4 Official PDF, a "10× Mistake vs. Membership" capital calculator, FAQs, and a 60-second DPDP-compliant Request Access application.
2. **Invite-Only Member Workspace (Mobile-First PWA + Desktop):** Includes a beginner-friendly 3-Step **Find Land** wizard paired with a live interactive Google Map (Satellite / Map / Height layers), an AI Land Advisor chat with voice dictation, a hyper-local (~2.5 km geo-grid) 5-Map Report generator, 60-second executive audio briefings, 5-Map visual A4 PDF exports, interactive 7-point legal checklists, direct links to state `.gov.in` land-record portals, optional 30-year EC/title lawyer check requests, and personal Google Workspace (Drive, Docs, Sheets, Gmail) integration.
3. **Private Advisor / Admin Console:** An internal CRM and operations workbench for reviewing access requests (Kanban + mobile card pipeline + AI lead readiness scoring), issuing verified member invites, managing credit wallets and regional founding spot caps, browsing the permanent Firebase AI Research Vault, replying to top-up/legal check enquiries, managing Google Workspace sheets/drafts, tracking a 90-Day Growth & Sales Playbook, configuring Go-Live Desk contact settings, and reviewing the audit trail.

---

## 4. Primary Problems It Solves

| Buyer Pain Point | How Naye Zameendar Addresses It |
| :--- | :--- |
| **Seller-side broker bias (2%–5% commission)** | Independent, buyer-side membership model that never lists plots or takes builder/broker commissions. |
| **Speculative "coming soon" highway rumours** | Cross-checks grounded web/public `.gov.in` sources, highway exits, and live Google Maps anchors before assigning clarity scores. |
| **Monsoon flooding & drainage traps** | Includes a dedicated ground-height / terrain relief layer (`Height` mode + Static API `terrain` capture) and monsoon risk notes. |
| **Fragmented legal & local verification data** | Attaches the exact local Tehsildar/Mandal, Sub-Registrar (SRO), Planning Authority (DTCP/HUDA/BDA/etc.), and official state `.gov.in` portal (Bhoomi, MahaBhulekh, Dharani, Bhulekh, etc.) per report. |
| **High upfront research cost & blind AI spend** | Map exploration, budget/goal setup, and AI Advisor chatting are 100% free; credits deduct only after an explicit confirmation prompt (or open free at 0 credits if already unlocked). |
| **Distance verification for NRIs & busy families** | Generates shareable 5-Map A4 PDFs, 60-second audio briefings, Google Docs/Gmail shares, and structured on-site visit landmarks + a 7-point legal checklist. |

---

## 5. Target Personas

| Persona | Profile & Typical Capital | Primary Needs in Product |
| :--- | :--- | :--- |
| **Salaried Family Buyer** | First-time plot or retirement land buyers targeting `Under ₹40L` or `₹40L – ₹1Cr` in Tier-1 outskirts or Tier-2 hubs (e.g., Indore, Coimbatore, Mysuru, Jaipur). | Plain-English guidance without real-estate jargon, flood/legal caution alerts, 7-point site-visit checklist, and step-by-step discovery. |
| **Business Owner & Land Banker** | Founders/investors deploying `₹1Cr – ₹2.5Cr` or `₹2.5Cr+` across multiple Indian states (`3–5 Years` or `5–8 Years`). | Fast hyper-local (~2.5 km geo-grid) comparison across commercial highway frontage, industrial hubs, and permanent report archiving. |
| **Overseas NRI Buyer (UAE, US, UK, Singapore)** | Diaspora buyers evaluating Indian land remotely with family, CAs, or lawyers. | Multi-year visual satellite history, GPS-pinned 5-Map A4 PDF exports, shareable Google Docs/Gmail reports, local government office contacts, and optional ₹4,999 EC/title check requests. |
| **Advisory Desk / Admin (Internal Operator)** | Founder / senior advisory desk managing invite-only admissions and member operations. | Lead readiness scoring, one-click member invite provisioning, credit wallet & regional spot management, enquiry handling, and daily outreach tracking. |

---

## 6. Key Capabilities by Persona & Role

### Public Visitor (Unauthenticated)
- Inspect interactive hero map pins (`New Ring Road Exit`, `Fast New Construction`, `High, Dry Ground`).
- Scrub the 2019-vs-2026 satellite comparison slider and explore the interactive 5-Map stack.
- Filter 19 curated emerging areas by State and Entry Budget (`Under ₹40L`, `₹40L – ₹1Cr`, `₹1Cr – ₹2.5Cr`, `₹2.5Cr+`) with zero AI API usage.
- Preview and download the static-grounded Bengaluru North sample Official 5-Map PDF.
- Model capital protection scenarios using the 10× Mistake Calculator (`₹25L`–`₹5Cr`).
- Submit a 60-second Private Access Request with separate DPDP contact/marketing checkboxes.
- Install the app as a Progressive Web App (PWA) via native install prompt or guided iOS/Android steps.

### Approved Member (`role: 'member'`)
- **Find Land (3-Step Guided Wizard + Live Google Map):**
  - Step 1: Search any Indian city/town, filter across all 36 States/UTs, tap 6 quick starter belts, or click **Use My Location** (browser geolocation).
  - Step 2: Select Entry Budget, Primary Buying Goal (`Best Value for Money`, `Family Home / Plot`, `NRI Safe Process`, `Low Flood Risk`), Holding Plan (`3–5 Years`, `5–8 Years`, `8+ Years`), Land Purpose (`Residential Plot`, `Highway / Commercial`, `Farmhouse / Retreat`, `Long-Term Land Bank`), and optional ~2.5 km Local Priority focus.
  - Step 3: Preview protected scope, open previously unlocked matching reports for **0 extra credits**, or explicitly confirm **1 credit** to unlock.
  - Live `MemberMap` switcher between **Satellite** (`hybrid`), **Map** (`roadmap`), and **Height** (`terrain`).
- **AI Land Advisor:**
  - Free conversational chat with quick replies and microphone voice dictation (`/api/ai/transcribe`).
  - Explicit confirm-before-spend sheet to convert a conversation brief into a hyper-local 5-Map Land Report using Geo-Grid coordinate snapping (`/api/geo/resolve`) + Two-Layer Firestore Cache (`geoGroundCache` + `researchCache`).
- **My Reports Library (Permanent & Free to Re-open):**
  - Read full grounded markdown brief, inspect 5-Map per-layer score bars, listen to 60-second AI audio briefings (`/api/ai/briefing`), print cleanly (`@media print`), or download a dynamic Official 5-Map A4 PDF (including live Static Maps captures fetched via `/api/maps/layer-snapshots` and company seal stamp).
  - Track the interactive 7-point legal checklist (persisted per report in browser `localStorage`).
  - Access matched official state `.gov.in` land-record portals and submit a 30-year EC / Title Lawyer Check enquiry (`₹4,999`).
- **Google Workspace Hub:**
  - Save reports into a `"Naye Zameendar Reports"` Google Drive folder / Google Doc, sync unlocked reports into a Google Sheet (`Sync My Reports to Google Sheets`), and email formatted summaries via Gmail—always gated behind explicit confirmation modals.
- **My Plan & Wallet:**
  - Inspect credit balance, monthly allowance/reset rules, saved report count, renewal date, WhatsApp desk shortcut, credit top-up requests, PWA install button, and default buying preferences.

### Advisory Desk / Admin (`role: 'admin'`)
- **Access Requests Pipeline:** Kanban board & mobile card/table views, slide-over applicant details, timestamped call/WhatsApp notes, AI readiness & fit scoring (`/api/ai/score`), and 1-click Member Invite creation (`memberInvites`) with copyable welcome note (including `1-Credit Demo Trial` or standard plan presets).
- **Members CRM:** Search/filter active & paused members, switch plans, toggle active/suspended status, grant `+5` / `+10` / `Reset 10` credits, and extend annual renewal by 1 year.
- **90-Day Growth & Sales Playbook:** Built-in command center (`Overview`, `13-Week Plan`, `Daily Tracker & Burn`, `Scripts & Objections`) tracking live Firestore leads/members/API costs alongside `localStorage` daily outreach metrics.
- **Regional Founding Spots, AI Reports Vault, Enquiries, Workspace CRM Sync, Go-Live Desk Settings & Audit Log.**

---

## 7. Main User Workflows

```text
[Public Landing] ──(Request Access + DPDP Consent)──► [Firestore: accessRequests]
       │                                                       │
       │                                           (Admin reviews + scores + approves)
       │                                                       ▼
       │                                          [Firestore: memberInvites/{emailKey}]
       ▼                                                       │
[Member Login (Google Auth)] ◄─────────────────────────────────┘
       │
       ├──► First Login ──► [3-Step Skippable Welcome Tour]
       │
       ├──► [Tab: Find Land] ──► Place + Budget/Purpose ──► Confirm 1 Credit?
       │         │                                                │ (Yes)
       │         │                                                ▼
       │         │                          POST /api/geo/resolve (0.02° ~2.5 km grid)
       │         │                                  │
       │         │                    ┌─────────────┴─────────────┐
       │         │           geoGroundCache hit?         Research cache hit?
       │         │            (Objective geo facts)       (Tailored intent brief)
       │         │                    └─────────────┬─────────────┘
       │         │                                  ▼
       │         │               POST /api/ai/research + /api/ai/score
       │         │                                  │
       │         │                                  ▼
       │         └──► [Firestore: savedResearch] (0 credits to re-open forever)
       │
       ├──► [Tab: AI Advisor] ──► Free Chat / Voice Note ──► Confirm 1 Credit ──► Report
       ├──► [Tab: My Reports] ──► Audio Briefing / 5-Map A4 PDF / 7-Point Checklist / .gov.in
       ├──► [Tab: Drive / Workspace] ──► Save Google Doc / Sync Sheets / Send Gmail
       └──► [Tab: Account / Plan] ──► Wallet / Top-Up Request / Default Preferences / PWA Install
```

---

## 8. Setup & Onboarding Flows

### Visitor-to-Member Activation Flow
1. **Submit Request Access (`PublicLanding.tsx`):** Required fields: Full Name, Mobile Number (+ optional WhatsApp checkbox), Email (used for Google Sign-In), City, Country, Preferred Plan (`explorer_2`, `credit_block_10`, `annual_founding`, `private_concierge`, or `unsure`), and mandatory unticked DPDP contact consent checkbox. Optional accordion captures budget band, purchase timeline, target cities/call time, and referral source. A hidden honeypot field filters automated bots.
2. **Admin Verification & Invite (`AdminConsole.tsx`):** Admin reviews request, optionally runs calibrated AI readiness scoring, logs outreach notes, and clicks **Approve & Create Member**. This writes a `pending` document to `memberInvites/{sanitizedEmail}` (setting plan, regional spot group, start/end dates, and initial credits) and generates a copyable welcome note.
3. **Member Google Sign-In & First-Run Welcome (`App.tsx` + `MemberApp.tsx`):**
   - If not yet approved (or paused), the user sees the **Invite-Only Access Gate** showing their signed-in email, advisory desk response SLA, WhatsApp link, Request Private Access button, and Sign Out.
   - Upon first verified login matching a `pending` invite, `App.tsx` atomically provisions `users/{uid}` and marks the invite `claimed`.
   - New users (`onboardingCompleted === false`) are greeted by a skippable 3-step native bottom sheet / modal welcome tour explaining free exploration vs. 1-credit report unlocking.

---

## 9. Daily Usage Flows

1. **Researching a New Belt (Find Land Wizard):** Select city/state or GPS -> verify free live Google Map (`Satellite`, `Map`, or `Height`) -> pick budget/goal/horizon/land purpose/optional ~2.5 km priority -> check if a matching report is already unlocked (0 credits) -> confirm 1 credit -> read or export PDF.
2. **Voice-Assisted Advisory Consultation (AI Advisor):** Tap microphone button (`VoiceRecorderButton`) -> transcribe Indian English voice note via `/api/ai/transcribe` -> refine criteria in free chat -> tap **Unlock 5-Map Report** -> confirm 1 credit.
3. **Field Due Diligence & Family Sharing (My Reports):** Open saved report -> play 60s Audio Briefing (`Kore` advisor voice) -> download A4 5-Map Official PDF -> verify state `.gov.in` portal -> check off the 7 on-site/legal items -> optionally email or save to Google Docs for CA/lawyer/family review.
4. **Daily Admin Triage (Admin Console):** Check >48h overdue badge on Requests -> run AI readiness checks -> log call notes -> respond to Credit Top-Up or ₹4,999 EC Lawyer enquiries -> track daily outreach & AI cost telemetry in Growth Playbook.

---

## 10. Pricing, Free Features & Paid Features

### Always Free (Inside Approved Member Workspace & Public Site)
- Public landing page, 2019-vs-2026 slider, 19-area preview atlas, Bengaluru North sample PDF, and 10× calculator.
- Live interactive Google Map browsing (`Satellite`, `Map`, `Height` layers) and **Use My Location**.
- Budget, horizon, goal, and ~2.5 km pocket focus selection.
- Unlimited **AI Land Advisor** chat + voice dictation.
- Re-opening any previously unlocked report in **My Reports**, downloading its Official PDF, replaying audio briefings, and using the 7-point checklist (`0 extra credits`).

### Paid Membership Ladder (Verified in `src/data/seedData.ts` & `src/components/public/PublicLanding.tsx`)

| Plan ID | Display Name | Price (INR / USD Approx.) | Credits & Validity | Upgrade Credit / Extras |
| :--- | :--- | :--- | :--- | :--- |
| `explorer_2` | **2-City Trial Pass** | `₹2,999` (`~$39 USD`) | 2 complete reports · Valid 14 days | 100% of ₹2,999 adjusted toward Starter or Annual Pass within 14 days. |
| `credit_block_10` | **Starter 10-Report Pack** | `₹14,999` (`~$179 USD`) | 10 complete reports · Valid 90 days | 100% of ₹14,999 adjusted toward Founding Annual Pass within 30 days. |
| `annual_founding` | **Founding Annual Pass** *(Most Popular)* | `₹89,999 / year` (`~$1,099 USD / yr`, `₹7,500/mo incl. GST`) | 10 credits/month (auto-resets monthly, up to 120/yr) | Priority WhatsApp & NRI Team support; all unlocked reports kept forever. |
| `private_concierge` | **Private NRI / Family Desk** | `₹2,49,999 / year` (`~$2,999 USD / yr`) | High monthly allowance *(see Section 15 note: copy states `50+/mo`; code resets `30` on claim vs `50` on admin preset)* | 2 included 30-year EC & Title Lawyer Checks (`₹9,998` value), joint family/CA/lawyer calls, 2 extra family invite passes. |

*Note:* Onboarding/billing collection is handled offline/manually via the Advisory Desk (WhatsApp / phone call + Admin invite activation); there is no automated self-serve payment gateway checkout in-app.

---

## 11. Privacy & Permissions

### Declared Hardware & Browser Permissions (`metadata.json`, `index.html`, source files)
- **Geolocation (`navigator.geolocation`):** Requested *only* when an authenticated member taps **Use My Location** in Step 1 (`Find Land`) to center Google Maps and resolve nearby Geo-Grid coordinates. Optional; manual city/state typing works without it.
- **Microphone (`navigator.mediaDevices.getUserMedia`):** Requested *only* when a member or admin taps the **Voice Note / Dictate** button (`VoiceRecorderButton`). Audio is encoded client-side (`audio/webm`) and sent to `POST /api/ai/transcribe` for one-shot transcription without storing raw audio in Firestore.
- **Google OAuth Scopes (`src/lib/firebase.ts`):** Requests Firebase Google Sign-In plus `WORKSPACE_SCOPES` (Google Drive, Docs, Sheets, Gmail) so Workspace Hub features work without re-prompting. Access tokens stay strictly in JS memory (`cachedWorkspaceToken`), never `localStorage` or `sessionStorage`. *(See Section 15 regarding scope bundling.)*

### Data Storage Boundaries
- **Firestore (`db`):** Stores public config/plans/cohorts, access requests (`accessRequests`), member invites (`memberInvites`), user profiles (`users`), saved reports (`savedResearch`), enquiries (`enquiries`), activity logs (`activity`), and shared hyper-local caches (`geoGroundCache`, `researchCache`).
- **Browser `localStorage`:** Stores only non-sensitive UI/checklist state (`nz_checklist_<reportId>`, `nz_admin_growth_v1` tracker state).
- **Google Maps Imagery Policy (`server.ts`):** Static map captures used in Official PDFs are proxied ephemerally in memory via `/api/maps/layer-snapshots` and are **never** cached to disk or Firestore.

---

## 12. Security & Consent Behavior

- **DPDP Act 2026 Consent Model (`PublicLanding.tsx`):**
  - Contact consent checkbox (`contactConsent`) is unticked by default and required before submitting `accessRequests`.
  - Marketing updates checkbox (`marketingConsent`) is completely separate and unticked by default.
  - Consent version (`DPDP-2026-v1`) and ISO timestamp (`consentTimestamp`) are recorded on submission alongside honeypot bot filtering.
- **Firestore Security Rules (`firestore.rules`):**
  - Strict role-based access (`isSignedIn()` + `isVerifiedEmail()` + `isAdmin()` via `admins` collection or verified bootstrap admin email).
  - Unauthenticated public users can read `settings/publicConfig`, `plans`, and `cohorts`, and submit valid schema-checked `accessRequests` (`status == 'new'`), but **cannot** read others' requests, member profiles, or `savedResearch`.
  - Members can read/create/delete only their own `savedResearch` (`uid == request.auth.uid`), read/update safe preference fields on their own `users/{uid}` doc (cannot self-escalate `role`, `membershipStatus`, or exceed allowed credit bounds), and read/create their own `enquiries`.
  - Active members can read `geoGroundCache` and `researchCache`, while creating new cache entries checks field bounds.
- **Server-Side API Key Isolation (`server.ts`):** Gemini API key (`GEMINI_API_KEY`) and Google Maps Static/Geocoding proxy key remain strictly server-side behind `/api/*` Express endpoints.
- **Explicit Spend & Workspace Gates:** Every credit-consuming action (`confirmUnlockOpen`, `confirmOpen`) and external Google Workspace action (`WorkspaceConfirmModal` for Drive/Docs/Sheets/Gmail) requires explicit user confirmation.

---

## 13. Accessibility Features

- **Touch Targets & Thumb Ergonomics:** Interactive controls and bottom navigation items enforce `min-h-[44px]` to `min-h-[48px]` sizing across mobile screens (`MobilePrimitives.tsx`, `MemberApp.tsx`, `AdminConsole.tsx`).
- **Safe-Area Insets:** `.pt-safe` and `.pb-safe` CSS helpers + `viewport-fit=cover` respect iOS/Android notches and home indicators.
- **Reduced Motion Support:** `src/index.css` explicitly disables infinite scan animations and switches `scroll-behavior` to `auto` under `@media (prefers-reduced-motion: reduce)`.
- **Printable High-Contrast Light Output:** `@media print` strips navigation/chrome and switches backgrounds to `#FFFFFF` with `#1C1917` text; PDFs render in dark-on-light (`#1C1917` on `#FCF9F8`).
- **Semantics & Keyboard:** Native `<button>`, `<select>`, `<label for>`, `aria-label`, `aria-expanded`, `aria-modal`, and Escape-to-close on `MobileBottomSheet`.
- **Tabular Numerals:** `IBM Plex Mono` + `.tabular-nums` prevents layout jitter on scores, credits, and coordinates.
- **Gaps / Planned Accessibility Work:** No dedicated in-app light-mode toggle, high-contrast (`hc`) palette toggle, or custom `lg`/`xl` typography scaler currently exists in UI settings (relies on OS/browser zoom and print mode). **To confirm:** whether dedicated `hc` / `lg` / `xl` UI toggles will be added in a future release.

---

## 14. Supported Platforms

| Platform / Mode | Support Status | Notes |
| :--- | :--- | :--- |
| **Modern Web (Desktop)** | Supported | Responsive dark-gold UI verified up to `max-w-7xl`; Chrome, Safari, Edge, Firefox. |
| **Mobile Web (iOS Safari & Android Chrome)** | Supported | Mobile-first fixed bottom navigation bar, swipe-to-dismiss spring bottom sheets, `48px` touch targets, `touch-action: manipulation`. |
| **Installable PWA** | Supported | `vite-plugin-pwa` with `standalone` portrait manifest, service worker (`autoUpdate`), `OfflineIndicator` banner, Android `beforeinstallprompt` + guided iOS Share -> Add to Home Screen instructions. |
| **Google Play Store (Android TWA / APK)** | Not Yet Packaged (`play_store_url: null`) | No Android/TWA wrapper or Play Store URL exists in the repository yet; assets in `00_input` prepare for future Play Store launch. |
| **Native iOS App Store** | Not Supported | Web / Home-Screen PWA only. |

---

## 15. Current Limitations & Pending Integrations

1. **Bundled Google Workspace OAuth Scopes (`ENH-04` pending):** `src/lib/firebase.ts` currently attaches broad Drive, Docs, Sheets, and Gmail scopes directly to the primary Google Sign-In flow rather than requesting minimal `email`/`profile` at login and incremental Workspace scopes on first export.
2. **Tier Credit Allowance Discrepancy (`private_concierge`):** `seedData.ts` markets `"50+ Report Credits/mo"` and `AdminConsole.tsx` invite modal sets `50` initial credits, whereas `App.tsx` sets `monthlyAllowance: 30` on invite claim (and `PublicLanding.tsx` select lists `30 reports/month + RM`), and `AdminConsole.tsx` credit-adjustment helper sets `monthlyAllowance: 10`. **To confirm:** canonical monthly allowance (`30` vs `50`) for Private NRI / Family Desk before external billing launch.
3. **Manual Payment & Activation Workflow:** There is no Razorpay, Stripe, or Google Play Billing SDK integration; membership upgrades, renewals, and credit top-ups are requested via Firestore enquiries / WhatsApp and provisioned manually by an Admin.
4. **Google Maps API Key Dependency:** Live `MemberMap` and `/api/maps/layer-snapshots` require `VITE_GOOGLE_MAPS_API_KEY` / server Maps key; without keys, `MemberMap` falls back to a preview placeholder and PDFs fall back to curated cartographic artwork in `src/assets/images/`.
5. **No In-Repo Visual Regression Test Dependency:** `package.json` includes no Playwright, Puppeteer, or Cypress dependency; screenshots are captured deterministically using [`screenshots/capture_screenshots.mjs`](./screenshots/capture_screenshots.mjs) with an out-of-repo Playwright/Chromium binary (`/tmp/pw-capture`) + Ghostscript and validated via [`screenshots/capture_screenshots.sh`](./screenshots/capture_screenshots.sh).
6. **Legacy Light-Theme Copy in Internal Brand Docs:** `marketing/BRAND_GUIDELINES.md` still references the pre-redesign light `#FCF9F8` UI palette, whereas the live web/PWA app now uses Obsidian Dark-Gold (`#0B0D10` / `#C9A45C`), keeping `#FCF9F8` exclusively for generated A4 PDFs and print view.

---

## 16. Legal, Advisory & Product Disclaimers

- **Not a Real Estate Broker or RERA Agent:** Naye Zameendar does not buy, sell, broker, or market individual land parcels or developer projects, and receives zero seller/builder commissions.
- **Informational & Educational Decision Support Only:** 5-Map Clarity Scores, Value-for-Money scores, AI Advisor responses, and audio briefings synthesize public web, satellite, elevation, and mapping signals; AI and public records can contain lag or omissions.
- **No Return Guarantees:** Land markets are illiquid and subject to zoning, regulatory, infrastructure delays, and macroeconomic risk. No appreciation or return multiple is guaranteed.
- **Mandatory Independent Legal Due Diligence:** Before paying any advance or executing a sale deed, buyers must independently obtain a 30-year Encumbrance Certificate (EC), parent-deed chain verification, NA/CLU conversion order, DTCP/RERA/planning sanction, physical survey demarcation, and verification on official state `.gov.in` portals (`Bhoomi`, `MahaBhulekh`, `Dharani`, `Bhulekh`, etc.) with a licensed local property advocate.

---

## 17. Source Links & Version Information

| Item | Value / Path |
| :--- | :--- |
| **Product Slug** | `naye-zameendar` |
| **App Package Version** | `0.0.0` (from `package.json`, live build iteration) |
| **Live Hosted Preview URL** | `https://ais-pre-m6g66q7rn67zocxv24ofja-899128264529.asia-southeast1.run.app` |
| **Listed Brand Website URL** | `https://naye-zameendar.ai.studio/` |
| **Google Play Store URL** | `null` (Not yet published to Google Play) |
| **Verified Source Files** | `metadata.json`, `index.html`, `package.json`, `vite.config.ts`, `server.ts`, `firestore.rules`, `src/App.tsx`, `src/types.ts`, `src/data/seedData.ts`, `src/lib/firebase.ts`, `src/lib/geoCache.ts`, `src/lib/officialPdf.ts`, `src/components/public/*`, `src/components/member/*`, `src/components/admin/*`, `src/components/ui/*` |
| **To Confirm Items** | Canonical `private_concierge` monthly credit cap (`30` vs `50`), final custom production domain vs Cloud Run URL, whether `hc` / `lg` / `xl` in-app display toggles will be built, and target Play Store package ID for future TWA launch. |
