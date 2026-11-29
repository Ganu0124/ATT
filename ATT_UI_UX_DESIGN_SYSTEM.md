# ATT 2.0: UI/UX DESIGN SYSTEM SPECIFICATION
## Amrita Vishwa Vidyapeetham, Mysuru Campus

### 1. Overview & Architectural Philosophy
The ATT 2.0 user interface is built on **Next.js 16 (App Router)** and **React 19**, styled using **Tailwind CSS v4** with custom CSS design tokens defined in `frontend/app/globals.css`.

The design philosophy emphasizes:
- **High-Density Academic Information Presentation:** Timetable grids, conflict matrices, and faculty workloads require dense data rendering without visual fatigue.
- **Glassmorphism & Depth Layers:** Semi-transparent card surfaces (`rgba(255, 255, 255, 0.03)` to `0.06`), multi-stage box shadows, and frosted backdrop blurs (`backdrop-filter: blur(16px)`).
- **Institution Identity:** Academic dignity using Amrita Vishwa Vidyapeetham color palettes (Deep Indigos, Regal Purples, Emerald Compliances, and Gold/Amber Accents).

---

### 2. Design Tokens & Color Palette

```css
:root {
  /* Brand Accents */
  --color-primary: #4f46e5;         /* Indigo 600 */
  --color-primary-light: #818cf8;   /* Indigo 400 */
  --color-primary-dark: #3730a3;    /* Indigo 800 */
  --color-secondary: #06b6d4;       /* Cyan 500 */
  --color-accent: #ec4899;          /* Pink 500 */

  /* Status Colors */
  --color-success: #10b981;         /* Emerald 500 (Hard constraint satisfied, approved) */
  --color-warning: #f59e0b;         /* Amber 500 (Soft penalty, warning, locked) */
  --color-danger: #ef4444;          /* Rose 500 (Hard violation, conflict, rejected) */
  --color-info: #3b82f6;            /* Blue 500 (Info, scheduled, draft) */

  /* Dark Theme Surfaces */
  --bg-primary: #0a0b14;            /* Canvas background */
  --bg-secondary: #101223;          /* Container background */
  --bg-card: rgba(22, 25, 47, 0.75);/* Glass card surface */
  --bg-glass: rgba(255, 255, 255, 0.03);
  --border-color: rgba(255, 255, 255, 0.08);

  /* Typography Colors */
  --text-primary: #f8fafc;          /* High contrast text */
  --text-secondary: #94a3b8;        /* Supporting text */
  --text-muted: #64748b;            /* Subdued labels */
}
```

---

### 3. Typography Scale & Fonts

- **Display & Headings:** `Outfit` (`var(--font-display)`), geometric sans-serif for numbers, KPI scores, and page titles.
- **Body & Data Tables:** `Inter` (`var(--font-sans)`), highly legible at 11px–14px for timetable matrices, course codes, and faculty rosters.
- **Code & Identifiers:** `JetBrains Mono` / Monospace for UUIDs, room codes (`R301`), and constraint rules (`H1–H20`, `S1–S14`).

---

### 4. Component Hierarchy & Reusable Primitives (`frontend/components/ui/`)

1. **Card Component (`Card.tsx`):**
   - Built with frosted glass background, subtle 1px border, and hover glow effects.
   - Exports: `Card`, `CardHeader`, `CardTitle`, `CardDescription`, `CardContent`.
2. **Badge Component (`Badge.tsx`):**
   - Rounded status pills with low-opacity backgrounds and crisp colored text.
   - `StatusBadge`: Maps timetable version statuses (`draft`, `submitted`, `under_review`, `approved`, `published`, `rejected`, `archived`) to semantic colors.
   - `RoleBadge`: Maps roles (`super_admin`, `admin`, `hod`, `faculty`, `student`) to authoritative identifiers.
3. **Modal Component (`Modal.tsx`):**
   - Accessible dialog overlay with `Escape` key capture, body scroll lock, backdrop blur, and responsive width sizing (`sm`, `md`, `lg`, `xl`).
4. **Empty State Component (`EmptyState.tsx`):**
   - Standardized presentation for empty datasets, conflict-free state celebrations, and search zero-results.

---

### 5. Timetable Session Colors
- **Theory Lectures:** Subtle Indigo surface (`rgba(99, 102, 241, 0.15)`), border `#818cf8`.
- **Laboratory Practicals:** Emerald surface (`rgba(16, 185, 129, 0.15)`), border `#34d399` with prominent `🧪 2h LAB` badge.
- **Locked Sessions:** Amber surface (`rgba(245, 158, 11, 0.15)`), border `#fbbf24` with `🔒 Locked` pin.
- **Electives & Tutorials:** Purple/Cyan surfaces with dashed borders.
