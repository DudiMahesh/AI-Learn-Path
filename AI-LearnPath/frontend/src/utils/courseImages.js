/**
 * courseImages.js
 * Generates tailored unit-specific SVG logos/cover art for NEET UG Biology,
 * Physics, and Chemistry study guides & units, plus curated fallbacks.
 */

const buildUnitSvg = ({ badge, subtitle, accent1, accent2, iconPaths }) => {
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 260" width="480" height="260">
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#09090b"/>
      <stop offset="55%" stop-color="#111827"/>
      <stop offset="100%" stop-color="#09090b"/>
    </linearGradient>
    <radialGradient id="glow" cx="50%" cy="46%" r="48%">
      <stop offset="0%" stop-color="${accent1}" stop-opacity="0.34"/>
      <stop offset="60%" stop-color="${accent2}" stop-opacity="0.10"/>
      <stop offset="100%" stop-color="#09090b" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="ring" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="${accent1}"/>
      <stop offset="100%" stop-color="${accent2}"/>
    </linearGradient>
    <pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse">
      <path d="M 24 0 L 0 0 0 24" fill="none" stroke="${accent1}" stroke-opacity="0.08" stroke-width="1"/>
    </pattern>
  </defs>
  <rect width="480" height="260" fill="url(#bg)"/>
  <rect width="480" height="260" fill="url(#grid)"/>
  <rect width="480" height="260" fill="url(#glow)"/>
  <circle cx="240" cy="116" r="64" fill="#09090b" fill-opacity="0.65" stroke="url(#ring)" stroke-width="2" stroke-opacity="0.55"/>
  <circle cx="240" cy="116" r="52" fill="none" stroke="${accent1}" stroke-width="1" stroke-opacity="0.22" stroke-dasharray="4 4"/>
  <g transform="translate(240,116)" fill="none" stroke="url(#ring)" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round">
    ${iconPaths}
  </g>
  <text x="240" y="202" text-anchor="middle" font-family="Inter,system-ui,Segoe UI,sans-serif" font-size="11" font-weight="700" letter-spacing="2.2" fill="${accent1}" fill-opacity="0.95">${badge}</text>
  <text x="240" y="220" text-anchor="middle" font-family="Inter,system-ui,Segoe UI,sans-serif" font-size="12" font-weight="600" fill="#e4e4e7" fill-opacity="0.88">${subtitle}</text>
</svg>`;
  return `data:image/svg+xml;utf8,${encodeURIComponent(svg)}`;
};

const UNIT_VISUALS = [
  // Biology Units 1-10
  {
    match: ['biology unit 1:', 'diversity in living world'],
    badge: 'BIOLOGY • UNIT 01',
    subtitle: 'Diversity in Living World',
    accent1: '#10b981',
    accent2: '#34d399',
    // Classification tree / taxonomy nodes
    iconPaths: `
      <circle cx="0" cy="-22" r="7" fill="#10b981" fill-opacity="0.25"/>
      <path d="M0 -15 V0 M0 0 H-20 V12 M0 0 H20 V12"/>
      <circle cx="-20" cy="19" r="7" fill="#34d399" fill-opacity="0.25"/>
      <circle cx="20" cy="19" r="7" fill="#34d399" fill-opacity="0.25"/>
      <circle cx="0" cy="19" r="5"/>
      <path d="M0 0 V14"/>`,
  },
  {
    match: ['biology unit 2:', 'structural organisation'],
    badge: 'BIOLOGY • UNIT 02',
    subtitle: 'Structural Organisation',
    accent1: '#22c55e',
    accent2: '#14b8a6',
    // Botanical leaf + tissue structure
    iconPaths: `
      <path d="M-22 22 C-22 -8, 2 -26, 24 -24 C24 -2, 8 22, -22 22 Z" fill="#22c55e" fill-opacity="0.18"/>
      <path d="M-22 22 L16 -16 M-6 6 L-6 -8 M4 -4 L16 -4 M-10 10 L6 10"/>`,
  },
  {
    match: ['biology unit 3:', 'cell structure'],
    badge: 'BIOLOGY • UNIT 03',
    subtitle: 'Cell Structure & Function',
    accent1: '#06b6d4',
    accent2: '#10b981',
    // Cell membrane + nucleus + organelles
    iconPaths: `
      <ellipse cx="0" cy="0" rx="28" ry="22" fill="#06b6d4" fill-opacity="0.16"/>
      <circle cx="-4" cy="-2" r="9" fill="#10b981" fill-opacity="0.35"/>
      <circle cx="-4" cy="-2" r="3" fill="#06b6d4"/>
      <path d="M12 -10 C18 -6, 18 4, 12 8 M-18 8 C-14 14, -6 14, -2 10"/>`,
  },
  {
    match: ['biology unit 4:', 'plant physiology'],
    badge: 'BIOLOGY • UNIT 04',
    subtitle: 'Plant Physiology',
    accent1: '#84cc16',
    accent2: '#10b981',
    // Sun + sprout photosynthesis
    iconPaths: `
      <path d="M0 24 V-2"/>
      <path d="M0 10 C-18 10, -24 -4, -14 -14 C-4 -14, 0 -2, 0 10 Z" fill="#84cc16" fill-opacity="0.22"/>
      <path d="M0 4 C18 4, 24 -10, 14 -20 C4 -20, 0 -8, 0 4 Z" fill="#10b981" fill-opacity="0.22"/>
      <circle cx="-18" cy="-22" r="4"/>`,
  },
  {
    match: ['biology unit 5:', 'human physiology'],
    badge: 'BIOLOGY • UNIT 05',
    subtitle: 'Human Physiology',
    accent1: '#f43f5e',
    accent2: '#ec4899',
    // Heart / ECG pulse
    iconPaths: `
      <path d="M0 22 C-24 6, -28 -16, -12 -22 C-4 -25, 0 -16, 0 -12 C0 -16, 4 -25, 12 -22 C28 -16, 24 6, 0 22 Z" fill="#f43f5e" fill-opacity="0.18"/>
      <path d="M-20 0 H-9 L-4 -10 L3 10 L8 -4 L13 0 H20" stroke="#fda4af"/>`,
  },
  {
    match: ['biology unit 6:', 'reproduction'],
    badge: 'BIOLOGY • UNIT 06',
    subtitle: 'Reproduction',
    accent1: '#ec4899',
    accent2: '#a855f7',
    // Mitosis / dividing cells
    iconPaths: `
      <circle cx="-13" cy="0" r="14" fill="#ec4899" fill-opacity="0.18"/>
      <circle cx="13" cy="0" r="14" fill="#a855f7" fill-opacity="0.18"/>
      <circle cx="-13" cy="0" r="4" fill="#ec4899"/>
      <circle cx="13" cy="0" r="4" fill="#a855f7"/>`,
  },
  {
    match: ['biology unit 7:', 'genetics and evolution'],
    badge: 'BIOLOGY • UNIT 07',
    subtitle: 'Genetics & Evolution',
    accent1: '#8b5cf6',
    accent2: '#06b6d4',
    // DNA double helix
    iconPaths: `
      <path d="M-14 -26 C14 -14, 14 -2, -14 10 C-14 16, 0 22, 14 26"/>
      <path d="M14 -26 C-14 -14, -14 -2, 14 10 C14 16, 0 22, -14 26"/>
      <path d="M-9 -18 H9 M-7 -8 H7 M-7 2 H7 M-9 14 H9"/>`,
  },
  {
    match: ['biology unit 8:', 'human welfare'],
    badge: 'BIOLOGY • UNIT 08',
    subtitle: 'Biology & Human Welfare',
    accent1: '#14b8a6',
    accent2: '#3b82f6',
    // Medical shield + cross
    iconPaths: `
      <path d="M0 -26 L22 -16 V2 C22 15, 11 23, 0 27 C-11 23, -22 15, -22 2 V-16 Z" fill="#14b8a6" fill-opacity="0.18"/>
      <path d="M0 -10 V12 M-11 1 H11"/>`,
  },
  {
    match: ['biology unit 9:', 'biotechnology'],
    badge: 'BIOLOGY • UNIT 09',
    subtitle: 'Biotechnology & Applications',
    accent1: '#0ea5e9',
    accent2: '#6366f1',
    // Erlenmeyer flask + plasmid ring
    iconPaths: `
      <path d="M-8 -24 H8 M-6 -24 V-8 L-20 18 C-22 22, -19 25, -14 25 H14 C19 25, 22 22, 20 18 L6 -8 V-24" fill="#0ea5e9" fill-opacity="0.16"/>
      <path d="M-12 10 H12"/>
      <circle cx="-3" cy="17" r="2" fill="#0ea5e9"/>
      <circle cx="5" cy="15" r="2.5" fill="#6366f1"/>`,
  },
  {
    match: ['biology unit 10:', 'ecology and environment'],
    badge: 'BIOLOGY • UNIT 10',
    subtitle: 'Ecology & Environment',
    accent1: '#10b981',
    accent2: '#0ea5e9',
    // Globe + meridian arcs
    iconPaths: `
      <circle cx="0" cy="0" r="24" fill="#10b981" fill-opacity="0.15"/>
      <ellipse cx="0" cy="0" rx="11" ry="24"/>
      <path d="M-24 0 H24 M-20 -12 H20 M-20 12 H20"/>`,
  },

  // Physics Units 2-13
  {
    match: ['physics unit 2:', 'kinematics'],
    badge: 'PHYSICS • UNIT 02',
    subtitle: 'Kinematics',
    accent1: '#38bdf8',
    accent2: '#3b82f6',
    // Parabolic projectile trajectory + velocity vector
    iconPaths: `
      <path d="M-26 18 Q0 -34 26 18" stroke-dasharray="4 3"/>
      <path d="M-26 18 H28"/>
      <circle cx="0" cy="-8" r="5" fill="#38bdf8"/>
      <path d="M0 -8 L16 -18 M10 -19 L16 -18 L15 -12"/>`,
  },
  {
    match: ['physics unit 3:', 'laws of motion'],
    badge: 'PHYSICS • UNIT 03',
    subtitle: 'Laws of Motion',
    accent1: '#6366f1',
    accent2: '#38bdf8',
    // Block + force vectors
    iconPaths: `
      <rect x="-14" y="-10" width="28" height="24" rx="4" fill="#6366f1" fill-opacity="0.22"/>
      <path d="M-28 16 H28"/>
      <path d="M14 2 H30 M24 -4 L30 2 L24 8"/>
      <path d="M0 -10 V-26 M-6 -20 L0 -26 L6 -20"/>`,
  },
  {
    match: ['physics unit 4:', 'work, energy and power'],
    badge: 'PHYSICS • UNIT 04',
    subtitle: 'Work, Energy & Power',
    accent1: '#f59e0b',
    accent2: '#ef4444',
    // High-voltage energy bolt
    iconPaths: `
      <polygon points="4,-26 -16,4 -2,4 -6,26 16,-4 2,-4" fill="#f59e0b" fill-opacity="0.25"/>`,
  },
  {
    match: ['physics unit 5:', 'rotational motion'],
    badge: 'PHYSICS • UNIT 05',
    subtitle: 'Rotational Motion',
    accent1: '#a855f7',
    accent2: '#6366f1',
    // Concentric wheel / torque arrow
    iconPaths: `
      <circle cx="0" cy="0" r="22" fill="#a855f7" fill-opacity="0.16"/>
      <circle cx="0" cy="0" r="6"/>
      <path d="M0 -22 V-6 M0 6 V22 M-22 0 H-6 M6 0 H22"/>
      <path d="M18 -20 A26 26 0 0 1 26 0" stroke="#c084fc"/>`,
  },
  {
    match: ['physics unit 6:', 'gravitation'],
    badge: 'PHYSICS • UNIT 06',
    subtitle: 'Gravitation',
    accent1: '#3b82f6',
    accent2: '#8b5cf6',
    // Planet + elliptical satellite orbit
    iconPaths: `
      <circle cx="0" cy="0" r="11" fill="#3b82f6" fill-opacity="0.32"/>
      <ellipse cx="0" cy="0" rx="29" ry="12" transform="rotate(-22)"/>
      <circle cx="22" cy="-9" r="4" fill="#8b5cf6"/>`,
  },
  {
    match: ['physics unit 7:', 'solids and liquids'],
    badge: 'PHYSICS • UNIT 07',
    subtitle: 'Solids & Liquids',
    accent1: '#06b6d4',
    accent2: '#0ea5e9',
    // Fluid droplet + surface wave
    iconPaths: `
      <path d="M0 -25 C12 -8, 18 4, 18 12 A18 18 0 1 1 -18 12 C-18 4, -12 -8, 0 -25 Z" fill="#06b6d4" fill-opacity="0.22"/>
      <path d="M-10 12 Q-4 7 0 12 T10 12"/>`,
  },
  {
    match: ['physics unit 8:', 'thermodynamics'],
    badge: 'PHYSICS • UNIT 08',
    subtitle: 'Thermodynamics',
    accent1: '#f97316',
    accent2: '#ef4444',
    // Flame / heat transfer
    iconPaths: `
      <path d="M0 -26 C12 -14, 20 -2, 18 10 C16 21, 8 26, 0 26 C-10 26, -18 19, -18 8 C-18 -4, -8 -14, 0 -26 Z" fill="#f97316" fill-opacity="0.24"/>
      <path d="M0 0 C5 6, 7 12, 5 17 C3 20, 0 21, -2 20 C-6 18, -6 11, 0 0 Z" fill="#ef4444" fill-opacity="0.35"/>`,
  },
  {
    match: ['physics unit 9:', 'kinetic theory of gases'],
    badge: 'PHYSICS • UNIT 09',
    subtitle: 'Kinetic Theory of Gases',
    accent1: '#14b8a6',
    accent2: '#06b6d4',
    // Gas molecules colliding inside container
    iconPaths: `
      <rect x="-24" y="-22" width="48" height="44" rx="6" fill="#14b8a6" fill-opacity="0.12"/>
      <circle cx="-10" cy="-8" r="4" fill="#14b8a6"/>
      <circle cx="10" cy="8" r="4" fill="#06b6d4"/>
      <circle cx="-8" cy="12" r="3.5" fill="#2dd4bf"/>
      <path d="M-6 -6 L6 4 M12 -10 L4 -2 M-4 10 L6 14"/>`,
  },
  {
    match: ['physics unit 10:', 'oscillations and waves'],
    badge: 'PHYSICS • UNIT 10',
    subtitle: 'Oscillations & Waves',
    accent1: '#22d3ee',
    accent2: '#818cf8',
    // Harmonic sine wave
    iconPaths: `
      <path d="M-28 0 H28" stroke-opacity="0.35"/>
      <path d="M-28 0 C-20 -26, -12 -26, -4 0 C4 26, 12 26, 20 0 C24 -12, 26 -12, 28 0" stroke-width="3"/>`,
  },
  {
    match: ['physics unit 11:', 'electrostatics'],
    badge: 'PHYSICS • UNIT 11',
    subtitle: 'Electrostatics',
    accent1: '#eab308',
    accent2: '#38bdf8',
    // Positive & negative charges + electric field lines
    iconPaths: `
      <circle cx="-15" cy="0" r="9" fill="#eab308" fill-opacity="0.22"/>
      <circle cx="15" cy="0" r="9" fill="#38bdf8" fill-opacity="0.22"/>
      <path d="M-19 0 H-11 M-15 -4 V4 M11 0 H19"/>
      <path d="M-8 -10 Q0 -22 8 -10 M-8 10 Q0 22 8 10" stroke-dasharray="3 3"/>`,
  },
  {
    match: ['physics unit 12:', 'current electricity'],
    badge: 'PHYSICS • UNIT 12',
    subtitle: 'Current Electricity',
    accent1: '#3b82f6',
    accent2: '#10b981',
    // Circuit loop + resistor zig-zag
    iconPaths: `
      <path d="M-24 -12 H-12 L-8 -20 L-2 -4 L4 -20 L10 -4 L14 -12 H24"/>
      <path d="M-24 -12 V14 H-4 M24 -12 V14 H4"/>
      <path d="M-4 6 V22 M4 10 V18"/>`,
  },
  {
    match: ['physics unit 13:', 'magnetic effects'],
    badge: 'PHYSICS • UNIT 13',
    subtitle: 'Magnetism & Current',
    accent1: '#ef4444',
    accent2: '#3b82f6',
    // Horseshoe magnet + magnetic field lines
    iconPaths: `
      <path d="M-16 -18 V4 A16 16 0 0 0 16 4 V-18" stroke-width="5"/>
      <path d="M-19 -18 H-13 M13 -18 H19"/>
      <path d="M-10 -24 Q0 -32 10 -24 M-26 -8 Q-30 8 -18 20 M26 -8 Q30 8 18 20" stroke-opacity="0.6" stroke-dasharray="3 3"/>`,
  },
  {
    match: ['physics unit 1:', 'physics and measurement'],
    badge: 'PHYSICS • UNIT 01',
    subtitle: 'Physics & Measurement',
    accent1: '#38bdf8',
    accent2: '#10b981',
    // Vernier caliper / graduated ruler scale
    iconPaths: `
      <rect x="-26" y="-12" width="52" height="24" rx="3" fill="#38bdf8" fill-opacity="0.18"/>
      <path d="M-18 -12 V-2 M-9 -12 V-5 M0 -12 V0 M9 -12 V-5 M18 -12 V-2"/>
      <path d="M-12 12 V2 M0 12 V4 M12 12 V2" stroke="#10b981"/>`,
  },
  {
    match: ['physics unit 18:', 'atoms and nuclei'],
    badge: 'PHYSICS • UNIT 18',
    subtitle: 'Atoms & Nuclei',
    accent1: '#f59e0b',
    accent2: '#ef4444',
    // Rutherford-Bohr atom + dense nucleus
    iconPaths: `
      <circle cx="0" cy="0" r="6" fill="#ef4444"/>
      <ellipse cx="0" cy="0" rx="28" ry="11" transform="rotate(35)"/>
      <ellipse cx="0" cy="0" rx="28" ry="11" transform="rotate(-35)"/>
      <circle cx="20" cy="12" r="3" fill="#f59e0b"/>`,
  },
  {
    match: ['physics unit 19:', 'electronic devices'],
    badge: 'PHYSICS • UNIT 19',
    subtitle: 'Electronic Devices',
    accent1: '#22d3ee',
    accent2: '#6366f1',
    // Semiconductor diode symbol + logic gate
    iconPaths: `
      <polygon points="-14,-14 8,0 -14,14" fill="#22d3ee" fill-opacity="0.25"/>
      <path d="M8 -14 V14 M-26 0 H-14 M8 0 H26"/>
      <circle cx="0" cy="0" r="24" stroke-dasharray="4 4" stroke-opacity="0.35"/>`,
  },
  {
    match: ['physics unit 20:', 'experimental skills'],
    badge: 'PHYSICS • UNIT 20',
    subtitle: 'Experimental Skills',
    accent1: '#10b981',
    accent2: '#f59e0b',
    // Lab oscilloscope / precision gauge
    iconPaths: `
      <rect x="-24" y="-18" width="48" height="36" rx="5" fill="#10b981" fill-opacity="0.16"/>
      <path d="M-18 2 H-10 L-5 -10 L2 10 L8 -4 L13 2 H18" stroke="#f59e0b"/>`,
  },

  // Chemistry Units 1-20
  {
    match: ['chemistry unit 1:', 'basic concepts in chemistry'],
    badge: 'CHEMISTRY • UNIT 01',
    subtitle: 'Basic Concepts & Mole',
    accent1: '#10b981',
    accent2: '#38bdf8',
    // Mole balance / stoichiometry nodes
    iconPaths: `
      <circle cx="0" cy="-14" r="9" fill="#10b981" fill-opacity="0.22"/>
      <circle cx="-18" cy="14" r="9" fill="#38bdf8" fill-opacity="0.22"/>
      <circle cx="18" cy="14" r="9" fill="#38bdf8" fill-opacity="0.22"/>
      <path d="M-6 -6 L-14 6 M6 -6 L14 6 M-9 14 H9"/>`,
  },
  {
    match: ['chemistry unit 2:', 'atomic structure'],
    badge: 'CHEMISTRY • UNIT 02',
    subtitle: 'Atomic Structure',
    accent1: '#3b82f6',
    accent2: '#06b6d4',
    // Bohr concentric shells + nucleus
    iconPaths: `
      <circle cx="0" cy="0" r="5" fill="#3b82f6"/>
      <circle cx="0" cy="0" r="14" stroke-opacity="0.8"/>
      <circle cx="0" cy="0" r="24" stroke-dasharray="4 3" stroke-opacity="0.65"/>
      <circle cx="14" cy="0" r="3" fill="#06b6d4"/>
      <circle cx="-17" cy="-17" r="3" fill="#38bdf8"/>`,
  },
  {
    match: ['chemistry unit 3:', 'chemical bonding'],
    badge: 'CHEMISTRY • UNIT 03',
    subtitle: 'Chemical Bonding & VSEPR',
    accent1: '#8b5cf6',
    accent2: '#ec4899',
    // Trigonal / covalent molecular geometry
    iconPaths: `
      <circle cx="0" cy="-6" r="7" fill="#8b5cf6" fill-opacity="0.28"/>
      <path d="M0 -13 V-24 M-6 -1 L-20 14 M6 -1 L20 14"/>
      <circle cx="0" cy="-24" r="4" fill="#ec4899"/>
      <circle cx="-20" cy="14" r="4" fill="#ec4899"/>
      <circle cx="20" cy="14" r="4" fill="#ec4899"/>`,
  },
  {
    match: ['chemistry unit 4:', 'chemical thermodynamics'],
    badge: 'CHEMISTRY • UNIT 04',
    subtitle: 'Chemical Thermodynamics',
    accent1: '#f97316',
    accent2: '#ef4444',
    // Enthalpy / Gibbs energy reaction profile
    iconPaths: `
      <path d="M-26 18 H26 M-26 -20 V18"/>
      <path d="M-22 -8 H-10 Q0 -24 10 12 H24" stroke-width="3"/>
      <path d="M10 -8 V12" stroke-dasharray="3 3"/>`,
  },
  {
    match: ['chemistry unit 5:', 'solutions'],
    badge: 'CHEMISTRY • UNIT 05',
    subtitle: 'Solutions & Colligative',
    accent1: '#06b6d4',
    accent2: '#14b8a6',
    // Beaker with solute particles + osmosis
    iconPaths: `
      <path d="M-18 -20 V16 C-18 20, -15 22, -10 22 H10 C15 22, 18 20, 18 16 V-20" fill="#06b6d4" fill-opacity="0.16"/>
      <path d="M-18 -2 H18"/>
      <circle cx="-6" cy="8" r="2.5" fill="#14b8a6"/>
      <circle cx="6" cy="14" r="2.5" fill="#14b8a6"/>
      <circle cx="2" cy="5" r="2" fill="#06b6d4"/>`,
  },
  {
    match: ['chemistry unit 6:', 'equilibrium'],
    badge: 'CHEMISTRY • UNIT 06',
    subtitle: 'Equilibrium',
    accent1: '#14b8a6',
    accent2: '#22c55e',
    // Balanced scale + reversible equilibrium arrows
    iconPaths: `
      <path d="M-24 0 H24 M0 -22 V18 M-14 18 H14"/>
      <path d="M-22 0 L-16 12 H-28 Z M22 0 L16 12 H28 Z" fill="#14b8a6" fill-opacity="0.22"/>
      <path d="M-10 -12 H10 M6 -16 L10 -12 L6 -8 M10 -6 H-10 M-6 -10 L-10 -6 L-6 -2"/>`,
  },
  {
    match: ['chemistry unit 7:', 'redox reactions'],
    badge: 'CHEMISTRY • UNIT 07',
    subtitle: 'Redox & Electrochemistry',
    accent1: '#f59e0b',
    accent2: '#06b6d4',
    // Electrochemical galvanic cell + electron flow
    iconPaths: `
      <rect x="-24" y="-8" width="18" height="28" rx="3" fill="#f59e0b" fill-opacity="0.18"/>
      <rect x="6" y="-8" width="18" height="28" rx="3" fill="#06b6d4" fill-opacity="0.18"/>
      <path d="M-15 -8 V-18 H15 V-8 M-8 2 H8"/>
      <circle cx="0" cy="-18" r="4" fill="#f59e0b"/>`,
  },
  {
    match: ['chemistry unit 8:', 'chemical kinetics'],
    badge: 'CHEMISTRY • UNIT 08',
    subtitle: 'Chemical Kinetics',
    accent1: '#fb7185',
    accent2: '#f59e0b',
    // Activation energy curve
    iconPaths: `
      <path d="M-26 18 H26 M-26 -20 V18"/>
      <path d="M-22 10 Q-6 -28 4 0 T22 14" stroke-width="3"/>
      <path d="M-6 -14 V10" stroke-dasharray="3 3"/>`,
  },
  {
    match: ['chemistry unit 9:', 'classification of elements'],
    badge: 'CHEMISTRY • UNIT 09',
    subtitle: 'Periodicity in Properties',
    accent1: '#38bdf8',
    accent2: '#818cf8',
    // Periodic table grid
    iconPaths: `
      <rect x="-26" y="-18" width="10" height="36" rx="2" fill="#38bdf8" fill-opacity="0.22"/>
      <rect x="-12" y="-4" width="24" height="22" rx="2" fill="#818cf8" fill-opacity="0.22"/>
      <rect x="16" y="-18" width="10" height="36" rx="2" fill="#38bdf8" fill-opacity="0.22"/>
      <path d="M-26 -6 H-16 M16 -6 H26 M-12 6 H12"/>`,
  },
  {
    match: ['chemistry unit 10:', 'p-block elements'],
    badge: 'CHEMISTRY • UNIT 10',
    subtitle: 'p-Block Elements',
    accent1: '#a855f7',
    accent2: '#06b6d4',
    // P-orbital dumbbell + hexagon
    iconPaths: `
      <ellipse cx="0" cy="-13" rx="8" ry="13" fill="#a855f7" fill-opacity="0.22"/>
      <ellipse cx="0" cy="13" rx="8" ry="13" fill="#06b6d4" fill-opacity="0.22"/>
      <circle cx="0" cy="0" r="3" fill="#e4e4e7"/>`,
  },
  {
    match: ['chemistry unit 11:', 'd- and f-block'],
    badge: 'CHEMISTRY • UNIT 11',
    subtitle: 'd- and f-Block Elements',
    accent1: '#c084fc',
    accent2: '#f43f5e',
    // Transition metal crystal / cloverleaf d-orbital
    iconPaths: `
      <ellipse cx="-11" cy="-11" rx="8" ry="12" transform="rotate(-45 -11 -11)" fill="#c084fc" fill-opacity="0.2"/>
      <ellipse cx="11" cy="-11" rx="8" ry="12" transform="rotate(45 11 -11)" fill="#f43f5e" fill-opacity="0.2"/>
      <ellipse cx="-11" cy="11" rx="8" ry="12" transform="rotate(45 -11 11)" fill="#f43f5e" fill-opacity="0.2"/>
      <ellipse cx="11" cy="11" rx="8" ry="12" transform="rotate(-45 11 11)" fill="#c084fc" fill-opacity="0.2"/>`,
  },
  {
    match: ['chemistry unit 12:', 'co-ordination compounds'],
    badge: 'CHEMISTRY • UNIT 12',
    subtitle: 'Co-ordination Compounds',
    accent1: '#2dd4bf',
    accent2: '#3b82f6',
    // Octahedral coordination complex
    iconPaths: `
      <circle cx="0" cy="0" r="7" fill="#2dd4bf" fill-opacity="0.35"/>
      <path d="M0 -24 V-7 M0 7 V24 M-24 0 H-7 M7 0 H24"/>
      <circle cx="0" cy="-24" r="4"/><circle cx="0" cy="24" r="4"/>
      <circle cx="-24" cy="0" r="4"/><circle cx="24" cy="0" r="4"/>`,
  },
  {
    match: ['chemistry unit 13:', 'purification and characterisation'],
    badge: 'CHEMISTRY • UNIT 13',
    subtitle: 'Purification & Analysis',
    accent1: '#34d399',
    accent2: '#0ea5e9',
    // Chromatography / distillation flask
    iconPaths: `
      <rect x="-16" y="-24" width="32" height="48" rx="4" fill="#34d399" fill-opacity="0.14"/>
      <path d="M-12 14 H12" stroke-dasharray="3 3"/>
      <circle cx="-5" cy="-10" r="4" fill="#34d399"/>
      <circle cx="6" cy="2" r="4" fill="#0ea5e9"/>`,
  },
  {
    match: ['chemistry unit 14:', 'basic principles of organic'],
    badge: 'CHEMISTRY • UNIT 14',
    subtitle: 'Organic Basic Principles',
    accent1: '#10b981',
    accent2: '#f59e0b',
    // Tetrahedral carbon sp3
    iconPaths: `
      <circle cx="0" cy="0" r="7" fill="#10b981" fill-opacity="0.3"/>
      <path d="M0 -7 V-24 M-6 4 L-22 16 M6 4 L22 16 M6 -3 L20 -12"/>
      <circle cx="0" cy="-24" r="3.5"/><circle cx="-22" cy="16" r="3.5"/>
      <circle cx="22" cy="16" r="3.5"/><circle cx="20" cy="-12" r="3.5"/>`,
  },
  {
    match: ['chemistry unit 15:', 'hydrocarbons'],
    badge: 'CHEMISTRY • UNIT 15',
    subtitle: 'Hydrocarbons',
    accent1: '#f97316',
    accent2: '#eab308',
    // Benzene aromatic ring
    iconPaths: `
      <polygon points="0,-24 21,-12 21,12 0,24 -21,12 -21,-12" fill="#f97316" fill-opacity="0.18"/>
      <circle cx="0" cy="0" r="11"/>`,
  },
  {
    match: ['chemistry unit 16:', 'containing halogens'],
    badge: 'CHEMISTRY • UNIT 16',
    subtitle: 'Organic Halogens',
    accent1: '#22c55e',
    accent2: '#84cc16',
    // C-X polar bond + tetrahedral attack
    iconPaths: `
      <circle cx="-12" cy="0" r="10" fill="#22c55e" fill-opacity="0.2"/>
      <circle cx="15" cy="0" r="10" fill="#84cc16" fill-opacity="0.25"/>
      <path d="M-2 0 H5 M-24 0 H-22"/>`,
  },
  {
    match: ['chemistry unit 17:', 'containing oxygen'],
    badge: 'CHEMISTRY • UNIT 17',
    subtitle: 'Organic Oxygen Compounds',
    accent1: '#ef4444',
    accent2: '#f97316',
    // Carbonyl C=O double bond
    iconPaths: `
      <circle cx="-10" cy="6" r="8" fill="#f97316" fill-opacity="0.2"/>
      <circle cx="14" cy="-10" r="9" fill="#ef4444" fill-opacity="0.25"/>
      <path d="M-4 -2 L6 -8 M0 4 L10 -2 M-18 12 L-26 18 M-10 14 V24"/>`,
  },
  {
    match: ['chemistry unit 18:', 'containing nitrogen'],
    badge: 'CHEMISTRY • UNIT 18',
    subtitle: 'Organic Nitrogen Compounds',
    accent1: '#3b82f6',
    accent2: '#6366f1',
    // Amine pyramidal / diazonium N≡N
    iconPaths: `
      <circle cx="0" cy="-6" r="8" fill="#3b82f6" fill-opacity="0.28"/>
      <path d="M-7 0 L-20 14 M7 0 L20 14 M0 -14 V-24"/>
      <circle cx="-20" cy="14" r="4"/><circle cx="20" cy="14" r="4"/>`,
  },
  {
    match: ['chemistry unit 19:', 'biomolecules'],
    badge: 'CHEMISTRY • UNIT 19',
    subtitle: 'Biomolecules',
    accent1: '#ec4899',
    accent2: '#14b8a6',
    // Pyranose ring (glucose)
    iconPaths: `
      <polygon points="-20,0 -10,-18 12,-18 22,0 12,18 -10,18" fill="#ec4899" fill-opacity="0.18"/>
      <path d="M-10 -18 L-16 -26 M22 0 H30"/>`,
  },
  {
    match: ['chemistry unit 20:', 'practical chemistry'],
    badge: 'CHEMISTRY • UNIT 20',
    subtitle: 'Practical Chemistry',
    accent1: '#06b6d4',
    accent2: '#10b981',
    // Titration burette + conical flask
    iconPaths: `
      <path d="M-8 -24 H8 M-5 -24 V-8 L-18 18 C-20 22, -17 25, -12 25 H12 C17 25, 20 22, 18 18 L5 -8 V-24" fill="#06b6d4" fill-opacity="0.18"/>
      <path d="M-12 10 H12 M0 -28 V-16"/>`,
  },
];

export const getCourseImage = (title = '', category = '', index = 0) => {
  const t = (title + ' ' + category).toLowerCase();

  for (const unit of UNIT_VISUALS) {
    if (unit.match.some(keyword => t.includes(keyword))) {
      return buildUnitSvg(unit);
    }
  }

  // Complete / Expanded Study Guides
  if (t.includes('biology')) {
    return buildUnitSvg({
      badge: 'BIOLOGY • COMPLETE GUIDE',
      subtitle: 'NEET (UG) Units 1–10',
      accent1: '#10b981',
      accent2: '#06b6d4',
      iconPaths: `
        <path d="M-12 -24 C12 -12, 12 0, -12 12 C-12 18, 0 22, 12 24"/>
        <path d="M12 -24 C-12 -12, -12 0, 12 12 C12 18, 0 22, -12 24"/>
        <path d="M-8 -16 H8 M-6 -6 H6 M-6 4 H6"/>`,
    });
  }

  if (t.includes('physics')) {
    return buildUnitSvg({
      badge: 'PHYSICS • EXPANDED GUIDE',
      subtitle: 'NEET (UG) Units 1–20',
      accent1: '#3b82f6',
      accent2: '#8b5cf6',
      iconPaths: `
        <circle cx="0" cy="0" r="5" fill="#3b82f6"/>
        <ellipse cx="0" cy="0" rx="26" ry="10" transform="rotate(30)"/>
        <ellipse cx="0" cy="0" rx="26" ry="10" transform="rotate(-30)"/>
        <ellipse cx="0" cy="0" rx="26" ry="10" transform="rotate(90)"/>`,
    });
  }

  if (t.includes('chemistry') || t.includes('chem')) {
    return buildUnitSvg({
      badge: 'CHEMISTRY • EXPANDED GUIDE',
      subtitle: 'NEET (UG) Complete Syllabus',
      accent1: '#14b8a6',
      accent2: '#f59e0b',
      iconPaths: `
        <polygon points="0,-24 21,-12 21,12 0,24 -21,12 -21,-12" fill="#14b8a6" fill-opacity="0.16"/>
        <circle cx="0" cy="0" r="10"/>`,
    });
  }

  // Data Science & Python
  if (t.includes('data science') || t.includes('python') || t.includes('analytics') || t.includes('pandas')) {
    return 'https://images.unsplash.com/photo-1551288049-bebda4e38f71?w=800&auto=format&fit=crop&q=80';
  }

  // Machine Learning & AI
  if (t.includes('machine learning') || t.includes('predictive') || t.includes('ai') || t.includes('deep learning')) {
    return 'https://images.unsplash.com/photo-1620712943543-bcc4688e7485?w=800&auto=format&fit=crop&q=80';
  }

  // Web Development & Full-Stack
  if (t.includes('web') || t.includes('react') || t.includes('node') || t.includes('full-stack') || t.includes('javascript')) {
    return 'https://images.unsplash.com/photo-1555066931-4365d14bab8c?w=800&auto=format&fit=crop&q=80';
  }

  // Cloud & DevOps / Docker
  if (t.includes('cloud') || t.includes('docker') || t.includes('devops') || t.includes('kubernetes') || t.includes('aws')) {
    return 'https://images.unsplash.com/photo-1451187580459-43490279c0fa?w=800&auto=format&fit=crop&q=80';
  }

  // Cybersecurity
  if (t.includes('cyber') || t.includes('security') || t.includes('threat') || t.includes('cryptography')) {
    return 'https://images.unsplash.com/photo-1563986768609-322da13575f3?w=800&auto=format&fit=crop&q=80';
  }

  const fallbacks = [
    'https://images.unsplash.com/photo-1517694712202-14dd9538aa97?w=800&auto=format&fit=crop&q=80',
    'https://images.unsplash.com/photo-1526374965328-7f61d4dc18c5?w=800&auto=format&fit=crop&q=80',
    'https://images.unsplash.com/photo-1504639725590-34d0984388bd?w=800&auto=format&fit=crop&q=80',
    'https://images.unsplash.com/photo-1518770660439-4636190af475?w=800&auto=format&fit=crop&q=80'
  ];
  return fallbacks[index % fallbacks.length];
};

export const getAssessmentImage = (title = '', type = '', index = 0) => {
  const t = (title + ' ' + type).toLowerCase();

  if (t.includes('biology') || t.includes('bio')) {
    return 'https://images.unsplash.com/photo-1530026405186-ed1f139313f8?w=800&auto=format&fit=crop&q=80';
  }
  if (t.includes('physics')) {
    return 'https://images.unsplash.com/photo-1636466497217-26a8cbeaf0aa?w=800&auto=format&fit=crop&q=80';
  }
  if (t.includes('chemistry') || t.includes('chem')) {
    return 'https://images.unsplash.com/photo-1603126857599-f6e157fa2fe6?w=800&auto=format&fit=crop&q=80';
  }

  if (t.includes('data science') || t.includes('python')) {
    return 'https://images.unsplash.com/photo-1551288049-bebda4e38f71?w=800&auto=format&fit=crop&q=80';
  }
  if (t.includes('machine learning') || t.includes('ai')) {
    return 'https://images.unsplash.com/photo-1620712943543-bcc4688e7485?w=800&auto=format&fit=crop&q=80';
  }
  if (t.includes('web') || t.includes('full-stack') || t.includes('react')) {
    return 'https://images.unsplash.com/photo-1555066931-4365d14bab8c?w=800&auto=format&fit=crop&q=80';
  }
  if (t.includes('cloud') || t.includes('docker') || t.includes('devops')) {
    return 'https://images.unsplash.com/photo-1451187580459-43490279c0fa?w=800&auto=format&fit=crop&q=80';
  }
  if (t.includes('cyber') || t.includes('security')) {
    return 'https://images.unsplash.com/photo-1563986768609-322da13575f3?w=800&auto=format&fit=crop&q=80';
  }
  if (t.includes('diagnostic')) {
    return 'https://images.unsplash.com/photo-1517694712202-14dd9538aa97?w=800&auto=format&fit=crop&q=80';
  }

  const fallbacks = [
    'https://images.unsplash.com/photo-1517694712202-14dd9538aa97?w=800&auto=format&fit=crop&q=80',
    'https://images.unsplash.com/photo-1526374965328-7f61d4dc18c5?w=800&auto=format&fit=crop&q=80',
    'https://images.unsplash.com/photo-1504639725590-34d0984388bd?w=800&auto=format&fit=crop&q=80'
  ];
  return fallbacks[index % fallbacks.length];
};
