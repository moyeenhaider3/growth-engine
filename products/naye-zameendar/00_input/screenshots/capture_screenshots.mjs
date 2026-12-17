#!/usr/bin/env node
/**
 * Naye Zameendar — Deterministic Playwright Screenshot Capture Runner
 *
 * Mounts real production UI components inside a temporary isolated Vite harness
 * (/app/applet/__capture_harness.html + /app/applet/src/__capture_harness.tsx),
 * captures all 43 screenshots declared in manifest.json using sanitized demo
 * fixtures (zero real PII, zero production Firestore writes), renders page 1 of
 * the actual jsPDF A4 Official 5-Map PDF via Ghostscript, and removes all
 * temporary harness files on exit.
 */

import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);

function loadPlaywright() {
  const candidates = [
    process.env.PLAYWRIGHT_PATH,
    '/tmp/pw-capture/node_modules/playwright',
    path.resolve(process.cwd(), 'node_modules/playwright'),
  ].filter(Boolean);

  for (const cand of candidates) {
    try {
      return require(cand);
    } catch {
      // try next candidate
    }
  }
  throw new Error(
    'Playwright not found. Install it in /tmp/pw-capture (`npm install playwright && npx playwright install chromium-headless-shell`).',
  );
}

const RUN_ID = Date.now();
const SCRIPT_DIR = path.dirname(new URL(import.meta.url).pathname);
const REPO_ROOT = path.resolve(SCRIPT_DIR, '../../../..');
const BASE_URL = process.env.CAPTURE_BASE_URL || 'http://127.0.0.1:3000';
const HARNESS_HTML_NAME = `__capture_harness_${RUN_ID}.html`;
const HARNESS_TSX_NAME = `__capture_harness_${RUN_ID}.tsx`;
const HARNESS_HTML = path.join(REPO_ROOT, HARNESS_HTML_NAME);
const HARNESS_TSX = path.join(REPO_ROOT, 'src', HARNESS_TSX_NAME);
const TMP_PDF_DIR = fs.mkdtempSync('/tmp/nz-pdf-cap-');

