#!/usr/bin/env bash
# ==============================================================================
# Naye Zameendar — Deterministic Screenshot Runner, Manifest Validator & Guide
# ==============================================================================
# Modes:
#   1. --capture         : Run capture_screenshots.mjs (out-of-repo Playwright
#                          in /tmp/pw-capture + Ghostscript for Official PDF
#                          page 1) and verify all 43 generated PNGs on disk.
#   2. --manifest-only   : Validate manifest.json schema, filename convention,
#                          unique IDs, relative paths, and copy hygiene.
#   3. --verify          : Strictly check that every declared PNG in manifest.json
#                          exists, is > 0 bytes, and starts with PNG magic bytes.
#   4. --checklist       : Print a deterministic manual/device capture checklist.
#   5. --sync-from-files : Scan domain folders for *.png files, verify non-empty
#                          PNG headers, and refresh manifest.json cleanly while
#                          preserving existing rich metadata entries.
#
# Safe to rerun anytime. Uses zero real user data or credentials.
# ==============================================================================

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MANIFEST_FILE="${SCRIPT_DIR}/manifest.json"
TMP_DIR="$(mktemp -d "${TMPDIR:-/tmp}/nz-screenshots.XXXXXX")"

cleanup() {
  rm -rf "${TMP_DIR}"
}
trap cleanup EXIT

MODE="${1:---manifest-only}"

usage() {
  cat <<'EOF'
Usage: capture_screenshots.sh [--capture | --manifest-only | --verify | --checklist | --sync-from-files | --help]

Modes:
  --capture          Capture all 43 screenshots via capture_screenshots.mjs and
                     run --verify immediately afterward.
  --manifest-only    Validate manifest.json schema, unique IDs, naming convention,
                     and safe demo-data hygiene without requiring PNGs on disk.
  --verify           Verify every screenshot declared in manifest.json exists on
                     disk, is non-empty (> 0 bytes), and is a valid PNG file.
  --checklist        Print an ordered manual & live-device capture checklist using
                     deterministic safe demo state (Aarav Kulkarni / India).
  --sync-from-files  Regenerate/update manifest.json from actual *.png files in
                     the domain directories (preserves existing entry metadata).
  --help             Show this help message.
EOF
}

require_node() {
  if ! command -v node >/dev/null 2>&1; then
    echo "Error: node is required to parse and validate manifest.json." >&2
    exit 1
  fi
}

validate_manifest_only() {
  require_node
  node - "${SCRIPT_DIR}" "${MANIFEST_FILE}" <<'NODE'
const fs = require('fs');
const path = require('path');

const scriptDir = process.argv[2];
const manifestPath = process.argv[3];

if (!fs.existsSync(manifestPath)) {
  console.error(`Missing manifest file: ${manifestPath}`);
  process.exit(1);
}

let entries;
try {
  entries = JSON.parse(fs.readFileSync(manifestPath, 'utf8'));
} catch (err) {
  console.error(`Invalid JSON in ${manifestPath}: ${err.message}`);
  process.exit(1);
}

if (!Array.isArray(entries) || entries.length === 0) {
  console.error('manifest.json must be a non-empty JSON array.');
  process.exit(1);
}

const requiredKeys = [
  'id',
  'path',
  'domain',
  'screen',
  'state',
  'theme',
  'text_size',
  'persona',
  'marketing_use',
  'play_store_slot',
  'caption_hook',
  'key_visuals',
  'trigger',
  'alt_text',
];

const allowedThemes = new Set(['light', 'dark', 'hc']);
const allowedTextSizes = new Set(['md', 'lg', 'xl']);
const filenameRegex = /^[0-9]{2}_[a-z0-9_]+__[a-z0-9_]+__(light|dark|hc)_(md|lg|xl)\.png$/;
const forbiddenCopyRegex = /\b(dossier|cohort|sovereign|corridor|geospatial)\b/i;
const forbiddenRealPiiRegex = /(work\.moyeen@gmail\.com|nayezameendar@gmail\.com|8178070378|AIza[0-9A-Za-z_-]{20,})/i;

const ids = new Set();
const paths = new Set();
let errors = 0;

entries.forEach((item, idx) => {
  for (const key of requiredKeys) {
    if (!(key in item)) {
      console.error(`[Entry ${idx}] Missing required key "${key}"`);
      errors++;
    }
  }

  if (ids.has(item.id)) {
    console.error(`[Entry ${idx}] Duplicate id: ${item.id}`);
    errors++;
  }
  ids.add(item.id);

  if (paths.has(item.path)) {
    console.error(`[Entry ${idx}] Duplicate path: ${item.path}`);
    errors++;
  }
  paths.add(item.path);

  if (path.isAbsolute(item.path) || item.path.includes('..')) {
    console.error(`[Entry ${idx}] Path must be safe and relative: ${item.path}`);
    errors++;
  }

  const parts = String(item.path).split('/');
  if (parts.length !== 2 || parts[0] !== item.domain) {
    console.error(`[Entry ${idx}] Path "${item.path}" does not match domain "${item.domain}"`);
    errors++;
  }

  const domainDir = path.join(scriptDir, item.domain);
  if (!fs.existsSync(domainDir)) {
    console.error(`[Entry ${idx}] Domain folder does not exist: ${domainDir}`);
    errors++;
  }

  const filename = parts[1] || '';
  if (!filenameRegex.test(filename)) {
    console.error(`[Entry ${idx}] Filename violates convention: ${filename}`);
    errors++;
  }

  if (!allowedThemes.has(item.theme)) {
    console.error(`[Entry ${idx}] Invalid theme "${item.theme}"`);
    errors++;
  }

  if (!allowedTextSizes.has(item.text_size)) {
    console.error(`[Entry ${idx}] Invalid text_size "${item.text_size}"`);
    errors++;
  }

  if (!Array.isArray(item.marketing_use) || !Array.isArray(item.key_visuals)) {
    console.error(`[Entry ${idx}] marketing_use and key_visuals must be arrays`);
    errors++;
  }

  const copyBlob = `${item.caption_hook || ''} ${item.alt_text || ''} ${item.state || ''}`;
  if (forbiddenCopyRegex.test(copyBlob)) {
    console.error(`[Entry ${idx}] Contains forbidden marketing term in ${item.id}`);
    errors++;
  }
  if (forbiddenRealPiiRegex.test(copyBlob)) {
    console.error(`[Entry ${idx}] Contains non-demo email/phone/key in ${item.id}`);
    errors++;
  }
});

if (errors > 0) {
  console.error(`Manifest validation FAILED with ${errors} error(s).`);
  process.exit(1);
}

console.log(`Manifest validation PASSED: ${entries.length} unique entries across ${new Set(entries.map((e) => e.domain)).size} domains.`);
NODE
}

