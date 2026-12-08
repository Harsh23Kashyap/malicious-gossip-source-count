# website

Static run viewer for the 40 sealed seed pairs. `npm ci`, then `npm run build` (projects results/extension/runs.jsonl into public/data.json and builds dist/), `npm run check` (projection check against the runs), `npm run preview` (127.0.0.1). `python3 tools/check_export.py <export.json>` checks a JSON export from the page. Base path: SITE_BASE (default ./). Design notes: UI-SPEC.md.
