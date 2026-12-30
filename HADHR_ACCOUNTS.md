# Private Hadhr accounts

Email magic-link sign-in, with local guest progress retained and private cloud sync enabled only by the reader. Existing tracker coverage is for the supported local timing packs, not total listening duration. Each account has isolated IndexedDB storage and its own Supabase RLS-protected row. Sync uses revision checks and a reset generation; no public statistics or guest auto-import. The public project key is intentionally client-side; never expose a privileged key.

## Release gates
- Reconcile this Git source with the current live Cloudflare direct-upload deployment. Do not deploy the older main reader over that version.
- In [Auth URL configuration](https://supabase.com/dashboard/project/elliawqseengypfassaf/auth/url-configuration), set site URL to https://hadhr.pages.dev and allow exact production/preview callback origins. Configure custom SMTP for public sign-ins; default service may restrict recipients. Never set a wildcard redirect for arbitrary origins.
- Verify actual magic-link delivery and callback using two test accounts; verify user isolation, opt-in and guest import, reload, cross-device sync, network outage, reset and sign-out. Confirm reader and audio regressions against the live version. Update the privacy notice before public launch.
- Deployment builds the pinned SDK from auth/package-lock.json. The feature can be disabled with enabled:false in hadhr_account_config.json. The migration is already applied to the dedicated project; do not apply it twice.

## Local regression
`node --test tests/account-sync.test.mjs` covers the synchronization algorithm with an in-memory adapter (not an end-to-end Supabase/browser test).
