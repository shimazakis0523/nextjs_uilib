# AGENTS.md

## Cursor Cloud specific instructions

This is a single-service **Next.js 15** (App Router) frontend component-library/template (`frontendtemplate`). Pure client-side; there is **no backend, database, or external service**, and no environment variables are required to run or test it (the `NEXT_PUBLIC_API_URL` mentioned in the README is not referenced anywhere in the code).

### Services
Only one: the Next.js server. Standard scripts are in `package.json` (`dev`, `build`, `start`, `lint`). Package manager is **npm** (only `package-lock.json` present).

- Dev server: `npm run dev` (uses Turbopack) → serves on `http://localhost:3000`.
- The root route `/` redirects to `/button`. Each route under `src/app/` is a demo page for a component category. The most complete end-to-end flow is the user-registration sample at `/samples/user-registration` (form fill → confirmation dialog → result page).

### Non-obvious notes
- `next lint` exits 0 but emits two `react-hooks/exhaustive-deps` **warnings** (in `InputField.tsx` and `TextArea.tsx`). These are pre-existing and not build-blocking.
- There are two Next config files (`next.config.mjs` and `next.config.ts`). Next.js uses `next.config.ts`; both are effectively empty/default.