verify_png_files() {
  validate_manifest_only
  node - "${SCRIPT_DIR}" "${MANIFEST_FILE}" <<'NODE'
const fs = require('fs');
const path = require('path');

const scriptDir = process.argv[2];
const manifestPath = process.argv[3];
const entries = JSON.parse(fs.readFileSync(manifestPath, 'utf8'));

const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
const missing = [];
const invalid = [];

for (const item of entries) {
  const fullPath = path.join(scriptDir, item.path);
  if (!fs.existsSync(fullPath)) {
    missing.push(item.path);
    continue;
  }
  const stat = fs.statSync(fullPath);
  if (stat.size <= 0) {
    invalid.push(`${item.path} (0 bytes empty file)`);
    continue;
  }
  const fd = fs.openSync(fullPath, 'r');
  const header = Buffer.alloc(8);
  fs.readSync(fd, header, 0, 8, 0);
  fs.closeSync(fd);
  if (!header.equals(PNG_MAGIC)) {
    invalid.push(`${item.path} (invalid PNG header)`);
  }
}

if (missing.length > 0 || invalid.length > 0) {
  console.error(`PNG verification FAILED: ${missing.length} missing, ${invalid.length} empty/corrupt.`);
  missing.slice(0, 15).forEach((p) => console.error(`  MISSING: ${p}`));
  if (missing.length > 15) console.error(`  ...and ${missing.length - 15} more missing.`);
  invalid.forEach((p) => console.error(`  INVALID: ${p}`));
  process.exit(1);
}

console.log(`PNG verification PASSED: All ${entries.length} declared PNGs exist and are valid non-empty PNG files.`);
NODE
}

print_checklist() {
  validate_manifest_only
  node - "${MANIFEST_FILE}" <<'NODE'
const fs = require('fs');
const entries = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));

console.log('=== NAYE ZAMEENDAR MANUAL / LIVE-DEVICE CAPTURE CHECKLIST ===');
console.log('Deterministic Demo Fixtures:');
console.log('  - Demo Applicant / Member : Aarav Kulkarni <member-demo@example.invalid> | +91 98000 11223 | Pune, India');
console.log('  - Demo NRI Buyer          : Meera Nair <nri-demo@example.invalid> | +971 50 000 1122 | Dubai, UAE');
console.log('  - Demo Admin              : Advisory Desk Demo <advisor-demo@example.invalid>');
console.log('  - Viewports               : Mobile 1080x2400 (390x844 @3x), Play Phone 1080x1920, Tablet 1920x1200, Desktop 1440x900');
console.log('');

