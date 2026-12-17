# Naye Zameendar — Screenshot Taxonomy, Capture Workflow & Coverage Matrix

> **Capture Status:** **Captured & Verified (43 of 43 PNG files verified on disk).**  
> All 43 screenshots declared in [`manifest.json`](./manifest.json) were deterministically captured via [`capture_screenshots.mjs`](./capture_screenshots.mjs) against an isolated temporary Vite harness using sanitized demo fixtures (`Aarav Kulkarni`, `Meera Nair`, `Advisory Desk Demo`) and verified with [`capture_screenshots.sh --verify`](./capture_screenshots.sh).

---

## 1. Required Image Dimensions

| Format / Channel | Target Resolution (px) | Aspect Ratio | Scale / Notes |
| :--- | :--- | :--- | :--- |
| **Mobile PWA Portrait (Primary)** | `1080 × 2400` (or `390 × 844 @3x` -> `1170 × 2532`) | `9:19.5` / `9:20` | Chrome/Safari mobile viewport with safe-area padding (`viewport-fit=cover`). |
| **Google Play Store Phone** | `1080 × 1920` (min `1080px` short edge) | `9:16` | Export framed or raw phone captures for `hero_1` and `phone_2`–`phone_7`. |
| **Google Play Store Feature Graphic** | `1024 × 500` | `~2.05:1` | Derived composite hero (`#0B0D10` obsidian canvas + `#C9A45C` gold wordmark + `hero_1` visual). |
| **Tablet / 10-inch Play Store** | `1920 × 1200` | `16:10` | Recommended for `tablet_1` (`AdminConsole` Kanban & `MemberMap` split layout). |
| **Desktop Web & Documentation** | `1440 × 900` (PNG `@1x` or `@2x`) | `16:10` | Full 3-zone desktop header (`PublicLanding`, `MemberApp`, `AdminConsole`). |
| **Official A4 PDF Raster Preview** | `1240 × 1754` (A4 @ `150 DPI`) | `1:1.414` | Page 1 render of downloaded `Naye-Zameendar-*.pdf` in `light` theme. |

---

## 2. Folder Taxonomy (Deterministic User Journey Order)

| Folder | Domain Focus | Planned Count |
| :--- | :--- | :---: |
| `01_public_landing_and_install/` | Public hero telemetry, 2019-vs-2026 satellite slider, 5-Map stack, 19-area atlas, sample report/calculator, DPDP access form, PWA install sheet | 8 |
| `02_auth_and_invite_onboarding/` | Invite-only access gate (pending/paused), first-login 3-step welcome tour, PWA offline network banner | 4 |
| `03_member_discover_and_maps/` | 3-step Find Land wizard, live Google Maps (`Satellite`/`Map`/`Height`), missing-key fallback, ~2.5 km focus, cached 0-credit reuse, 1-credit confirmation sheet | 7 |
| `04_ai_advisor_and_voice/` | Free AI Land Advisor chat, Indian English mic dictation, live Geo-Grid loading, result + 60s Audio Briefing player, transient API error toast | 5 |
| `05_reports_pdf_and_workspace/` | Empty & populated My Reports library, detailed report drawer + 7-point checklist, state `.gov.in` portal & ₹4,999 EC modal, A4 Official PDF (`light`), print view (`light`), Workspace Hub confirm modal | 7 |
| `06_admin_operations_and_growth/` | Requests Kanban (>48h alert), Approve & Create Member Invite modal, Members CRM & credit controls, 90-Day Growth Playbook, AI Reports Vault, Go-Live Desk Settings | 6 |
| `07_plans_errors_and_responsive/` | Member Plan/Account tab, zero-credit wallet prompt, ErrorBoundary fallback, mobile bottom nav (`lg`), landing FAQ/pricing (`xl`), planned high-contrast (`hc`) accessibility check | 6 |

---

## 3. Filename Convention

Every asset **must** strictly follow:

```text
<domain>/<sequence>_<screen_slug>__<state_slug>__<theme>_<text_size>.png
```