function writeHarnessFiles() {
  const html = `<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />
    <title>Naye Zameendar — Visual Reference</title>
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@1,600;1,700&family=IBM+Plex+Mono:wght@400;500;600&family=Playfair+Display:ital,wght@0,500;0,600;0,700;1,500&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet" />
  </head>
  <body class="bg-[#0B0D10] text-[#F6F2EA] antialiased">
    <div id="root"></div>
    <script type="module" src="/src/${HARNESS_TSX_NAME}"></script>
  </body>
</html>
`;

  const tsx = `import React, { useEffect, useState } from 'react';
import { createRoot } from 'react-dom/client';
import { Layers, Lock, Navigation, Smartphone, Download } from 'lucide-react';
import './index.css';
import {
  BRAND_IMAGES,
  DEFAULT_PUBLIC_CONFIG,
  INITIAL_COHORTS,
  INITIAL_PLANS,
  SAMPLE_REPORT_CITATIONS,
  SAMPLE_REPORT_COORDS,
  SAMPLE_REPORT_LAYER_EVIDENCE,
} from './data/seedData';
import type {
  AccessRequest,
  ActivityLog,
  Enquiry,
  PublicConfig,
  ResearchCacheEntry,
  SavedResearch,
  UserProfile,
} from './types';
import { ErrorBoundary, ToastBanner } from './components/ui/LuxuryPrimitives';
import { PublicLanding } from './components/public/PublicLanding';
import { MemberApp } from './components/member/MemberApp';
import { AiLandAdvisor } from './components/member/AiLandAdvisor';
import { AdminConsole } from './components/admin/AdminConsole';
import { MemberMap } from './components/member/MemberMap';
import { MobileBottomSheet } from './components/ui/MobilePrimitives';
import { downloadOfficialLandReportPdf } from './lib/officialPdf';

const DEMO_CONFIG: PublicConfig = {
  ...DEFAULT_PUBLIC_CONFIG,
  whatsappNumber: '+91 98000 11223',
  supportEmail: 'advisor-demo@example.invalid',
  officeLocations: 'New Delhi · Bengaluru, India',
  workingHours: 'Mon–Sat, 10:00 AM – 7:00 PM IST',
  responsePromise: 'Personal review call within 24–48 hours',
};

const DEMO_MEMBER: UserProfile = {
  uid: 'demo_member_01',
  email: 'member-demo@example.invalid',
  displayName: 'Aarav Kulkarni',
  role: 'member',
  planId: 'annual_founding',
  membershipStatus: 'active',
  cohortId: 'cohort_ka_south',
  startDate: '2026-10-01',
  endDate: '2027-09-30',
  savedZoneIds: [],
  creditsRemaining: 9,
  monthlyAllowance: 10,
  creditResetMonth: '2026-12',
  onboardingCompleted: true,
  preferences: {
    budgetRange: '₹40L – ₹1Cr',
    horizon: '3–5 Years',
    objective: 'Best value-for-money family land holding',
  },
};

const DEMO_ADMIN: UserProfile = {
  uid: 'demo_admin_01',
  email: 'advisor-demo@example.invalid',
  displayName: 'Advisory Desk Demo',
  role: 'admin',
  planId: 'annual_founding',
  membershipStatus: 'active',
  cohortId: 'cohort_ka_south',
  startDate: '2026-01-01',
  endDate: '2027-01-01',
  savedZoneIds: [],
  creditsRemaining: 10,
  monthlyAllowance: 10,
  creditResetMonth: '2026-12',
  onboardingCompleted: true,
};

const SAMPLE_MD = \`### 1. Best 2–3 Emerging Pockets Around Bengaluru North (Devanahalli)
- **Devanahalli–STRR Eastern Rim:** Benefits from active Satellite Town Ring Road freight movement and airport-linked aerospace employment campuses.
- **Chikkaballapur Approach Fringe:** Offers accessible entry pricing for 3–5 year holdings away from saturated inner-ring rates.

### 2. Roads, Transit & Upcoming Triggers (12–36 Months)
- Satellite Town Ring Road (NH-648) operational stretches and Airport Express connectivity expand daily commute reach.
- Aerospace SEZ & hardware park phase expansions drive steady workforce housing demand.

### 3. Flood Height, Water & Soil Notes
- Sits on elevated 905m Deccan plateau ground with natural drainage; avoid seasonal lake-bed buffer zones and verify borewell depth.

### 4. Where to Visit & Which 4 Govt Offices to Verify
- **Visit Landmark:** Devanahalli STRR Exit & BIAPPA Planning Boundary Junction
- **State Portal:** Karnataka Bhoomi & Kaveri 2.0 Online Services (.gov.in)\`;

const DEMO_SAVED_REPORTS: SavedResearch[] = [
  {
    id: 'res_demo_blr_north',
    uid: 'demo_member_01',
    title: 'Bengaluru North & Devanahalli Outer Belt — Complete 5-Map Land Report',
    state: 'Karnataka',
    budgetBand: '₹1Cr – ₹2.5Cr',
    horizon: '3–5 Years',
    goal: '3–5 Year Growth',
    landUse: 'Residential Plot',
    lat: SAMPLE_REPORT_COORDS.lat,
    lng: SAMPLE_REPORT_COORDS.lng,
    radiusKm: 2.5,
    summaryMarkdown: SAMPLE_MD,
    growthScore: 89,
    valueForMoneyScore: 84,
    riskLevel: 'Low Caution',
    confidence: 0.88,
    mapLinks: [
      { title: 'Devanahalli STRR Exit', uri: 'https://maps.google.com/?q=13.2473,77.7139' },
      { title: 'Aerospace SEZ Park', uri: 'https://maps.google.com/?q=13.1986,77.7066' },
    ],
    webLinks: [
      { title: 'Karnataka Bhoomi Portal', uri: 'https://landrecords.karnataka.gov.in/' },
      { title: 'Kaveri 2.0 Registration Portal', uri: 'https://kaveri.karnataka.gov.in/' },
    ],
  },
  {
    id: 'res_demo_indore_super',
    uid: 'demo_member_01',
    title: 'Indore Super Corridor & Ujjain Road Edge — Complete 5-Map Land Report',
    state: 'Indore, Madhya Pradesh',
    budgetBand: '₹40L – ₹1Cr',
    horizon: '3–5 Years',
    goal: 'Best Value for Money',
    landUse: 'Residential Plot',
    lat: 22.7196,
    lng: 75.8577,
    radiusKm: 2.5,
    summaryMarkdown:
      '### 1. Best Pockets Around Indore\\n- **Super Corridor Extension:** IT campus expansion and Indore Metro outer ring connectivity.\\n\\n### 2. Water & Approvals\\n- Verify TNCP sanction and MP Bhulekh Khasra records before paying any token.',
    growthScore: 86,
    valueForMoneyScore: 91,
    riskLevel: 'Low Caution',
    confidence: 0.85,
    mapLinks: [{ title: 'Indore Super Corridor Junction', uri: 'https://maps.google.com/?q=22.7196,75.8577' }],
    webLinks: [{ title: 'MP Bhulekh Portal', uri: 'https://mpbhulekh.gov.in/' }],
  },
];

const FOUR_DAYS_AGO = new Date(Date.now() - 72 * 3600 * 1000).toISOString();

const DEMO_REQUESTS: AccessRequest[] = [
  {
    id: 'req_demo_1',
    name: 'Aarav Kulkarni',
    phone: '+91 98000 11223',
    whatsappOk: true,
    email: 'member-demo@example.invalid',
    city: 'Pune',
    country: 'India',
    planInterest: 'annual_founding',
    budgetRange: '₹40L – ₹1Cr',
    timeline: '3–12 months',
    contactConsent: true,
    marketingConsent: false,
    consentVersion: 'DPDP-2026-v1',
    status: 'new',
    aiReadiness: 'High Priority',
    aiConfidence: 0.91,
    createdAt: FOUR_DAYS_AGO,
  },
  {
    id: 'req_demo_2',
    name: 'Meera Nair',
    phone: '+971 50 000 1122',
    whatsappOk: true,
    email: 'nri-demo@example.invalid',
    city: 'Dubai',
    country: 'United Arab Emirates',
    planInterest: 'private_concierge',
    budgetRange: '₹1Cr – ₹2.5Cr',
    timeline: 'Within 3 months',
    contactConsent: true,
    marketingConsent: true,
    consentVersion: 'DPDP-2026-v1',
    status: 'contacted',
    aiReadiness: 'High Priority',
    aiConfidence: 0.94,
    createdAt: new Date().toISOString(),
  },
  {
    id: 'req_demo_3',
    name: 'Rohan Deshmukh',
    phone: '+91 98000 22334',
    whatsappOk: true,
    email: 'rohan-demo@example.invalid',
    city: 'Indore',
    country: 'India',
    planInterest: 'credit_block_10',
    budgetRange: '₹40L – ₹1Cr',
    timeline: '3–12 months',
    contactConsent: true,
    marketingConsent: false,
    consentVersion: 'DPDP-2026-v1',
    status: 'qualified',
    aiReadiness: 'Standard Review',
    aiConfidence: 0.84,
    createdAt: new Date().toISOString(),
  },
  {
    id: 'req_demo_4',
    name: 'Kavita Iyer',
    phone: '+1 415 000 0199',
    whatsappOk: true,
    email: 'kavita-demo@example.invalid',
    city: 'San Jose',
    country: 'United States',
    planInterest: 'annual_founding',
    budgetRange: '₹1Cr – ₹2.5Cr',
    timeline: '1–2 years',
    contactConsent: true,
    marketingConsent: true,
    consentVersion: 'DPDP-2026-v1',
    status: 'account_created',
    aiReadiness: 'High Priority',
    aiConfidence: 0.89,
    createdAt: new Date().toISOString(),
  },
];

const DEMO_MEMBERS: UserProfile[] = [
  DEMO_MEMBER,
  {
    ...DEMO_MEMBER,
    uid: 'demo_member_02',
    email: 'nri-demo@example.invalid',
    displayName: 'Meera Nair',
    planId: 'private_concierge',
    creditsRemaining: 28,
    monthlyAllowance: 30,
  },
  {
    ...DEMO_MEMBER,
    uid: 'demo_member_03',
    email: 'starter-demo@example.invalid',
    displayName: 'Rohan Deshmukh',
    planId: 'credit_block_10',
    creditsRemaining: 6,
    monthlyAllowance: 0,
    membershipStatus: 'suspended',
  },
];

const DEMO_CACHE: ResearchCacheEntry[] = [
  {
    id: 'rep_1324_7772_res',
    locationQuery: 'Bengaluru North, Karnataka',
    title: 'Bengaluru North & Devanahalli Outer Belt — Complete 5-Map Land Report',
    summaryMarkdown: SAMPLE_MD,
    growthScore: 89,
    valueForMoneyScore: 84,
    entryBudgetBand: '₹1Cr – ₹2.5Cr',
    idealHorizon: '3–5 Years',
    riskLevel: 'Low Caution',
    confidence: 0.88,
    createdBy: 'demo_member_01',
    createdAt: '2026-12-10',
    mapLinks: DEMO_SAVED_REPORTS[0].mapLinks,
    webLinks: DEMO_SAVED_REPORTS[0].webLinks,
  },
  {
    id: 'rep_2272_7586_res',
    locationQuery: 'Indore, Madhya Pradesh',
    title: 'Indore Super Corridor & Ujjain Road Edge — Complete 5-Map Land Report',
    summaryMarkdown: DEMO_SAVED_REPORTS[1].summaryMarkdown,
    growthScore: 86,
    valueForMoneyScore: 91,
    entryBudgetBand: '₹40L – ₹1Cr',
    idealHorizon: '3–5 Years',
    riskLevel: 'Low Caution',
    confidence: 0.85,
    createdBy: 'demo_member_02',
    createdAt: '2026-12-12',
    mapLinks: DEMO_SAVED_REPORTS[1].mapLinks,
    webLinks: DEMO_SAVED_REPORTS[1].webLinks,
  },
];

const DEMO_ENQUIRIES: Enquiry[] = [
  {
    id: 'enq_demo_1',
    uid: 'demo_member_01',
    memberName: 'Aarav Kulkarni',
    memberEmail: 'member-demo@example.invalid',
    opportunityId: 'legal_ec_check',
    opportunityName: '30-Year EC Check: Bengaluru North',
    message: 'Requesting independent 30-year EC & Bhoomi record verification.',
    status: 'in_progress',
    adminNotes: 'Assigned to Bengaluru verification partner desk.',
  },
];

const DEMO_ACTIVITY: ActivityLog[] = [
  {
    id: 'act_demo_1',
    actorEmail: 'advisor-demo@example.invalid',
    action: 'Approved & Invited Member',
    targetType: 'memberInvite',
    targetLabel: 'Kavita Iyer (kavita-demo@example.invalid)',
    details: 'Plan: annual_founding, Regional Spots: Karnataka Belt.',
    createdAt: '2026-12-16',
  },
];

function CrashComponent(): React.ReactNode {
  throw new Error('Demo simulated render interruption in Member Workspace panel.');
}

function MemberMapPlateMock({ mode, label }: { mode: 'hybrid' | 'terrain'; label: string }) {
  const imgSrc = mode === 'terrain' ? BRAND_IMAGES.layer04Terrain : BRAND_IMAGES.layer01Satellite;
  return (
    <div className="min-h-screen bg-[#0B0D10] text-[#F6F2EA] p-6 flex items-center justify-center">
      <div className="w-full max-w-4xl h-[540px] relative rounded-2xl overflow-hidden border border-white/12 bg-[#0E1116] shadow-[0_18px_50px_rgba(0,0,0,0.5)]">
        <img src={imgSrc} alt={label} className="w-full h-full object-cover opacity-90" />
        <div className="absolute inset-0 bg-gradient-to-t from-[#0B0D10]/70 via-transparent to-transparent" />
        <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-[#0B0D10] text-[#F6F2EA] border border-[#C9A45C] text-xs font-medium shadow-lg">
          <span className="w-2 h-2 rounded-full bg-[#C9A45C]" />
          <span>You are here</span>
        </div>
        <div className="absolute top-3 right-3 z-10 flex items-center gap-1 p-1 rounded-xl bg-[#0B0D10]/90 backdrop-blur-xl border border-white/15 shadow-lg">
          {([
            ['hybrid', 'Satellite'],
            ['roadmap', 'Map'],
            ['terrain', 'Height'],
          ] as const).map(([m, text]) => (
            <button
              key={m}
              type="button"
              className={\`inline-flex items-center justify-center gap-1 min-h-[36px] px-3 py-1.5 rounded-lg text-xs font-medium \${
                mode === m ? 'bg-[#C9A45C] text-[#0B0D10] font-semibold' : 'text-[#D1D5DB]'
              }\`}
            >
              {m === 'hybrid' && <Layers className="w-3.5 h-3.5" />}
              {text}
            </button>
          ))}
        </div>
        <div className="absolute bottom-3 left-3 right-3 z-10 bg-[#0B0D10]/90 backdrop-blur-xl border border-white/15 rounded-xl px-3.5 py-2.5 shadow-lg flex items-start gap-2.5">
          <Lock className="w-4 h-4 text-[#C9A45C] shrink-0 mt-0.5" />
          <div className="text-xs text-[#D1D5DB] leading-snug">
            Viewing <strong className="text-[#F6F2EA]">{label}</strong> on live Google Maps. Exact
            rising pockets, visit landmarks, and local govt offices appear immediately once you
            unlock your Complete 5-Map Report.
          </div>
        </div>
      </div>
    </div>
  );
}

function HarnessRoot() {
  const params = new URLSearchParams(window.location.search);
  const view = params.get('view') || 'public';
  const [toast, setToast] = useState<{ type: 'success' | 'error'; message: string } | null>(
    params.get('toastError')
      ? { type: 'error', message: params.get('toastError') as string }
      : null,
  );
  const [pdfStatus, setPdfStatus] = useState<string>('idle');

  const handleGeneratePdf = () => {
    setPdfStatus('running');
    void downloadOfficialLandReportPdf({
      reportId: 'NZ-2026-DEMO01',
      title: DEMO_SAVED_REPORTS[0].title,
      state: 'Karnataka',
      locationQuery: 'Devanahalli, Bengaluru North',
      lat: SAMPLE_REPORT_COORDS.lat,
      lng: SAMPLE_REPORT_COORDS.lng,
      budgetBand: '₹1Cr – ₹2.5Cr',
      horizon: '3–5 Years',
      goal: '3–5 Year Growth',
      growthScore: 89,
      valueForMoneyScore: 84,
      riskLevel: 'Low Caution',
      confidence: 0.88,
      summaryMarkdown: SAMPLE_MD,
      mapLinks: DEMO_SAVED_REPORTS[0].mapLinks,
      webLinks: DEMO_SAVED_REPORTS[0].webLinks,
      citations: SAMPLE_REPORT_CITATIONS,
      layerEvidence: SAMPLE_REPORT_LAYER_EVIDENCE,
      beforeBaselineImageUrl: BRAND_IMAGES.sample2019Baseline,
      issuedToName: 'Aarav Kulkarni',
      issuedToEmail: 'member-demo@example.invalid',
      issuedDate: '17 Dec 2026',
    })
      .then((file) => setPdfStatus('done:' + file))
      .catch((err) => setPdfStatus('error:' + String(err)));
  };

  const noopAsync = async () => {};
  const noopSignIn = async () => 'demo-token';
  const noop = () => {};
  const handleToast = (type: 'success' | 'error', message: string) => setToast({ type, message });

  if (view === 'pdf_generate') {
    return (
      <div className="p-8 font-mono text-sm space-y-4" data-pdf-status={pdfStatus}>
        <button id="gen-pdf-btn" type="button" onClick={handleGeneratePdf} className="px-4 py-2 bg-[#C9A45C] text-[#0B0D10] rounded-lg">
          Generate PDF
        </button>
        <div>{pdfStatus}</div>
      </div>
    );
  }

  if (view === 'error_boundary') {
    return (
      <ErrorBoundary>
        <CrashComponent />
      </ErrorBoundary>
    );
  }

  if (view === 'map_live') {
    return (
      <div className="min-h-screen bg-[#0B0D10] p-6 flex items-center justify-center">
        <div className="w-full max-w-4xl h-[540px]">
          <MemberMap
            selectedLocationLabel="Indore, Madhya Pradesh"
            userLatLng={{ lat: 22.7196, lng: 75.8577 }}
            focusCenter={{ lat: 22.7196, lng: 75.8577, zoom: 11 }}
          />
        </div>
      </div>
    );
  }
  if (view === 'map_fallback') {
    return (
      <div className="min-h-screen bg-[#0B0D10] p-8 flex items-center justify-center">
        <div className="w-full max-w-2xl h-[460px]">
          <MemberMap selectedLocationLabel="Pune, Maharashtra" userLatLng={null} focusCenter={null} />
        </div>
      </div>
    );
  }

  if (view === 'pwa_sheet') {
    return (
      <div className="min-h-screen bg-[#0B0D10] text-[#F6F2EA] p-6">
        <MobileBottomSheet
          open={true}
          onClose={noop}
          title="Install Naye Zameendar"
          subtitle="Home-Screen Web App"
          desktopMode="modal"
          maxWidthClass="md:max-w-md"
          footer={
            <button
              type="button"
              className="w-full min-h-[48px] rounded-xl bg-[#C9A45C] text-[#0B0D10] text-sm font-semibold"
            >
              Got It
            </button>
          }
        >
          <div className="space-y-4 text-sm text-[#D1D5DB]">
            <p className="leading-relaxed">
              Install Naye Zameendar on your phone or desktop for instant launch, zero browser
              chrome, and native full-screen navigation.
            </p>
            <div className="p-4 rounded-xl bg-white/[0.04] border border-white/10 space-y-2 text-xs leading-relaxed">
              <p className="font-semibold text-[#F6F2EA] flex items-center gap-2">
                <Smartphone className="w-4 h-4 text-[#C9A45C]" />
                How to install in Chrome / Edge / Android:
              </p>
              <p>
                1. Tap the browser menu (⋮) or Safari Share icon, then choose{' '}
                <strong className="text-[#E0C17B]">&ldquo;Add to Home Screen&rdquo;</strong>.
              </p>
              <p>
                2. Launch full-screen directly from your home screen with offline report viewing.
              </p>
            </div>
          </div>
        </MobileBottomSheet>
      </div>
    );
  }

  if (view === 'public') {
    return (
      <div className="min-h-screen bg-[#0B0D10] text-[#F6F2EA]">
        <PublicLanding
          plans={INITIAL_PLANS}
          cohorts={INITIAL_COHORTS}
          publicConfig={DEMO_CONFIG}
          isAdmin={false}
          isSignedIn={false}
          onNavigateMember={noop}
          onNavigateAdmin={noop}
          onToast={handleToast}
        />
        <ToastBanner toast={toast} onClose={() => setToast(null)} />
      </div>
    );
  }

  if (view === 'member_gate_pending' || view === 'member_gate_paused') {
    const profileProp =
      view === 'member_gate_paused' ? { ...DEMO_MEMBER, membershipStatus: 'suspended' as const } : null;
    return (
      <MemberApp
        authReady={true}
        authEmail="member-demo@example.invalid"
        profile={profileProp}
        plans={INITIAL_PLANS}
        publicConfig={DEMO_CONFIG}
        enquiries={[]}
        savedResearch={[]}
        hasWorkspaceToken={false}
        onGoogleSignIn={noopSignIn}
        onSignOut={noopAsync}
        onGoPublic={noop}
        onGoAdmin={noop}
        onToast={handleToast}
      />
    );
  }

  if (view === 'advisor_demo') {
    return (
      <div className="min-h-screen bg-[#0B0D10] text-[#F6F2EA] flex flex-col">
        <header className="sticky top-0 z-30 bg-[#0B0D10]/90 backdrop-blur-xl border-b border-white/10">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between">
            <span className="font-editorial text-xl font-semibold text-[#F6F2EA]">
              <span className="font-naye italic text-[#C9A45C] text-2xl mr-1">Naye</span>Zameendar
            </span>
            <nav className="hidden md:flex items-center gap-6 text-sm font-medium text-[#9BA3AF]">
              <span>Find Land</span>
              <span className="py-2 border-b-2 border-[#C9A45C] text-[#F6F2EA]">AI Advisor</span>
              <span>My Reports (2)</span>
              <span>Google Workspace</span>
              <span>My Plan</span>
            </nav>
            <div className="px-3 py-1.5 rounded-xl border border-white/12 bg-white/[0.04] text-xs font-mono">
              9 Credits
            </div>
          </div>
        </header>
        <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 py-7">
          <AiLandAdvisor
            profile={DEMO_MEMBER}
            creditsRemaining={9}
            userLatLng={null}
            savedResearch={DEMO_SAVED_REPORTS}
            onConsumeCredit={async () => true}
            onRequestTopUp={noopAsync}
            onRequestLegalCheck={noopAsync}
            onToast={handleToast}
          />
        </main>
        <ToastBanner toast={toast} onClose={() => setToast(null)} />
      </div>
    );
  }

  if (view === 'member') {
    const tour = params.get('tour') === '1';
    const zeroCredits = params.get('zeroCredits') === '1';
    const emptyReports = params.get('emptyReports') === '1';
    const profileState: UserProfile = {
      ...DEMO_MEMBER,
      onboardingCompleted: !tour,
      creditsRemaining: zeroCredits ? 0 : DEMO_MEMBER.creditsRemaining,
    };
    return (
      <>
        <MemberApp
          authReady={true}
          authEmail={profileState.email}
          profile={profileState}
          plans={INITIAL_PLANS}
          publicConfig={DEMO_CONFIG}
          enquiries={DEMO_ENQUIRIES}
          savedResearch={emptyReports ? [] : DEMO_SAVED_REPORTS}
          hasWorkspaceToken={true}
          onGoogleSignIn={noopSignIn}
          onSignOut={noopAsync}
          onGoPublic={noop}
          onGoAdmin={noop}
          onToast={handleToast}
        />
        <ToastBanner toast={toast} onClose={() => setToast(null)} />
      </>
    );
  }

  if (view === 'admin') {
    return (
      <>
        <AdminConsole
          adminProfile={DEMO_ADMIN}
          publicConfig={DEMO_CONFIG}
          plans={INITIAL_PLANS}
          cohorts={INITIAL_COHORTS}
          requests={DEMO_REQUESTS}
          members={DEMO_MEMBERS}
          researchCache={DEMO_CACHE}
          enquiries={DEMO_ENQUIRIES}
          activityLogs={DEMO_ACTIVITY}
          hasWorkspaceToken={true}
          onConnectWorkspace={noopSignIn}
          onGoMember={noop}
          onGoPublic={noop}
          onSignOut={noopAsync}
          onToast={handleToast}
        />
        <ToastBanner toast={toast} onClose={() => setToast(null)} />
      </>
    );
  }

  return <div>Unknown view</div>;
}

createRoot(document.getElementById('root')!).render(<HarnessRoot />);
`;

  fs.writeFileSync(HARNESS_HTML, html, 'utf8');
  fs.writeFileSync(HARNESS_TSX, tsx, 'utf8');
}

