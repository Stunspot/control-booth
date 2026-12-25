# Keep the work that appears while a save is waiting

This fictional decision record illustrates interaction design. It is neither observed user research nor a claim that a product or model has implemented the behavior. Its scope is one local record workspace with delayed saving, packet replacement and refresh. The authoritative backend contract must be confirmed before implementation.

## A short save with an honest pending state

The person corrects record A and presses Save. The submitted text is a snapshot. They must be able to tell whether the form is still editable and what a later “Saved” message means.

For a short, normally local save, choose scoped serialization: retain the entered values visibly, show “Saving record A,” and temporarily prevent the conflicting fields and actions from changing that form. Keep a useful status and any supported cancellation outside the blocked region; unrelated browsing may remain available if its state is independent. On success, show the acknowledged record and restore a logical focus target. On error, leave the values in place, explain the known failure and offer Retry. A disabled Save button alone would invite edits the completion could erase.

If latency makes continued editing valuable, choose a different explicit contract: save snapshot A1 while edits become draft A2. Completion acknowledges A1 and leaves A2 visible as unsaved work. It must not close the editor as though A2 were saved. This alternative requires a clear draft location and conflict behavior; the designer cannot promise it by merely leaving fields enabled.

The handoff names which region is protected, which actions remain available, the messages and focus destination, and whether the save acknowledgement is authoritative. The implementation mechanism belongs to engineering. If cancellation cannot establish whether the backend committed, show “Save outcome not yet confirmed” and provide reconciliation; do not relabel it “Changes discarded.”

## Replacement that does not inherit yesterday's permission

Packet B is loading while A is open. For a longer load, stage B separately and keep A's work available. The status says “Preparing packet B”; successful preparation offers Apply B rather than silently changing the current record.

When the person applies B, resolve A's current unapplied work. Offer a supported preservation route or a clearly described discard choice. A choice made before the load cannot cover a paragraph typed during the wait. If the choice or validation itself waits, changes to the target or draft require preservation or a current decision. Cancelling preparation leaves A intact, and selecting B again must remain usable without a different filename or a restart.

An editor opened for A stays an A draft. When B becomes current, preserve that draft in an identified place, or resolve and close it; its Apply action cannot target B by accident. If retaining drafts is outside the product's storage contract, design an explicit save/export/discard route rather than inventing background retention. Product privacy and retention authority remain with their owner.

## Refresh must tell the truth about the current record

An old refresh started before A's successful save. When it finishes, its older snapshot cannot erase A's newer visible value while the interface continues to claim “Saved.” Keep the newer view, obtain a current snapshot, or explicitly mark a stale view with a recovery route. Distinguish a display refresh from changing the authoritative record; surviving backend data does not make a misleading catalog harmless.

## Make the handoff decidable

The builder receives an interaction contract: pending status refers to the right operation; conflicting actions follow the selected policy for its complete lifetime; newer drafts remain under their own record; Cancel has a stated effect; success identifies what committed; failure leaves a usable retry; the displayed state does not silently regress. These are consequences to implement, not prescribed APIs or a required global lock.

At design fidelity, walk the short-save and continued-edit alternatives and choose against actual latency, consequence and recoverability. At implementation fidelity, operate the affected controls while work is pending and follow cancel/failure through return to useful work. A static annotation cannot establish that a disabled region really blocks keyboard input. The verifier owns deterministic scheduling, assertion design and evidence strength; the designer owns a coherent answer to what should happen.