- **`<sequence>`:** Two-digit zero-padded (`01`, `02`, ...)
- **`<screen_slug>`:** Snake-case UI screen or component name (e.g., `find_land_wizard`)
- **`<state_slug>`:** Exact truthful UI state (e.g., `step1_place_and_gps`, `validation_error`)
- **`<theme>`:** `dark` (primary app UI), `light` (Official A4 PDF & `@media print`), or `hc` (OS forced-colors / planned high-contrast reference)
- **`<text_size>`:** `md` (default 100%), `lg` (~125%–135%), `xl` (~150%–200%)

Regex enforced by `capture_screenshots.sh`:
`^[0-9]{2}_[a-z0-9_]+__[a-z0-9_]+__(light|dark|hc)_(md|lg|xl)\.png$`

Never reuse a single PNG across unrelated states.

---

## 4. Visual Theme Matrix

| Theme Code | Status in Live App | Where It Applies | Canonical Palette |
| :--- | :--- | :--- | :--- |
| `dark` | **Active (Default)** | All web & PWA screens (`PublicLanding`, `MemberApp`, `AdminConsole`, bottom sheets, error screens) | Canvas `#0B0D10`, Card `#12151B`, Text `#F6F2EA`, Gold `#C9A45C`, Trust `#34D399` |
| `light` | **Active (PDF & Print Only)** | Generated Official 5-Map A4 PDF (`officialPdf.ts`) and `@media print` browser layout | Canvas `#FCF9F8` / `#FFFFFF`, Ink `#1C1917`, Gold `#997736`, Emerald `#15803D` |
| `hc` | **OS Forced-Colors / Planned** | Browser `forced-colors: active` accessibility check (dedicated in-app `hc` switch **To confirm**) | High-contrast system focus outlines and explicit borders |

---

## 5. Supported Personas

- `Visitor`: Unauthenticated prospective family, salaried, business, or NRI buyer on the public landing page.
- `Member`: Approved Google-authenticated buyer inside Member Workspace.
- `NRI Buyer`: Member flows highlighting remote due diligence (terrain height, Official A4 PDF, `.gov.in` state portals, ₹4,999 EC check, voice dictation).
- `Admin`: Advisory Desk operator inside Admin Console.
- `All`: Cross-surface system states (PWA install sheet, Offline banner, ErrorBoundary).

---

## 6. Safe Demo Data Rules (Strict)

Never capture screenshots showing real user accounts, personal phone numbers, real residential addresses, API keys, or OAuth tokens. Use these sanitized fixtures exclusively:

- **Demo Member:** `Aarav Kulkarni` (`member-demo@example.invalid`, `+91 98000 11223`, City: `Pune`, Country: `India`)
- **Demo NRI Member:** `Meera Nair` (`nri-demo@example.invalid`, `+971 50 000 1122`, City: `Dubai`, Country: `United Arab Emirates`)
- **Demo Admin Display:** `Advisory Desk Demo` (`advisor-demo@example.invalid`)
- **Forbidden Copy Words:** Never include `dossier`, `cohort`, `Sovereign`, `corridor`, or `geospatial` in captions, alt text, or demo inputs. Never promise guaranteed land returns.

---

## 7. Play Store Placement Recommendations (`play_store_slot`)

Although `play_store_url` is currently `null` (app runs as Web + installable PWA), slots are pre-mapped for a future Trusted Web Activity (TWA) Play Store launch:

| Slot | Planned Screenshot ID | Storyboard Headline |
| :--- | :--- | :--- |
| `hero_1` | `nz_01_01_hero_atlas_pin_dark_md` | **Spot India's emerging land areas early** |
| `phone_2` | `nz_01_02_satellite_slider_split_dark_md` | **Compare 2019 vs 2026 satellite growth** |
| `phone_3` | `nz_03_01_find_land_step1_gps_dark_md` | **Pick any city or state on live Google Maps** |
| `phone_4` | `nz_04_01_ai_advisor_welcome_dark_md` | **Chat free with AI Land Advisor or dictate notes** |
| `phone_5` | `nz_05_03_unlocked_report_sheet_dark_md` | **5-Map clarity scores & 7-point legal checklist** |
| `phone_6` | `nz_05_05_official_5map_pdf_light_md` | **Download Official 5-Map A4 PDF with sources** |
| `phone_7` | `nz_07_04_mobile_bottom_nav_lg_dark_lg` | **Thumb-friendly mobile navigation & PWA app** |
| `tablet_1` | `nz_06_01_admin_requests_kanban_dark_md` | **Advisory operations & pipeline (internal / tablet)** |