function removeHarnessFiles() {
  for (const f of [HARNESS_HTML, HARNESS_TSX]) {
    try {
      if (fs.existsSync(f)) fs.unlinkSync(f);
    } catch {
      // ignore
    }
  }
  for (const [dir, prefix] of [
    [REPO_ROOT, '__capture_harness'],
    [path.join(REPO_ROOT, 'src'), '__capture_harness'],
  ]) {
    try {
      for (const entry of fs.readdirSync(dir)) {
        if (entry.startsWith(prefix)) {
          fs.unlinkSync(path.join(dir, entry));
        }
      }
    } catch {
      // ignore
    }
  }
  try {
    fs.rmSync(TMP_PDF_DIR, { recursive: true, force: true });
  } catch {
    // ignore
  }
}

async function setupRoutes(page, opts = {}) {
  // Abort Google Firestore WebChannel calls cleanly so zero production DB reads/writes occur
  await page.route(/firestore\.googleapis\.com/, async (route) => {
    await route.abort();
  });

  if (opts.stripMapsKey) {
    await page.route(/\/src\/components\/member\/MemberMap\.tsx/, async (route) => {
      const resp = await route.fetch();
      let js = await resp.text();
      js = js.replace(/const apiKey = import\.meta\.env\.VITE_GOOGLE_MAPS_API_KEY;/, 'const apiKey = "";');
      await route.fulfill({
        status: resp.status(),
        headers: { ...resp.headers(), 'content-type': 'application/javascript; charset=utf-8' },
        body: js,
      });
    });
  }

  if (opts.bypassFirestoreCache) {
    await page.route(/\/src\/(lib\/geoCache\.ts|components\/member\/AiLandAdvisor\.tsx)/, async (route) => {
      const resp = await route.fetch();
      let js = await resp.text();
      js = js.replace(
        /import\s*\{[^}]*\}\s*from\s*("[^"]*firebase_firestore[^"]*");/,
        'import { doc, serverTimestamp } from $1;\nconst getDoc = async () => { throw new Error("harness-bypass"); };\nconst setDoc = async () => {};',
      );
      await route.fulfill({
        status: resp.status(),
        headers: { ...resp.headers(), 'content-type': 'application/javascript; charset=utf-8' },
        body: js,
      });
    });
  }

  // Stub backend AI & Geo endpoints deterministically
  await page.route('**/api/geo/resolve', async (route) => {
    await route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({
        lat: 22.7196,
        lng: 75.8577,
        geoCellId: 'geo_2272_7586',
        formattedAddress: 'Indore Super Corridor, Madhya Pradesh, India',
        source: 'demo-fixture',
        radiusKm: 2.5,
      }),
    });
  });

  await page.route('**/api/maps/layer-snapshots', async (route) => {
    await route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({
        liveMapsAvailable: false,
        center: { lat: 13.2473, lng: 77.7139 },
        resolvedAddress: 'Devanahalli, Bengaluru North, Karnataka',
        snapshots: {},
        attribution: 'Cartographic Reference Plates — Naye Zameendar',
      }),
    });
  });

  await page.route('**/api/ai/transcribe', async (route) => {
    await route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({
        text: 'Looking for residential plots around Indore or Coimbatore under 80 lakhs for a 5 year hold',
      }),
    });
  });

  await page.route('**/api/ai/concierge', async (route) => {
    await route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({
        reply:
          'Indore Super Corridor and Coimbatore outskirts both offer strong value-for-money under ₹80 Lakhs. I have locked your brief—tap Unlock 5-Map Report whenever you are ready to spend 1 credit.',
        stateOrArea: 'Indore, Madhya Pradesh',
        budgetBand: '₹40L – ₹1Cr',
        horizon: '3–5 Years',
        goal: 'Best Value for Money',
        riskComfort: 'Low flood risk & clear approvals',
        readyToResearch: true,
        suggestedQuickReplies: [
          'Focus on Super Corridor & Ujjain Road',
          'Compare with Coimbatore outskirts',
        ],
      }),
    });
  });

  await page.route('**/api/ai/research', async (route) => {
    if (opts.researchError) {
      await route.fulfill({
        status: 503,
        contentType: 'application/json',
        body: JSON.stringify({
          error: 'Live research servers are temporarily busy. Your credit was NOT spent—please retry in a moment.',
        }),
      });
      return;
    }
    if (opts.researchDelayMs) {
      await new Promise((r) => setTimeout(r, opts.researchDelayMs));
    }
    await route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({
        title: 'Indore, Madhya Pradesh — Complete 5-Map Land Report',
        summaryMarkdown:
          '### 1. Best 2–3 Emerging Pockets\n- **Super Corridor Extension (~2.5 km Pocket):** Active IT & Metro Phase development with clear arterial access.\n\n### 2. Water Safety & State Records\n- Elevated Malwa plateau drainage; verify MP Bhulekh & TNCP sanction before advance payment.',
        groundSummary: 'Grounded Indore Super Corridor summary.',
        webLinks: [{ title: 'MP Bhulekh Portal', uri: 'https://mpbhulekh.gov.in/' }],
        mapLinks: [{ title: 'Super Corridor Exit', uri: 'https://maps.google.com/?q=22.7196,75.8577' }],
        generatedAt: '2026-12-17T03:00:00.000Z',
      }),
    });
  });

  await page.route('**/api/ai/score', async (route) => {
    await route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({
        growthScore: 87,
        valueForMoneyScore: 91,
        riskLevel: 'Low Caution',
        confidence: 0.89,
        matchProbability: 0.9,
      }),
    });
  });

  await page.route('**/api/ai/briefing', async (route) => {
    // Minimal 1-second silent WAV base64 so AudioBriefingButton enters genuine "playing" state cleanly
    const wavHeader = Buffer.alloc(44);
    wavHeader.write('RIFF', 0);
    wavHeader.writeUInt32LE(36 + 16000, 4);
    wavHeader.write('WAVE', 8);
    wavHeader.write('fmt ', 12);
    wavHeader.writeUInt32LE(16, 16);
    wavHeader.writeUInt16LE(1, 20);
    wavHeader.writeUInt16LE(1, 22);
    wavHeader.writeUInt32LE(8000, 24);
    wavHeader.writeUInt32LE(16000, 28);
    wavHeader.writeUInt16LE(2, 32);
    wavHeader.writeUInt16LE(16, 34);
    wavHeader.write('data', 36);
    wavHeader.writeUInt32LE(16000, 40);
    const wavBuf = Buffer.concat([wavHeader, Buffer.alloc(16000)]);
    await route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({
        audioBase64: wavBuf.toString('base64'),
        mimeType: 'audio/wav',
      }),
    });
  });
}

