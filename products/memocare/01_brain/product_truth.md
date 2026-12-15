# MemoCare — Product Truth

**Tagline:** Calm daily medication & routine companion — built for older adults and connected with family caregivers in real time.  
**Platform:** Android 7.0+ (Version 2.0.8)  
**Experience:** 100% Ad-Free, Zero Data Selling, Privacy-Safe Analytics (Zero PHI)

## Official Links & Brand Identity
- **Google Play Store URL:** `https://play.google.com/store/apps/details?id=com.moyeen.memocare`
- **Landing Page URL:** `https://moyeenhaider3.github.io/memocare/`
- **HTTPS App Link Pattern:** `https://moyeenhaider3.github.io/memocare/join?code=XXXXXX` (72-hour expiry, single-use for caregiver-first drafts, automatic Play Install Referrer handoff + 6-character code fallback)
- **Primary Markets:** India, NRI Diaspora (US/UK/UAE/Canada), Global English
- **Brand Palette:**
  - Primary Teal: `#155E63`
  - Accent Green: `#357A54`
  - Warm Amber: `#C46835`
  - Warm Background: `#FAF6F0`
  - Night Canvas / Alert Canvas: `#121A1C` / `#0D3840`

## Buyer vs. End-User Split
- **Buyer (Caregiver — Adult Child):** Sets up the Care Circle on their own phone first, drafts reminders from the parent's prescription, sends a single WhatsApp/SMS `https://` invite link, monitors live status, receives missed/skipped/6-hour-offline alerts, edits routines/meal times remotely, sends Gentle Family Notes, and exports free Doctor Visit PDFs. **Only the Caregiver pays** ($4.99/month via Google Play after a 30-day free trial; one subscription covers all connected loved ones).
- **End-User (Patient — Older Adult):** **Never pays (100% Free Forever).** Explicitly approves or declines caregiver access before any data is shared. Uses a calm, large-print interface with one clear action at a time, meal-anchored or chained reminders, full-screen spoken alarms, offline reliability, and free on-device Doctor PDF exports.

## Verified Features

### Patient Mode (100% Free Forever)
1. **Consent-First Care Circle Pairing:** Approves Caregiver-First HTTPS invites (previews drafted reminders before importing) or incoming Caregiver join requests on Today/Settings. Can remove any caregiver instantly. Two-Account Rule keeps Patient and Caregiver Google accounts separate.
2. **Short Senior Onboarding & Guided Alarm Setup:** One action per screen. Plain-English checklist for Notifications (`POST_NOTIFICATIONS`), Exact Alarms (`SCHEDULE_EXACT_ALARM`), Full-Screen Lock Alerts (`USE_FULL_SCREEN_INTENT`), Unrestricted Battery, plus a **5-Second Test Alert** (never logged as medical history) and an **Alarms May Not Ring** banner if critical permissions are missing.
3. **Up Next Spotlight & Daily Actions:** Shows the next scheduled step on Today with large **Mark Done**, **Snooze 10m**, **Skip** (with quick skip reasons: *Already took it earlier*, *Not feeling well today*, *Ran out of medicine*, *Doctor advised to skip*, *Skip without a reason*), and **Read Aloud**.
4. **Three Flexible Trigger Modes:**
   - **At a Specific Time** (fixed clock time)
   - **Around a Daily Routine** (Before, At, or After Wake Up, Breakfast, Lunch, Dinner, Bedtime) + **"Just Happened?"** one-tap meal shifter on Today (with Undo)
   - **After Another Task** (step-by-step linked chains that start the next countdown only after Step 1 is marked Done; auto-pauses follow-ups on a skip and requires explicit safety warning confirmation for **Run Anyway**)
5. **Prescription-Safe Routine Templates:** Zero hardcoded drug names, doses, or medical intervals. Templates include *Morning & Follow-Up Chain*, *Twice-Daily Schedule*, *Meal-Anchored Check-In* (all require prescription confirmation), and *Daily Hydration Check-Ins* (non-medical).
6. **Full-Screen Spoken Alarms & Offline Reliability:** Wakes the lock screen, displays large **I've Done It**, **Snooze for 10 min**, and **Skip This Time** controls, and speaks aloud (with optional **Slow & Clear Voice** pace). Core alarms, local logs, reboot recovery (`RECEIVE_BOOT_COMPLETED`), and timezone recalculations work 100% offline. A quiet 2-hour patient heartbeat updates family sync status when online.
7. **Accessibility & Visual Comfort:** 3 themes (*Warm Light*, *Warm Night*, *High Contrast*), 3 text sizes (*Medium*, *Large*, *XL*) with single-line button wrapping protection, 48dp+ touch targets, and Pause Today's Reminders (auto-resumes tomorrow).
8. **Free Care Log & Doctor PDF:** 7-day, 30-day, and all-time history + on-device Doctor Visit PDF / text summary export — 100% free for everyone.

### Caregiver Mode
1. **Caregiver-First Setup Wizard:** 2-step setup to enter loved one's name, draft reminders from their prescription (with required prescription accuracy confirmation), and share a 72-hour `https://` link via WhatsApp, SMS, More Share Options, or 6-character code.
2. **Overview Dashboard & Multi-Parent Support:** Switch between connected loved ones (e.g., *Margaret* & *Arthur*). Shows **Last Synced** timestamp, live completion ring (`—` if unsynced/empty, never a misleading `100%`), one-tap **Call**, **Send Note**, and **Pause Today's Reminders** toggle.
3. **Proactive Alerts (Missed, Skipped & 6-Hour Offline):** Instant push notifications (with 15-minute background worker fallback) when a step is skipped (with skip reason) or missed, or when the parent's phone hasn't synced for 6+ hours (deduplicated once per outage).
4. **Remote Routines, Meal Anchors & Gentle Family Notes:** Remotely add, edit, toggle, or delete reminders, adjust shared Breakfast/Lunch/Dinner times, and send warm **Gentle Family Notes** that appear and speak aloud on the parent's Today screen.

## Pricing & Trial Transparency
- **Patients:** 100% Free Forever. Existing patient alarms **never stop** when a caregiver's trial ends.
- **Free Caregivers (Post-Trial, Without Upgrading):** Keep **View-Only Daily Status** (check today's schedule, Last Synced time, completed/missed items when opening the app), **One-Tap Calling**, and **Free Doctor PDF Exports**.
- **MemoCare Gold (Caregiver Subscription):** **30-day free trial**, then **$4.99 / month via Google Play** (covers all connected loved ones). Unlocks automatic missed/skipped-dose push alerts, proactive 6-hour offline-parent alerts, remote routine/meal edits, remote pause, Gentle Family Notes, and multi-loved-one Care Circles.
- **7-Day Dual Advance Notice:** Starting 7 days before the 30-day trial ends, MemoCare notifies both the Caregiver and the Patient before automatic alerts pause.

## Viral & Growth Hooks
1. **Caregiver-First WhatsApp/SMS Invite Link:** Tappable `https://` link with Google Play Install Referrer auto-fills the invite code on the parent's phone.
2. **Gentle Family Notes:** Warm one-line check-ins spoken aloud on the parent's Today screen turn daily reminders into family connection.
3. **Free Doctor Visit PDF:** Solves the universal pre-appointment scramble ("what did Mom take this month?") at zero cost.
4. **6-Hour Offline-Parent Heartbeat Alert:** Differentiates MemoCare from every standard alarm app that shows `100%` or "All good" when a parent's phone is off.
5. **Ethical "Patients Never Pay" Positioning:** Builds immediate trust in caregiver communities and family WhatsApp groups.