---

## 8. Screenshot Coverage Matrix

| Domain | Captured Screens | Personas | Themes | Marketing Uses | Capture Notes |
| :--- | :---: | :--- | :--- | :--- | :--- |
| `01_public_landing_and_install` | 8 | Visitor, All | `dark` | Play Store (`hero_1`, `phone_2`), Landing, Social, Docs, QA | Captured & verified (mobile `1080×1920`, desktop `1440×900`, PWA install bottom sheet) |
| `02_auth_and_invite_onboarding` | 4 | Member, All | `dark` | Docs, QA, Landing | Captured & verified with sanitized demo invites & Playwright offline event simulation |
| `03_member_discover_and_maps` | 7 | Member, NRI Buyer | `dark` | Play Store (`phone_3`), Landing, Social, Docs, QA | Live Google Maps Hybrid & Terrain rendered (`01`–`03`); `!apiKey` fallback (`04`) captured via test key override |
| `04_ai_advisor_and_voice` | 5 | Member, NRI Buyer | `dark` | Play Store (`phone_4`), Landing, Social, Docs, QA | Deterministic mic stream, loading spinner, markdown + WAV Audio Briefing (`04`), and 503 error toast (`05`) verified |
| `05_reports_pdf_and_workspace` | 7 | Member, NRI Buyer | `dark`, `light` | Play Store (`phone_5`, `phone_6`), Landing, Social, Docs, QA | Includes `@media print` preview (`06`) and real jsPDF 5-Map A4 Page 1 rasterized via Ghostscript (`05`) |
| `06_admin_operations_and_growth` | 6 | Admin | `dark` | Play Store (`tablet_1`), Docs, QA | Tablet `1920×1200` Kanban (`01`) + desktop Invite modal, CRM, Growth Playbook, Vault, and Desk Settings |
| `07_plans_errors_and_responsive` | 6 | Member, Visitor, All | `dark`, `hc` | Play Store (`phone_7`), Landing, Docs, QA | Includes `1080×2400` `lg` bottom nav, `xl` pricing, `ErrorBoundary`, and `forced-colors` (`hc`) check |
| **Total** | **43** | **All Roles** | **`dark`, `light`, `hc`** | **Play Store, Web, Social, Docs, QA** | **All 43 PNGs captured, non-empty, header-verified, and visually inspected** |

---

## 9. Capture Workflow, Manifest Usage & Verification

### Automated Re-Capture & Checklist Runbook
1. Ensure the dev server is running cleanly on `http://127.0.0.1:3000` (`CAPTURE_BASE_URL` override supported) and Playwright is available in `/tmp/pw-capture` (or set `PLAYWRIGHT_PATH`).
2. Re-capture all 43 screenshots and validate PNG integrity in one command:
   ```bash
   ./products/naye-zameendar/00_input/screenshots/capture_screenshots.sh --capture
   ```
3. Or print the ordered manual/device capture checklist anytime:
   ```bash
   ./products/naye-zameendar/00_input/screenshots/capture_screenshots.sh --checklist
   ```
4. For manual capture of `05_official_5map_pdf__a4_page1_seal_and_layers__light_md.png`, Ghostscript renders Page 1 of the downloaded jsPDF export at `150 DPI` (`1240 × 1754` px).

### Manifest Validation & Verification Commands
- **Validate manifest schema, IDs, filenames, and zero-PII/forbidden-word hygiene (safe before PNGs exist):**
  ```bash
  ./products/naye-zameendar/00_input/screenshots/capture_screenshots.sh --manifest-only
  ```
- **Verify every PNG declared in `manifest.json` exists on disk, is non-empty, and has a valid PNG header:**
  ```bash
  ./products/naye-zameendar/00_input/screenshots/capture_screenshots.sh --verify
  ```
- **Regenerate/sync `manifest.json` skeletons from PNG files on disk (preserving existing metadata):**
  ```bash
  ./products/naye-zameendar/00_input/screenshots/capture_screenshots.sh --sync-from-files
  ```