async function openHarness(browser, query, opts = {}) {
  const viewport = opts.viewport || { width: 1440, height: 900 };
  const deviceScaleFactor = opts.deviceScaleFactor || 1;
  const context = await browser.newContext({
    viewport,
    deviceScaleFactor,
    acceptDownloads: true,
    permissions: opts.permissions || [],
    geolocation: opts.geolocation,
    colorScheme: 'dark',
  });
  const page = await context.newPage();
  await setupRoutes(page, opts);

  if (opts.offline) {
    // Load first then toggle offline
    await page.goto(`${BASE_URL}/${HARNESS_HTML_NAME}?${query}`, { waitUntil: 'domcontentloaded' });
    await page.waitForTimeout(800);
    await context.setOffline(true);
    await page.evaluate(() => window.dispatchEvent(new Event('offline')));
    await page.waitForTimeout(300);
    return { context, page };
  }

  if (opts.forcedColors) {
    await page.emulateMedia({ forcedColors: 'active' });
  }

  await page.goto(`${BASE_URL}/${HARNESS_HTML_NAME}?${query}`, { waitUntil: 'domcontentloaded' });
  await page.waitForTimeout(1100);

  if (opts.rootFontPx) {
    await page.evaluate((px) => {
      document.documentElement.style.fontSize = `${px}px`;
    }, opts.rootFontPx);
    await page.waitForTimeout(350);
  }

  return { context, page };
}

