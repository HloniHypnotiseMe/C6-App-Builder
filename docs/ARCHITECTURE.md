# Architecture

C6-App-Builder is the standalone product repository. It owns the web UI, reconnaissance adapters, project generators, tests and CI. C6Group.AiOS/C6-Os remains the wider C6 governance and capability registry.

## Current request flow
1. Browser sends a website URL or public GitHub owner/repository.
2. Flask API validates the request.
3. Website adapter performs bounded, read-only HTML metadata inspection; GitHub adapter reads public repository metadata and a bounded recursive tree.
4. UI displays findings and limitations.
5. Website export revalidates the URL and emits a Capacitor project ZIP plus a scaffold-only receipt.

## Trust boundaries
- No repository source is executed or arbitrary packages installed during reconnaissance.
- Private GitHub repositories and authenticated website content are unsupported.
- Website URL validation rejects local/private/reserved addresses, nonstandard ports and redirects.
- Generated app shell points to the supplied remote website; it is not a cloned/offline website.

## Planned adapters
- Authorised website reconstruction workflow based on the existing AI website cloner.
- Visual editing adapter based on Frappe Builder.
- Android build worker using Capacitor/Gradle in an isolated runner.
- Reverse-engineering specialist adapter based on Reverse Skill, subject to explicit authorisation and scope.
- C6 Mission Control integration for approvals, tenant context, job tracking and evidence receipts.
