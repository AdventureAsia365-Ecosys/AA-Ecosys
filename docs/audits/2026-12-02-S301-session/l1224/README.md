# l1224 — no Adventure Asia marks or gold on agency pages (local evidence)

Production build of the TripPlanner branch `fix/aa-1224-agency-neutral-brand` (`next start`), with a fake browse API
serving one synthetic agency `audit-atlas-hearth` ("Atlas & Hearth (Audit)", theme `{}`: no brand colour, as on Dev).
Not the Dev site: the live check runs after deploy.

| Shot | What it shows |
|---|---|
| `hearth-plan-1440-light.png`, `-dark.png` | Planner: slate accent (active tab, step badge), band label slate grey, no gold |
| `hearth-privacy-1440-light.png`, `-dark.png` | Agency legal page: title band without the mountain motif |
| `hearth-404-1440-light.png`, `-dark.png` | Agency 404: slate button, icon badge and dashed border |
| `favicons.png` | AA's own icon (AA pages only) next to the new agency icons (initial on the agency accent; slate without a theme) |

Measured in the browser on all six captures: `--aa-accent` `#35495e` light / `#5d6d7e` dark, `--tp-band-accent`
`#86929e` / `#72808e`, favicon an inline SVG data URL (never `/icon.svg`), no mountain path in the DOM, no gold
background on any link or button.