async function snap(page, relPath) {
  const outPath = path.join(SCRIPT_DIR, relPath);
  fs.mkdirSync(path.dirname(outPath), { recursive: true });
  await page.screenshot({ path: outPath, type: 'png' });
  console.log(`Captured: ${relPath}`);
}

async function main() {
  const { chromium } = loadPlaywright();
  writeHarnessFiles();
  const browser = await chromium.launch({
    headless: true,
    args: ['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu', '--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream'],
  });

  try {
    // =========================================================================
    // DOMAIN 01: PUBLIC LANDING & INSTALL (8 shots)
    // =========================================================================
    {
      // 01_01 (Play Store hero_1 -> 1080x1920 mobile portrait)
      const { context, page } = await openHarness(browser, 'view=public', {
        viewport: { width: 390, height: 693 },
        deviceScaleFactor: 2.77, // ~1080x1920
      });
      await snap(page, '01_public_landing_and_install/01_hero_atlas__pin_selected__dark_md.png');
      await context.close();
    }

    {
      // 01_02 (Play Store phone_2 -> Satellite slider)
      const { context, page } = await openHarness(browser, 'view=public', {
        viewport: { width: 390, height: 693 },
        deviceScaleFactor: 2.77,
      });
      await page.locator('#how-it-works').scrollIntoViewIfNeeded();
      await page.waitForTimeout(500);
      await snap(page, '01_public_landing_and_install/02_satellite_slider__2019_vs_2026_split__dark_md.png');
      await context.close();
    }

    {
      // 01_03, 01_04, 01_05, 01_06, 01_07 (Desktop 1440x900)
      const { context, page } = await openHarness(browser, 'view=public', {
        viewport: { width: 1440, height: 900 },
      });

      // 01_03 Five Map Stack Layer 04
      const stackBtn = page.getByRole('button', { name: /04.*Ground Height|04.*Flood/i }).first();
      await stackBtn.scrollIntoViewIfNeeded();
      await stackBtn.click();
      await page.waitForTimeout(400);
      await snap(page, '01_public_landing_and_install/03_five_map_stack__layer_04_terrain__dark_md.png');

      // 01_04 Top Areas Atlas filtered under 1Cr
      await page.locator('#preview-deals').scrollIntoViewIfNeeded();
      await page.waitForTimeout(300);
      await page.locator('select[aria-label="Preview entry budget band"]').selectOption('₹40L – ₹1Cr');
      await page.waitForTimeout(350);
      await snap(page, '01_public_landing_and_install/04_top_areas_atlas__filtered_under_1cr__dark_md.png');

      // 01_05 Sample Report & Calculator
      await page.locator('#vault-preview').scrollIntoViewIfNeeded();
      await page.waitForTimeout(400);
      await snap(page, '01_public_landing_and_install/05_sample_report_and_calculator__bengaluru_north__dark_md.png');

      // 01_06 Request Access validation error
      await page.locator('#request-access').scrollIntoViewIfNeeded();
      await page.fill('#req-name', 'Aarav Kulkarni');
      await page.fill('#req-email', 'member-demo@example.invalid');
      await page.fill('#req-city', 'Pune');
      await page.getByRole('button', { name: 'Submit Private Access Request' }).click();
      await page.waitForTimeout(350);
      await snap(page, '01_public_landing_and_install/06_request_access_form__validation_error__dark_md.png');

      // 01_07 Request Access confirmed
      await page.fill('#req-phone', '+91 98000 11223');
      await page.locator('#request-access input[type="checkbox"]').nth(1).check();
      await page.getByRole('button', { name: 'Submit Private Access Request' }).click();
      await page.waitForTimeout(700);
      await snap(page, '01_public_landing_and_install/07_request_access_form__dpdp_confirmed__dark_md.png');

      await context.close();
    }

    {
      // 01_08 PWA Install Guided Sheet on Mobile
      const { context, page } = await openHarness(browser, 'view=pwa_sheet', {
        viewport: { width: 390, height: 844 },
        deviceScaleFactor: 2.77,
      });
      await snap(page, '01_public_landing_and_install/08_pwa_install_sheet__ios_android_steps__dark_md.png');
      await context.close();
    }

    // =========================================================================
    // DOMAIN 02: AUTH & INVITE ONBOARDING (4 shots)
    // =========================================================================
    {
      const { context, page } = await openHarness(browser, 'view=member_gate_pending');
      await snap(page, '02_auth_and_invite_onboarding/01_invite_access_gate__pending_approval__dark_md.png');
      await context.close();
    }
    {
      const { context, page } = await openHarness(browser, 'view=member_gate_paused');
      await snap(page, '02_auth_and_invite_onboarding/02_invite_access_gate__membership_paused__dark_md.png');
      await context.close();
    }
    {
      const { context, page } = await openHarness(browser, 'view=member&tour=1', {
        viewport: { width: 390, height: 844 },
        deviceScaleFactor: 2.77,
      });
      await snap(page, '02_auth_and_invite_onboarding/03_welcome_tour_sheet__step1_of_3__dark_md.png');
      await context.close();
    }
    {
      const { context, page } = await openHarness(browser, 'view=member', {
        viewport: { width: 390, height: 844 },
        deviceScaleFactor: 2.77,
        offline: true,
      });
      await snap(page, '02_auth_and_invite_onboarding/04_offline_banner__network_disconnected__dark_md.png');
      await context.close();
    }

    // =========================================================================
    // DOMAIN 03: MEMBER DISCOVER & MAPS (7 shots)
    // =========================================================================
    {
      // 03_01 Mobile Phone Step 1
      const { context, page } = await openHarness(browser, 'view=member', {
        viewport: { width: 390, height: 693 },
        deviceScaleFactor: 2.77,
      });
      await snap(page, '03_member_discover_and_maps/01_find_land_wizard__step1_place_and_gps__dark_md.png');
      await context.close();
    }
    {
      const { context, page } = await openHarness(browser, 'view=map_live');
      await page.waitForTimeout(2200);
      await snap(page, '03_member_discover_and_maps/02_member_map__satellite_hybrid_active__dark_md.png');
      await page.getByRole('button', { name: 'Height', exact: true }).click();
      await page.waitForTimeout(1800);
      await snap(page, '03_member_discover_and_maps/03_member_map__height_terrain_view__dark_md.png');
      await context.close();
    }
    {
      const { context, page } = await openHarness(browser, 'view=map_fallback', {
        stripMapsKey: true,
      });
      await snap(page, '03_member_discover_and_maps/04_member_map__missing_api_key_fallback__dark_md.png');
      await context.close();
    }
    {
      // 03_05, 03_06, 03_07 Step 2 & Step 3 flows
      const { context, page } = await openHarness(browser, 'view=member');
      await page.getByRole('button', { name: 'Indore', exact: true }).click();
      await page.getByRole('button', { name: /Next: Budget/i }).click();
      await page.waitForTimeout(300);
      await page.getByPlaceholder(/Flood drain|Dwarka/i).fill('Super Corridor metro + Ujjain Rd drain check');
      await page.waitForTimeout(200);
      await snap(page, '03_member_discover_and_maps/05_find_land_wizard__step2_budget_and_2km_focus__dark_md.png');

      await page.getByRole('button', { name: /Next: Preview Report/i }).click();
      await page.waitForTimeout(350);
      await snap(page, '03_member_discover_and_maps/06_find_land_wizard__step3_cached_free_open__dark_md.png');

      await page.getByRole('button', { name: /Unlock Report · 1 Credit/i }).click();
      await page.waitForTimeout(350);
      await snap(page, '03_member_discover_and_maps/07_confirm_credit_sheet__explicit_1_credit_prompt__dark_md.png');
      await context.close();
    }

    // =========================================================================
    // DOMAIN 04: AI ADVISOR & VOICE (5 shots)
    // =========================================================================
    {
      // 04_01 Mobile Play Store phone_4
      const { context, page } = await openHarness(browser, 'view=member', {
        viewport: { width: 390, height: 693 },
        deviceScaleFactor: 2.77,
      });
      await page.getByRole('button', { name: /Advisor/i }).last().click();
      await page.waitForTimeout(400);
      await snap(page, '04_ai_advisor_and_voice/01_ai_advisor_chat__free_welcome_quick_replies__dark_md.png');
      await context.close();
    }
    {
      // 04_02 Voice Recording, 04_03 Loading, 04_04 Result + Audio
      const { context, page } = await openHarness(browser, 'view=advisor_demo', {
        permissions: ['microphone'],
        researchDelayMs: 1800,
        bypassFirestoreCache: true,
      });
      await page.waitForTimeout(350);
      // Click compact Dictate button to enter live recording pulse state
      await page.locator('button[title="Dictate by voice"]').click();
      await page.waitForTimeout(450);
      await snap(page, '04_ai_advisor_and_voice/02_ai_advisor_chat__voice_dictation_recording__dark_md.png');
      await page.locator('button[title="Stop recording"]').click();
      await page.waitForTimeout(350);

      // Chat once to unlock research button
      await page.getByRole('button', { name: /Indore, Coimbatore/i }).click();
      await page.waitForTimeout(450);
      await page.getByRole('button', { name: /Unlock Report · 1 Credit/i }).click();
      await page.waitForTimeout(300);
      await page.getByRole('button', { name: /Yes, Use 1 Credit/i }).click();
      await page.waitForTimeout(550);
      await snap(page, '04_ai_advisor_and_voice/03_ai_advisor_chat__building_5map_report_loading__dark_md.png');

      await page.waitForSelector('text=Listen to Audio Briefing', { timeout: 30000 });
      await page.getByRole('button', { name: /Listen to Audio Briefing/i }).click();
      await page.waitForTimeout(400);
      await snap(page, '04_ai_advisor_and_voice/04_ai_advisor_report__hyperlocal_result_audio_playing__dark_md.png');
      await context.close();
    }
    {
      // 04_05 Transient Error Toast
      const { context, page } = await openHarness(browser, 'view=advisor_demo', {
        researchError: true,
        bypassFirestoreCache: true,
      });
      await page.waitForTimeout(300);
      await page.getByRole('button', { name: /Indore, Coimbatore/i }).click();
      await page.waitForTimeout(400);
      await page.getByRole('button', { name: /Unlock Report · 1 Credit/i }).click();
      await page.waitForTimeout(250);
      await page.getByRole('button', { name: /Yes, Use 1 Credit/i }).click();
      await page.waitForSelector('text=Your credit was NOT spent', { timeout: 15000 });
      await page.waitForTimeout(300);
      await snap(page, '04_ai_advisor_and_voice/05_ai_advisor_chat__transient_error_banner__dark_md.png');
      await context.close();
    }

    // =========================================================================
    // DOMAIN 05: REPORTS, OFFICIAL PDF & WORKSPACE (7 shots)
    // =========================================================================
    {
      // 05_01 Empty Reports State
      const { context, page } = await openHarness(browser, 'view=member&emptyReports=1');
      await page.getByRole('button', { name: /My Reports/i }).click();
      await page.waitForTimeout(350);
      await snap(page, '05_reports_pdf_and_workspace/01_my_reports_library__empty_state__dark_md.png');
      await context.close();
    }
    {
      // 05_02 Populated Library, 05_04 State Portal & EC Check, 05_06 Print Media, 05_07 Workspace Hub
      const { context, page } = await openHarness(browser, 'view=member');
      await page.getByRole('button', { name: /My Reports/i }).click();
      await page.waitForTimeout(350);
      await snap(page, '05_reports_pdf_and_workspace/02_my_reports_library__saved_cards_grid__dark_md.png');

      // Open Report Drawer
      await page.getByRole('button', { name: 'Open Report' }).first().click();
      await page.waitForTimeout(450);

      // Scroll inside drawer to State Portal card for 05_04
      await page.getByRole('button', { name: /Request ₹4,999 EC Check/i }).scrollIntoViewIfNeeded();
      await page.waitForTimeout(250);
      await snap(page, '05_reports_pdf_and_workspace/04_state_portal_and_legal_card__ec_check_confirm__dark_md.png');

      // 05_06 Print Media Preview
      await page.emulateMedia({ media: 'print' });
      await page.waitForTimeout(350);
      await snap(page, '05_reports_pdf_and_workspace/06_print_report_view__media_print_layout__light_md.png');
      await page.emulateMedia({ media: 'screen' });
      await page.locator('button[aria-label="Close panel"]').click();
      await page.waitForTimeout(350);

      // 05_07 Google Workspace Hub + Confirm Modal
      await page.getByRole('button', { name: 'Google Workspace' }).click();
      await page.waitForTimeout(350);
      await page.getByRole('button', { name: 'Google Sheets' }).click();
      await page.waitForTimeout(250);
      await page.getByRole('button', { name: 'Create Google Sheet' }).click();
      await page.waitForTimeout(350);
      await snap(page, '05_reports_pdf_and_workspace/07_google_workspace_hub__docs_sheets_gmail_confirm__dark_md.png');
      await context.close();
    }
    {
      // 05_03 Mobile Unlocked Report Sheet (Play Store phone_5)
      const { context, page } = await openHarness(browser, 'view=member', {
        viewport: { width: 390, height: 844 },
        deviceScaleFactor: 2.77,
      });
      await page.getByRole('button', { name: /Reports/i }).last().click();
      await page.waitForTimeout(300);
      await page.getByRole('button', { name: 'Open Report' }).first().click();
      await page.waitForTimeout(450);
      await snap(page, '05_reports_pdf_and_workspace/03_unlocked_report_sheet__5map_scores_and_checklist__dark_md.png');
      await context.close();
    }
    {
      // 05_05 Official 5-Map A4 PDF Page 1 via real jsPDF + Ghostscript rasterization (1240x1754)
      const { context, page } = await openHarness(browser, 'view=pdf_generate');
      const [download] = await Promise.all([
        page.waitForEvent('download', { timeout: 25000 }),
        page.locator('#gen-pdf-btn').click(),
      ]);
      await page.waitForSelector('[data-pdf-status^="done:"]', { timeout: 25000 });
      const pdfFile = path.join(TMP_PDF_DIR, 'official.pdf');
      await download.saveAs(pdfFile);
      const fontmapContent = [
        '/Times-Roman (/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf) ;',
        '/Times-Bold (/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf) ;',
        '/Times-Italic (/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf) ;',
        '/Times-BoldItalic (/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf) ;',
        '/NimbusRoman-Regular (/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf) ;',
        '/NimbusRoman-Bold (/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf) ;',
        '/NimbusRoman-Italic (/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf) ;',
        '/NimbusRoman-BoldItalic (/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf) ;',
        '/Helvetica (/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf) ;',
        '/Helvetica-Bold (/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf) ;',
        '/Helvetica-Oblique (/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf) ;',
        '/Helvetica-BoldOblique (/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf) ;',
        '/NimbusSans-Regular (/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf) ;',
        '/NimbusSans-Bold (/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf) ;',
        '/Courier (/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf) ;',
        '/Courier-Bold (/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf) ;',
        '/NimbusMonoPS-Regular (/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf) ;',
        '/NimbusMonoPS-Bold (/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf) ;',
      ].join('\n');
      fs.writeFileSync(path.join(TMP_PDF_DIR, 'Fontmap'), fontmapContent, 'utf8');
      const outPng = path.join(
        SCRIPT_DIR,
        '05_reports_pdf_and_workspace/05_official_5map_pdf__a4_page1_seal_and_layers__light_md.png',
      );
      execFileSync('gs', [
        `-I${TMP_PDF_DIR}`,
        '-dNOPAUSE',
        '-dBATCH',
        '-sDEVICE=png16m',
        '-r150',
        '-dFirstPage=1',
        '-dLastPage=1',
        `-sOutputFile=${outPng}`,
        pdfFile,
      ]);
      console.log('Captured: 05_reports_pdf_and_workspace/05_official_5map_pdf__a4_page1_seal_and_layers__light_md.png');
      await context.close();
    }

    // =========================================================================
    // DOMAIN 06: ADMIN OPERATIONS & GROWTH (6 shots)
    // =========================================================================
    {
      // 06_01 Tablet 1920x1200 Kanban Requests
      const { context, page } = await openHarness(browser, 'view=admin', {
        viewport: { width: 1280, height: 800 },
        deviceScaleFactor: 1.5, // 1920x1200
      });
      await snap(page, '06_admin_operations_and_growth/01_admin_requests__kanban_and_overdue_48h__dark_md.png');
      await context.close();
    }
    {
      // 06_02..06_06 Desktop 1440x900
      const { context, page } = await openHarness(browser, 'view=admin');
      // 06_02 Open applicant drawer -> Approve & Create Member Invite modal
      await page.getByText('Aarav Kulkarni').first().click();
      await page.waitForTimeout(350);
      await page.getByRole('button', { name: /Approve & Create Member/i }).click();
      await page.waitForTimeout(350);
      await snap(page, '06_admin_operations_and_growth/02_admin_request_sheet__approve_member_invite__dark_md.png');
      await page.getByRole('button', { name: 'Cancel' }).click();
      await page.waitForTimeout(250);
      await page.keyboard.press('Escape');
      await page.waitForTimeout(250);

      // 06_03 Members CRM
      await page.getByRole('button', { name: /Members/i }).first().click();
      await page.waitForTimeout(350);
      await snap(page, '06_admin_operations_and_growth/03_admin_members__crm_wallet_and_credit_adjust__dark_md.png');

      // 06_04 90-Day Growth Playbook
      await page.getByRole('button', { name: /Growth & Sales/i }).first().click();
      await page.waitForTimeout(400);
      await snap(page, '06_admin_operations_and_growth/04_admin_growth_playbook__90day_command_center__dark_md.png');

      // 06_05 Stored AI Reports Vault + Slide-over preview
      await page.getByRole('button', { name: /AI Research Vault/i }).first().click();
      await page.waitForTimeout(350);
      await page.getByRole('button', { name: /Preview Report/i }).first().click();
      await page.waitForTimeout(400);
      await snap(page, '06_admin_operations_and_growth/05_admin_research_vault__stored_ai_reports__dark_md.png');
      await page.keyboard.press('Escape');
      await page.waitForTimeout(250);

      // 06_06 Desk Settings
      await page.getByRole('button', { name: /Go-Live Desk/i }).first().click();
      await page.waitForTimeout(350);
      await snap(page, '06_admin_operations_and_growth/06_admin_desk_settings__whatsapp_hours_config__dark_md.png');
      await context.close();
    }

    // =========================================================================
    // DOMAIN 07: PLANS, ERRORS & RESPONSIVE / ACCESSIBILITY (6 shots)
    // =========================================================================
    {
      // 07_01 Member Account / Plan Tab
      const { context, page } = await openHarness(browser, 'view=member');
      await page.getByRole('button', { name: 'My Plan' }).click();
      await page.waitForTimeout(350);
      await snap(page, '07_plans_errors_and_responsive/01_member_account_tab__plan_wallet_and_prefs__dark_md.png');
      await context.close();
    }
    {
      // 07_02 Zero-Credit Top-Up Sheet
      const { context, page } = await openHarness(browser, 'view=member&zeroCredits=1', {
        viewport: { width: 390, height: 844 },
        deviceScaleFactor: 2.77,
      });
      await page.locator('header button[title*="credit wallet"]').click();
      await page.waitForTimeout(350);
      await snap(page, '07_plans_errors_and_responsive/02_credit_wallet_sheet__zero_credits_topup__dark_md.png');
      await context.close();
    }
    {
      // 07_03 ErrorBoundary Fallback
      const { context, page } = await openHarness(browser, 'view=error_boundary');
      await snap(page, '07_plans_errors_and_responsive/03_error_boundary__unexpected_runtime_fallback__dark_md.png');
      await context.close();
    }
    {
      // 07_04 Mobile Portrait 1080x2400 with lg text scaling
      const { context, page } = await openHarness(browser, 'view=member', {
        viewport: { width: 360, height: 800 },
        deviceScaleFactor: 3, // 1080x2400
        rootFontPx: 19,
      });
      await snap(page, '07_plans_errors_and_responsive/04_member_discover__mobile_portrait_bottom_nav__dark_lg.png');
      await context.close();
    }
    {
      // 07_05 Public Landing Pricing & FAQ at xl text scaling
      const { context, page } = await openHarness(browser, 'view=public', {
        viewport: { width: 1440, height: 900 },
        rootFontPx: 22,
      });
      await page.locator('#plans').scrollIntoViewIfNeeded();
      await page.waitForTimeout(400);
      await snap(page, '07_plans_errors_and_responsive/05_public_landing__large_text_accessibility__dark_xl.png');
      await context.close();
    }
    {
      // 07_06 High-Contrast forcedColors emulation
      const { context, page } = await openHarness(browser, 'view=member', {
        viewport: { width: 1440, height: 900 },
        forcedColors: true,
      });
      await snap(page, '07_plans_errors_and_responsive/06_member_discover__high_contrast_planned_ref__hc_md.png');
      await context.close();
    }
  } finally {
    await browser.close();
    removeHarnessFiles();
  }
}

main().catch((err) => {
  removeHarnessFiles();
  console.error(err);
  process.exit(1);
});
