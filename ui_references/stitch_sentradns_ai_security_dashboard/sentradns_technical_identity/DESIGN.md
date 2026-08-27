---
name: SentraDNS Technical Identity
colors:
  surface: '#0f131e'
  surface-dim: '#0f131e'
  surface-bright: '#353945'
  surface-container-lowest: '#0a0e19'
  surface-container-low: '#171b27'
  surface-container: '#1b1f2b'
  surface-container-high: '#262a36'
  surface-container-highest: '#313441'
  on-surface: '#dfe2f2'
  on-surface-variant: '#c2c6d6'
  inverse-surface: '#dfe2f2'
  inverse-on-surface: '#2c303c'
  outline: '#8c909f'
  outline-variant: '#424754'
  surface-tint: '#adc6ff'
  primary: '#adc6ff'
  on-primary: '#002e6a'
  primary-container: '#4d8eff'
  on-primary-container: '#00285d'
  inverse-primary: '#005ac2'
  secondary: '#ffb3ad'
  on-secondary: '#68000a'
  secondary-container: '#a40217'
  on-secondary-container: '#ffaea8'
  tertiary: '#ffb95f'
  on-tertiary: '#472a00'
  tertiary-container: '#ca8100'
  on-tertiary-container: '#3e2400'
  error: '#ffb4ab'
  on-error: '#690005'
  error-container: '#93000a'
  on-error-container: '#ffdad6'
  primary-fixed: '#d8e2ff'
  primary-fixed-dim: '#adc6ff'
  on-primary-fixed: '#001a42'
  on-primary-fixed-variant: '#004395'
  secondary-fixed: '#ffdad7'
  secondary-fixed-dim: '#ffb3ad'
  on-secondary-fixed: '#410004'
  on-secondary-fixed-variant: '#930013'
  tertiary-fixed: '#ffddb8'
  tertiary-fixed-dim: '#ffb95f'
  on-tertiary-fixed: '#2a1700'
  on-tertiary-fixed-variant: '#653e00'
  background: '#0f131e'
  on-background: '#dfe2f2'
  surface-variant: '#313441'
typography:
  headline-lg:
    fontFamily: Inter
    fontSize: 30px
    fontWeight: '600'
    lineHeight: 38px
    letterSpacing: -0.02em
  headline-md:
    fontFamily: Inter
    fontSize: 24px
    fontWeight: '600'
    lineHeight: 32px
    letterSpacing: -0.01em
  headline-sm:
    fontFamily: Inter
    fontSize: 18px
    fontWeight: '500'
    lineHeight: 26px
  body-md:
    fontFamily: Inter
    fontSize: 14px
    fontWeight: '400'
    lineHeight: 20px
  body-sm:
    fontFamily: Inter
    fontSize: 12px
    fontWeight: '400'
    lineHeight: 18px
  code-md:
    fontFamily: JetBrains Mono
    fontSize: 14px
    fontWeight: '400'
    lineHeight: 20px
  code-sm:
    fontFamily: JetBrains Mono
    fontSize: 12px
    fontWeight: '400'
    lineHeight: 18px
  label-caps:
    fontFamily: Inter
    fontSize: 11px
    fontWeight: '700'
    lineHeight: 16px
    letterSpacing: 0.05em
rounded:
  sm: 0.125rem
  DEFAULT: 0.25rem
  md: 0.375rem
  lg: 0.5rem
  xl: 0.75rem
  full: 9999px
spacing:
  unit: 4px
  gutter: 16px
  margin: 24px
  container-max: 1440px
---

## Brand & Style

The design system is engineered for high-stakes Security Operations Centers (SOC) where precision, speed, and clarity are paramount. The brand personality is **authoritative, technical, and vigilant**. It avoids decorative flourishes in favor of a utilitarian aesthetic that prioritizes information density without sacrificing legibility.

The design style is **Modern Corporate with Technical Brutalist influences**. It utilizes a dark-mode-first architecture to reduce eye strain during long shifts, employing high-contrast data visualization against a deep navy canvas. The interface communicates "command and control" through structured grids, monospaced data readouts, and subtle glowing states that signal system activity and threat levels.

