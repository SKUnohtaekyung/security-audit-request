# Stack adaptations

Select only stacks identified in actual runtime paths. Combine with the control index, and name version/effective environment. If missing here, derive comparable evidence from official docs for the actual version and preserve gaps as UNVERIFIED.

## Supabase

For DB-01/AUTHZ-02 review migrations, actual schema/API exposure, grants, RLS predicates (including WITH CHECK), SELECT/INSERT/UPDATE/DELETE separately across anon/authenticated/service and tenant roles, views, RPC and SECURITY DEFINER ownership/search path, Realtime and Storage. Match browser publishable/anon keys to low-privilege behavior. Server secret/service-role credentials can bypass RLS and require strict separation, including bundles and previews. Record two distinct credential dispositions. A documented publishable/legacy anon key intended for frontend use does not by itself constitute a secret leak. An exposed secret/service-role key is a separate finding regardless of successful RLS behavior under a signed-in user's token. Redact all values. For each CRUD row record route, API key class, whether a user JWT supplied the effective identity, effective DB role, grant, policy and evidence for ordinary allowed and cross-tenant denied outcomes. Record intentional operation denials separately from missing verification. Do not infer the effective role from client initialization or a key prefix alone. Check account provider project boundaries, redirects, token setting, Edge Functions, signed URLs and unauthorized operations with vetted isolated policy tests where available. Local schema and provider docs cannot prove hosted enforcement.

## Firebase

For DB-01/STORAGE-01 distinguish Firestore, Realtime DB and Cloud Storage rule sets, default access and queries compatible with rules. Review Firebase Auth UID/claims lifecycle and custom claim writer, residual test-mode rules, Hosting settings, environment project separation, Cloud Functions auth/quotas and Admin SDK/IAM bypass path. Treat App Check as a separate app-origin control; authenticate users and enforce resource rules independently. Use trusted emulator tests with isolated config and synthetic identities if available; version and compare deployed rules. Web client configuration is normally public; protect service account private keys and functions config.

## Next.js / React / Vite

For SECRET-01/INPUT-01/AUTHZ-01 inspect public env prefixes (NEXT_PUBLIC_, VITE_), builds, Server Actions and routes, server-only data access, serialization/hydration, middleware matcher, UI-only guards and framework escapes. Verify permissions at authoritative operations. Check unsafe rendering sinks, third-party scripts, version-specific advisories, generated source maps/errors, safe redirects, SSR/SSG/ISR caching, CDN/auth partitioning and Preview/environments. React/Vite client side checks cannot authorize a server operation.

## Node.js / Express / NestJS

Review actual middleware/guard order and bindings, router exceptions, DTO coercion, CORS/cookies/CSRF, forwarded proxy trust, header limits, upload/stream parser bounds, log/error middleware, lockfile and package lifecycle scripts. Check role metadata for protected paths, URL/timeout behavior, unsafe object merging, child process boundaries and SSRF restrictions. See AUTHZ-03, SESSION-01, AUTHN-06, INPUT-02, INPUT-03, API-03, INFRA-03–05 and OPS-03 for binding/projection, error paths, GraphQL/WS and process privileges.

## Python / Django / FastAPI / Flask

Review effective deployment settings, DEBUG/ALLOWED_HOSTS, proxy/CSRF/cookie settings, auth dependencies/decorators and router-level defaults, ORM versus raw queries, subprocess/template/file contexts, validation models, unsafe deserialization and package resolution. Check CORS, admin binding, upload bounds, safe egress, worker role permissions and production secret isolation. See AUTHZ-01/02, INPUT-03, API-01/04, INFRA-03 and SUPPLY-01. Match ASGI/WSGI and worker proxy assumptions to deployed config. Apply Django settings guidance only to Django.

## Android / iOS / React Native / Flutter / PWA

Review merged release manifests/entitlements, network security/ATS, release signing, secure storage wrapper and backups, deep links/origins/permissions, bridge and navigation, and backend identity/policy. Check WebView bridges/navigation, app-store distribution settings, native transitive dependencies, device privacy and log exposure. For PWA inspect Service Worker cache rules, offline data across logout/version changes and scope. Use MASVS and MASTG for mobile evidence; use resilience or pinning proportionately according to documented risk.

## Cloud / serverless / Vercel / Cloudflare / AWS

Bind INFRA-01–05, SECRET-01, SUPPLY-02 and OPS to the actual account/environment statically or using authorized existing evidence. Consider IAM, metadata, egress, ingress/private networking, timeout/concurrency/cost, build tokens and function identity and invocation auth, production vs Preview secrets and access, storage policies, DB network ACLs, dependency timeouts/failure handling, proxy/CDN auth/cache key, DNS ownership, backup and alerting. IaC alone may lack deployment drift evidence. Use that platform's exact official control and revision rather than inferring defaults from another platform.
