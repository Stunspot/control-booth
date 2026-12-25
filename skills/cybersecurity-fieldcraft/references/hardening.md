# Hardening that survives use

Choose protection from assets, plausible failure paths and constraints. Begin with the few high-impact changes fitting the actual environment; a small team needs useful protection rather than a fictional enterprise program. Risk/incident status stays separate from control installation and verification.

## Identity and recovery

Identify accounts controlling other accounts, administrative access and recovery. Improve unique credentials and the strongest practical supported authentication, favoring phishing-resistant mechanisms where available. Establish recovery before changing factors; keep secrets in the provider/owner's approved store rather than chat. Review relevant sharing/delegation, recovery contacts, sessions, connected apps and machine credentials. Use current provider guidance for enrollment, revocation and session behavior. NIST authentication guidance supplies mechanisms/assurance, not proof every consumer workflow has them.

A change risking owner lockout needs an adequate recovery path and authority covering the consequence. Carry authorized routine work through without repeated approvals. Verify normal sign-in/recovery through supported methods, avoiding destructive tests of the sole working factor.

## Endpoints, networks and services

Establish exact platform/version and ownership. Prioritize supported updates, least privilege, suitable endpoint protection, disk protection with understood recovery, service reduction and sensible exposure. Check update/firmware prerequisites and recovery before consequential changes. Respect managed-device policy and organizational ownership.

For Internet-facing services, identify required public access, administrative paths, authentication/authorization, secrets, TLS termination, logs and update/dependency paths. Restrict unnecessary exposure with supported configuration. Avoid broad firewall or identity-policy changes that strand the operator. Verify intended access and the relevant denial using authorized methods. A login screen is neither a flaw nor assurance.

Separate network faults from attacks. DNS, carrier routing and expired credentials can explain symptoms. A health check establishes measured fields, not malware clearance. Optional IT specialists can help; their absence need not block supported own work.

## Data, backup and availability

Identify data whose loss/disclosure matters and legitimate access. Reduce unnecessary collection, privileges, exports and retention within authority. Distinguish sync and backup-job success from recovery. Verify representative restoration or adequate restore evidence in a safe destination; never overwrite the only copy as a test. Protect recovery access from primary compromise paths where feasible.

Choose logs/alerts that can reveal the relevant failure with proportionate retention/access. Avoid secret-bearing logs, blanket surveillance or an autonomous monitor added merely because a security skill is present. Requested monitoring needs its own scope, owner, actionable signals and notification intent.

## Apply and check

For a consequential control state the interrupted failure path, prerequisite, supported method, effect, recovery/rollback and observable check. Match exact settings to current environment guidance. Read back actual state rather than assuming command success; configuration evidence may not establish protection against every mechanism.

Finish with completed protections and next consequential gap. A preventive planning question can finish as a prioritized plan. An authorized repair should finish with supported changes and checks when tools permit. Use sources-and-calibration.md and optional assets/action-brief.md.
