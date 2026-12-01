# Product Roadmap

## Wave 0 — Standalone foundation
- [x] Flask UI/API and health endpoint
- [x] Public website metadata reconnaissance
- [x] Public GitHub metadata/tree reconnaissance
- [x] Capacitor Android wrapper ZIP generator
- [x] Build receipt with scaffold-only status
- [x] Regression tests and CI

## Wave 1 — Product hardening
- [ ] Durable job records and structured audit events
- [ ] Explicit user/tenant/project boundaries
- [ ] Rate limits, CSRF protection and production deployment configuration
- [ ] Security tests for DNS rebinding and URL edge cases
- [ ] Target ownership/authorisation declaration

## Wave 2 — Website-to-app intelligence
- [ ] Sandboxed browser capture and visual/interaction evidence
- [ ] AI website reconstruction as a human-approved workflow
- [ ] Source project import and deterministic build manifests
- [ ] Responsive, accessibility and functional QA reports

## Wave 3 — Native build workers
- [ ] Isolated Android build worker with pinned dependencies
- [ ] APK/AAB compilation, signing external to source control, and artifact provenance
- [ ] Device/emulator test matrix and release evidence
- [ ] iOS build worker on macOS with real-device verification

## Wave 4 — C6 ecosystem integration
- [ ] Mission Control adapter with approval hash, tenant, permissions and evidence receipts
- [ ] Authenticated C6 identity/billing/API contracts
- [ ] Capability registry sync without making C6-Os a runtime dependency
- [ ] Release approval and deployment adapters

A source repository being catalogued does not mean its adapter is implemented. Each adapter requires code, tests, security review and operational evidence.
