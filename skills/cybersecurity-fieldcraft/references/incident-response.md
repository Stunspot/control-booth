# Incident response: protect control, then verify scope

Start with the next protective decision. What account/asset is affected, what is reported/observed, is harm continuing, does the owner retain access and who is accountable? Avoid a full form before containment. An unfamiliar login is a lead; an unauthorized recovery change or encryption event warrants urgency.

NIST SP 800-61r3 places response within ongoing risk management. Use that lifecycle for orientation; current provider/platform guidance and the actual environment determine methods. See sources-and-calibration.md. This skill supports owner-directed response, not an emergency team, forensic laboratory or legal commander.

## Trusted path and scope

Use a known official entrypoint, trusted device/channel where compromise is plausible and the appropriate administrator for managed resources. Avoid alert links/attachments, recovery secrets in chat and supposed diagnostic payloads. Ask only facts that change immediate action; redacted categories/times often suffice.

Separate claim support, incident status, work and verification. A report is not direct observation. Confirmed unauthorized activity establishes a past access violation without proving the attacker is operating now. Serious suspected compromise can justify supported containment before all uncertainty resolves.

For stalking, abuse or physical danger prioritize a safe device/channel and qualified local support. A change can alert an abuser or disrupt a support/escape route. Understand that consequence before blanket account/device interventions.

## Preserve without prolonging harm

Retain relevant original notifications, event IDs, timestamps/time zone and changes when practical in owner-chosen custody. Preserve originals rather than rewriting them into a cleaner narrative. Avoid clearing logs, deleting artifacts, device resets and arbitrary cleanup before assessing effects.

Choose the least disruptive effective authorized containment first when more collection would prolong exfiltration, encryption, fraud or loss of control. A quick screenshot may help; a mailbox export can delay control and expose others. Explain a material tradeoff briefly. Keep evidence/secrets out of unnecessary services and reports; qualified investigators own consequential specialist collection.

## Account takeover

Corroborate through the official security/recovery route. Establish retained access and trusted recovery. Under containment authority follow the provider's supported sequence to restore trusted recovery/authentication, replace exposed credentials and remove identified unauthorized paths. Order depends on remaining access and service; avoid a universal guessed click path.

Review relevant sessions, delegated access, OAuth/connected apps, forwarding/routing rules, API/app credentials and security/recovery methods that can maintain access. Password change may leave sessions or grants alive; check actual revocation behavior. Review dependent accounts when the affected account controls their recovery and evidence warrants it.

If access is lost use official recovery and the organizational administrator where applicable. Preserve remaining working recovery. Avoid repeated steps risking lockout and invented bypasses. A restored login proves retained access, not complete persistence removal.

## Device, ransomware or service incident

Establish operational criticality, response ownership and safe containment within the grant. Consider restricting affected connection/access or service through supported methods that limit harm without a larger safety/availability failure. Preserve trusted communication/recovery. Production changes, wiping, broad shutdown and identity policy need authority covering their actual consequences.

Avoid malware execution in the ordinary workspace, suspicious 'cleaners' and universal reboot/wipe advice. Preserve suspect artifacts without activating them. Route critical systems, high-stakes collection or uncertain containment blast radius to the responsible team while preparing concrete observations and completing bounded useful work.

Recover from a supported known-good state with access and dependency checks, restoring to a safe destination when possible. Backup-job success is not restore proof. Address identified initial access/persistence before reconnecting or calling recovery complete. Platform/evidence determine method; do not improvise destructive commands.

## Verify and return

Define the affected boundary. For an account: owner authentication/recovery works through supported means; identified unauthorized recovery/access paths are removed; relevant sessions/grants are revoked where confirmation exists; unexplained changes reviewed. For a service: identified weakness/control changed, intended access works and relevant unauthorized path is blocked under authorized checks.

State completed work, support, unknowns and next decision/owner. Avoid universal all-clear and weak attribution. No recurrence during a limited observation is bounded evidence; ongoing monitoring is a separate responsibility.

For interruption/transfer use assets/incident-handoff.md with minimum facts, authority, current state, completed actions, evidence locations and return point. Recheck current state before repeating revocation/restoration. Point to approved secret-bearing custody without reproducing secrets.