## Colors

The palette is optimized for a dark-mode environment, using a tiered hierarchy of depths:
- **Base Surface:** #0B0F1A (Deep Navy) is the foundation for the entire application.
- **Primary Accent:** #3B82F6 (Electric Blue) is reserved for interactive states, primary actions, and system health indicators.
- **Semantic Indicators:**
    - **Threat (Critical):** #EF4444 (Red) for active attacks and high-risk alerts.
    - **Suspicious (Warning):** #F59E0B (Amber) for anomalies and investigation-required events.
    - **Safe (Success):** #22C55E (Green) for resolution and stable system status.
- **Structural Lines:** #1E293B is the universal border color, providing low-contrast separation for cards and containers.

## Typography

This design system uses a dual-font strategy:
1. **Inter** is used for the primary UI, navigation, and instructional text. It provides a modern, neutral foundation that remains legible at small sizes.
2. **JetBrains Mono** is reserved for all technical data, including IP addresses, domain names, logs, and DNS records. The monospaced nature ensures that characters (like '0' and 'O') are easily distinguishable—a critical requirement for security forensics.

**Scale and Usage:**
- Use `headline-lg` for dashboard titles only.
- Use `code-sm` for large data tables to maximize information density.
- `label-caps` should be used for table headers and section overviews to provide clear structural anchoring.

## Layout & Spacing

The layout follows a **Fluid Grid system** with a 12-column structure for desktop and a 4-column structure for mobile. 

- **Density:** The design system employs a "Compact" spacing model. Vertical rhythm is built on a 4px base unit. 
- **Gutters:** Standard 16px gutters between cards ensure that even in data-dense views, there is enough negative space to prevent cognitive overload.
- **Margins:** Page margins are fixed at 24px on desktop to provide a professional frame.
- **Responsiveness:** On mobile devices, cards stack vertically and internal padding within cards is reduced from 16px to 12px. Technical data (JetBrains Mono) should allow for horizontal scrolling within containers if the string length exceeds the viewport.

## Elevation & Depth

In this design system, depth is communicated through **Tonal Layering and Borders** rather than traditional shadows.

- **Level 0 (Base):** #0B0F1A.
- **Level 1 (Cards/Containers):** A slightly lighter fill (e.g., a 2% lighter tint of the base) or purely defined by #1E293B borders. 
- **Level 2 (Modals/Popovers):** Defined by a solid 1px border and a subtle 10% opacity primary blue outer glow (`box-shadow: 0 0 15px rgba(59, 130, 246, 0.1)`).
- **Interactive States:** When a card or list item is selected, it gains a "Active Glow"—a 1px left-border of Electric Blue and a very soft, diffused inner glow to indicate focus.

## Shapes

The shape language is **Soft (0.25rem)**. This subtle rounding maintains a professional, technical edge while feeling modern. 

- **Primary Elements (Buttons, Inputs, Cards):** Use 0.25rem (4px).
- **Secondary Elements (Tags, Status Badges):** Use 0.5rem (8px) for better visual differentiation from structural containers.
- **Icons:** Must use a consistent 1.5px stroke width with sharp or slightly rounded caps.

## Components

- **Buttons:** 
    - *Primary:* Solid Electric Blue fill with white text. 
    - *Secondary:* Ghost style with #1E293B border and Inter Medium text. 
    - *Destructive:* Solid #EF4444 for "Terminate Connection" or "Delete" actions.
- **Data Cards:** Every card must have a header with a `label-caps` title and an optional "Expand" or "Settings" icon. Use subtle 1px borders to separate the header from the content.
- **Status Chips:** Small, condensed badges using a 10% opacity background of the semantic color (Red, Amber, Green) with 100% opacity text of the same color.
- **Technical Lists:** Used for log streams. Alternate row backgrounds with a 1% opacity white overlay to improve horizontal scanning.
- **Inputs:** Darker than the card surface with a 1px border. On focus, the border changes to Electric Blue with a soft 2px glow.
- **Threat Indicator:** A specialized component—a circular gauge or sparkline—using the primary semantic color to show real-time risk scores.