# Design System: The Radiant Sanctuary

## 1. Overview & Creative North Star
This design system moves away from the sterile, cold nature of traditional medical interfaces, moving toward a philosophy we call **"The Radiant Sanctuary."** It is a high-end editorial approach to clinical data, where AI-powered precision meets human-centric warmth. 

The system rejects the "template" look of modern SaaS by utilizing intentional asymmetry, deep tonal layering, and sophisticated typography. We treat the interface not as a grid of boxes, but as a series of curated, physical layers—like fine vellum sheets stacked on a luminous surface. The goal is to make the user feel cared for and empowered, rather than processed.

## 2. Colors & Chromatic Soul
The palette is rooted in a clinical white base, punctuated by a spectrum of sophisticated berries and soft roses. This creates a "Radiant" effect that feels premium and professional.

### Surface Hierarchy & Nesting
To achieve a high-end feel, we follow a strict **"No-Line" Rule**. Designers are prohibited from using 1px solid borders for sectioning. Instead, boundaries are defined by background shifts:
*   **Base Surface:** `surface` (#f9f9f9) acts as the canvas.
*   **Sectioning:** Use `surface-container-low` (#f3f3f3) to define large content areas.
*   **Interactive Cards:** Use `surface-container-lowest` (#ffffff) to make elements "pop" against the background.
*   **Nesting:** An inner module (like a data table) should sit on `surface-container-high` (#e8e8e8) to create a sense of focused depth.

### The Glass & Gradient Rule
To prevent the UI from feeling "flat," main actions and hero moments use a signature gradient transitioning from `primary` (#b30069) to `primary_container` (#df0e84). 
*   **Glassmorphism:** For floating modals or navigation bars, use semi-transparent surface colors (80% opacity) with a `20px` backdrop-blur to allow the brand colors to bleed through softly.

## 3. Typography: Editorial Authority
The typography system uses a pairing of **Plus Jakarta Sans** for structure and **Manrope** for utility.

*   **Display & Headlines (Plus Jakarta Sans):** These are the "Editorial" voice. Used in `on_secondary_container` (#740041), these bold, rounded headers provide an authoritative yet friendly clinical tone.
*   **Body & Labels (Manrope):** Used for high-readability data. Body text should maintain a comfortable `body-lg` (1rem) for medical descriptions, while `label-md` is reserved for metadata and muted grey captions.
*   **Hierarchy Tip:** Use extreme scale differences. A `display-lg` headline paired with a `body-md` description creates the high-end whitespace typical of premium health journals.

## 4. Elevation & Tonal Layering
We move beyond traditional drop shadows to create a more organic sense of depth.

*   **The Layering Principle:** Depth is achieved by stacking the surface tiers. A `surface-container-lowest` card placed on a `surface-container-low` background creates a natural lift without the need for heavy shadows.
*   **Ambient Shadows:** When a floating effect is required (e.g., a primary action card), use a shadow with a large blur (24px+) and low opacity (4%-8%). The shadow color must be a tinted version of the surface—never pure black.
*   **The "Ghost Border":** If a container requires a boundary for accessibility, use the `outline_variant` token at **15% opacity**. This creates a "whisper" of a line that defines space without cluttering the visual field.

## 5. Component Signature Styles

### Buttons: The Kinetic Pill
Buttons are the primary vehicle for the brand’s energy.
*   **Primary:** Pill-shaped (999px radius) with the signature pink gradient. These should have a subtle inner-glow (top-down white gradient at 10% opacity) to feel tactile.
*   **Secondary:** Outlined using the `primary` color or a soft `FCE4EC` fill. 
*   **States:** On hover, the gradient should shift slightly in hue; on press, the button should scale down to 98% to provide haptic feedback.

### Input Fields: Clinical Clarity
*   **Structure:** Light grey backgrounds (`surface-container`) with a `md` (1.5rem) or `full` (999px) corner radius.
*   **Focus State:** A 2px glow using the `primary_fixed` (#ffd9e4) token. The label should float and transition into the `headline-sm` font style.

### Cards & Clinical Modules
*   **The Divider Rule:** Forbid the use of horizontal divider lines in lists or cards. 
*   **Separation:** Use vertical white space (32px or 48px from the spacing scale) or subtle background-color steps to separate content chunks.
*   **Radius:** Standard cards use the `DEFAULT` (1rem) radius, while featured "AI Insights" cards can use the `lg` (2rem) radius to feel more organic and approachable.

### Specialized AI Components
*   **The Insight Pulse:** For AI-generated healthcare suggestions, use a "glass" container with a soft `primary_fixed` glow to signify that the content is dynamic and intelligent.

## 6. Do’s and Don’ts

### Do:
*   **Do** embrace generous white space. It signifies luxury and clinical cleanliness.
*   **Do** use the dark pink (`#880E4F`) for all meaningful text to maintain brand cohesion.
*   **Do** use rounded icons with a consistent stroke weight that matches the `label` font-weight.

### Don’t:
*   **Don't** use 1px solid borders to separate sections. Use tonal shifts.
*   **Don't** use pure black (#000000) for text or shadows. Use Charcoal (#333) or the brand’s deep berry tones.
*   **Don't** use sharp corners. Everything in this system should feel soft, approachable, and safe.
*   **Don't** introduce secondary accent colors like blue or green unless they are strictly for functional status (success/error).