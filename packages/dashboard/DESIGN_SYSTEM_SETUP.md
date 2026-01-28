# Design System Setup - Complete

## ✅ Completed Tasks

### 1. Tailwind CSS Installation
- ✅ Installed `tailwindcss`, `postcss`, `autoprefixer`
- ✅ Created `tailwind.config.js` with dark mode default
- ✅ Created `postcss.config.js`
- ✅ Configured content paths for proper purging

### 2. shadcn/ui Setup
- ✅ Installed dependencies: `tailwindcss-animate`, `class-variance-authority`, `clsx`, `tailwind-merge`
- ✅ Created `components.json` configuration file
- ✅ Created `src/lib/utils.ts` with `cn()` utility function
- ✅ Configured path aliases in `tsconfig.json` and `vite.config.ts`

### 3. lucide-react Installation
- ✅ Installed `lucide-react` for icon system

### 4. Global Theme Tokens (CSS Variables)
- ✅ Dark mode set as default
- ✅ Theme tokens defined in `src/index.css`:
  - `--background` / `--foreground`
  - `--panel` / `--panel-foreground`
  - `--muted` / `--muted-foreground`
  - `--border`
  - `--accent` / `--accent-foreground`
  - `--destructive` / `--destructive-foreground`
  - `--success` / `--success-foreground`
  - `--primary` / `--primary-foreground`
  - `--secondary` / `--secondary-foreground`
  - `--card` / `--card-foreground`
  - `--popover` / `--popover-foreground`

### 5. Typography Scale
- ✅ Typography scale defined in Tailwind config:
  - `xs`: 0.75rem (12px)
  - `sm`: 0.875rem (14px)
  - `base`: 1rem (16px)
  - `lg`: 1.125rem (18px)
  - `xl`: 1.25rem (20px)
  - `2xl`: 1.5rem (24px)
  - `3xl`: 1.75rem (28px)
  - `4xl`: 2rem (32px)
- ✅ Base typography styles applied in `@layer base`

### 6. Spacing Rules
- ✅ Custom spacing scale added:
  - `xs`: 0.25rem (4px)
  - `sm`: 0.5rem (8px)
  - `md`: 0.75rem (12px)
  - `lg`: 1rem (16px)
  - `xl`: 1.5rem (24px)
  - `2xl`: 2rem (32px)
  - `3xl`: 3rem (48px)

### 7. Dark Mode Default
- ✅ Dark mode class applied to document in `main.tsx`
- ✅ Light mode available via `.light` class

## File Structure

```
packages/dashboard/
├── tailwind.config.js          # Tailwind configuration
├── postcss.config.js            # PostCSS configuration
├── components.json              # shadcn/ui configuration
├── src/
│   ├── index.css               # Global styles + theme variables
│   ├── main.tsx                # Dark mode initialization
│   └── lib/
│       └── utils.ts            # cn() utility function
├── tsconfig.json                # Path aliases configured
└── vite.config.ts              # Path aliases configured
```

## Usage

### Using Theme Tokens

```tsx
// Background colors
<div className="bg-background">...</div>
<div className="bg-panel">...</div>
<div className="bg-muted">...</div>

// Text colors
<p className="text-foreground">...</p>
<p className="text-muted-foreground">...</p>

// Border colors
<div className="border border-border">...</div>

// Accent colors
<button className="bg-accent text-accent-foreground">...</button>

// Destructive colors
<button className="bg-destructive text-destructive-foreground">...</button>

// Success colors
<div className="bg-success text-success-foreground">...</div>
```

### Using Typography

```tsx
<h1>Heading 1</h1>  {/* text-3xl font-semibold tracking-tight */}
<h2>Heading 2</h2>  {/* text-2xl font-semibold tracking-tight */}
<h3>Heading 3</h3>  {/* text-xl font-semibold tracking-tight */}
<p>Paragraph text</p>  {/* text-base leading-7 */}
<small>Small text</small>  {/* text-sm font-medium leading-none */}
```

### Using Spacing

```tsx
<div className="p-xs">...</div>   {/* 4px */}
<div className="p-sm">...</div>   {/* 8px */}
<div className="p-md">...</div>   {/* 12px */}
<div className="p-lg">...</div>   {/* 16px */}
<div className="p-xl">...</div>   {/* 24px */}
<div className="p-2xl">...</div>  {/* 32px */}
<div className="p-3xl">...</div>  {/* 48px */}
```

### Using cn() Utility

```tsx
import { cn } from '@/lib/utils'

<div className={cn(
  "base-classes",
  condition && "conditional-classes",
  anotherCondition ? "true-classes" : "false-classes"
)}>
  ...
</div>
```

### Using Icons (lucide-react)

```tsx
import { AlertCircle, CheckCircle, X } from 'lucide-react'

<AlertCircle className="w-4 h-4 text-destructive" />
<CheckCircle className="w-4 h-4 text-success" />
<X className="w-4 h-4" />
```

## Next Steps

1. **Replace ad-hoc CSS**: Start converting existing components to use Tailwind utility classes
2. **Install shadcn/ui components**: Use `npx shadcn-ui@latest add [component]` to add UI components
3. **Create component library**: Build reusable components using the design system
4. **Update existing components**: Migrate `SOCDashboard`, `IncidentFeed`, etc. to use Tailwind classes

## Available shadcn/ui Components

To add shadcn/ui components, run:
```bash
npx shadcn-ui@latest add button
npx shadcn-ui@latest add card
npx shadcn-ui@latest add badge
npx shadcn-ui@latest add dialog
npx shadcn-ui@latest add dropdown-menu
# ... etc
```

## Theme Customization

To customize colors, edit the CSS variables in `src/index.css`:

```css
:root {
  --primary: 217.2 91.2% 59.8%;  /* HSL values */
  --success: 142.1 76.2% 36.3%;
  /* ... */
}
```

## Dark Mode Toggle (Future)

To add a dark mode toggle:

```tsx
const toggleDarkMode = () => {
  document.documentElement.classList.toggle('dark')
}
```