let lastDomain = '';
entries.forEach((item, idx) => {
  if (item.domain !== lastDomain) {
    lastDomain = item.domain;
    console.log(`\n## Domain: ${lastDomain}`);
  }
  const slot = item.play_store_slot ? ` [Play Store: ${item.play_store_slot}]` : '';
  console.log(`  [ ] ${String(idx + 1).padStart(2, '0')}. ${item.path}${slot}`);
  console.log(`      Persona: ${item.persona} | Theme: ${item.theme} | Text: ${item.text_size}`);
  console.log(`      Trigger: ${item.trigger}`);
});
NODE
}

sync_from_files() {
  require_node
  node - "${SCRIPT_DIR}" "${MANIFEST_FILE}" "${TMP_DIR}" <<'NODE'
const fs = require('fs');
const path = require('path');

const scriptDir = process.argv[2];
const manifestPath = process.argv[3];
const tmpDir = process.argv[4];

const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
const filenameRegex = /^([0-9]{2})_([a-z0-9_]+)__([a-z0-9_]+)__(light|dark|hc)_(md|lg|xl)\.png$/;

const existing = fs.existsSync(manifestPath)
  ? JSON.parse(fs.readFileSync(manifestPath, 'utf8'))
  : [];
const existingByPath = new Map(existing.map((e) => [e.path, e]));

const domains = fs
  .readdirSync(scriptDir, { withFileTypes: true })
  .filter((d) => d.isDirectory() && /^[0-9]{2}_/.test(d.name))
  .map((d) => d.name)
  .sort();

const synced = [];
let discoveredPngs = 0;

for (const domain of domains) {
  const domainPath = path.join(scriptDir, domain);
  const files = fs
    .readdirSync(domainPath)
    .filter((f) => f.endsWith('.png'))
    .sort();

  for (const file of files) {
    discoveredPngs++;
    const full = path.join(domainPath, file);
    const stat = fs.statSync(full);
    if (stat.size <= 0) {
      console.error(`Rejecting empty PNG file: ${domain}/${file}`);
      process.exit(1);
    }
    const fd = fs.openSync(full, 'r');
    const hdr = Buffer.alloc(8);
    fs.readSync(fd, hdr, 0, 8, 0);
    fs.closeSync(fd);
    if (!hdr.equals(PNG_MAGIC)) {
      console.error(`Rejecting invalid PNG file: ${domain}/${file}`);
      process.exit(1);
    }

    const match = file.match(filenameRegex);
    if (!match) {
      console.error(`PNG violates filename convention: ${domain}/${file}`);
      process.exit(1);
    }
    const relPath = `${domain}/${file}`;
    const prev = existingByPath.get(relPath);
    if (prev) {
      synced.push(prev);
    } else {
      const [, seq, screenSlug, stateSlug, theme, textSize] = match;
      synced.push({
        id: `nz_${domain.slice(0, 2)}_${seq}_${screenSlug}_${theme}_${textSize}`.slice(0, 64),
        path: relPath,
        domain,
        screen: screenSlug.replace(/_/g, ' '),
        state: stateSlug.replace(/_/g, ' '),
        theme,
        text_size: textSize,
        persona: 'Member',
        marketing_use: ['qa_reference'],
        play_store_slot: null,
        caption_hook: `Screenshot of ${screenSlug.replace(/_/g, ' ')} (${stateSlug.replace(/_/g, ' ')}).`,
        key_visuals: [],
        trigger: 'Captured from live session',
        alt_text: `${screenSlug.replace(/_/g, ' ')} in ${stateSlug.replace(/_/g, ' ')} state (${theme} theme).`,
      });
    }
  }
}

if (discoveredPngs === 0) {
  console.log('No PNG files present in domain folders yet; keeping planned manifest.json untouched.');
  process.exit(0);
}

const tmpOut = path.join(tmpDir, 'manifest.json');
fs.writeFileSync(tmpOut, JSON.stringify(synced, null, 2) + '\n', 'utf8');
fs.renameSync(tmpOut, manifestPath);
console.log(`Synced ${synced.length} verified PNG entries into ${manifestPath}.`);
NODE
  validate_manifest_only
}

run_capture() {
  require_node
  if [[ ! -f "${SCRIPT_DIR}/capture_screenshots.mjs" ]]; then
    echo "Error: Missing ${SCRIPT_DIR}/capture_screenshots.mjs" >&2
    exit 1
  fi
  node "${SCRIPT_DIR}/capture_screenshots.mjs"
  verify_png_files
}

case "${MODE}" in
  --capture)
    run_capture
    ;;
  --manifest-only)
    validate_manifest_only
    ;;
  --verify)
    verify_png_files
    ;;
  --checklist)
    print_checklist
    ;;
  --sync-from-files)
    sync_from_files
    ;;
  --help|-h)
    usage
    ;;
  *)
    echo "Unknown option: ${MODE}" >&2
    usage
    exit 1
    ;;
esac
