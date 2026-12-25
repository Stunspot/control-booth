# Product objects, navigation, task flow, and state

## Model the interface before the screens

Choose the model that fits the work. For a task-oriented flow, define the primary loop as a change in user state rather than a sequence of pages. For a workspace, tool, or information product, define the core objects, their relationships, the operations users perform on them, and how people move among overview, working, comparison, and detail contexts.

Record what is relevant:

- Actor, role, expertise, and context.
- Trigger, goal, completion signal, and re-entry point.
- Core objects, relationships, and source of truth.
- Preconditions, permissions, dependencies, and system boundaries.
- Information needed before acting and data changed by the action.
- Navigation, workspace, window, pane, history, or selection model.
- System responses and external touchpoints.
- Failure consequence, cancellation, undo, recovery, and resumption.

Create separate paths when roles, permissions, objects, or consequences differ. Do not hide backstage policy or service dependencies inside vague UI notes.

## Shape the information architecture

Inventory the objects, actions, concepts, and decisions in the requested scope. Group by user task and mental model rather than by the organization's departments or database tables. Use user language unless a technical term is necessary and taught.

For each information element, decide:

- When it becomes necessary.
- What decision or action it supports.
- Its source of truth.
- Whether it is editable, sensitive, time-dependent, or uncertain.
- Its priority across relevant windows, layouts, devices, and modes.
- What can be deferred, summarized, pinned, compared, or progressively disclosed.

Test labels against expected meaning and destination. Treat menus, commands, tabs, navigation, search, filtering, sorting, breadcrumbs, outlines, panes, headings, history, and cross-links as parts of one findability system when the platform uses them.

## Build the state graph

Describe every consequential node with:

| Field | Question |
| --- | --- |
| Trigger | What action, event, or condition enters the state? |
| Visible state | What does the user perceive and understand? |
| Available actions | What can each role and input mode do now? |
| System behavior | What validates, saves, loads, sends, computes, or changes? |
| Feedback | How are progress, success, delay, or failure communicated? |
| Exit | What state follows each action? |
| Recovery | How can the user correct, undo, retry, cancel, backtrack, or resume? |
| Evidence | What supports this behavior or marks it assumed? |

Include relevant initial, empty, loading, progressive, partial, success, validation-error, system-error, offline, stale, unauthorized, unavailable, interrupted, duplicate, destructive-confirmation, undo, cancellation, and recovery states. Add capacity, waitlist, time-zone, session-expiry, concurrency, autosave, conflict, multi-window, device-permission, or AI-streaming states when the product needs them.

Model focus, selection, announcements, preserved input, saved state, history, and retry behavior where state changes affect accessibility, orientation, or data loss.

## Own the operation while the user can act again

When a load, save, replacement or other operation can finish after the next user action, design its lifetime across states. Name the workspace and object it belongs to, the draft or revision it carries, the result it may replace, and what makes that result current. Include ordinary local files and forms; distributed collaboration is not a prerequisite. An unapplied editor is user work even before it enters the saved model.

Choose the interaction contract at the consequence, not at the spinner. For a short operation, temporarily preventing conflicting actions may be clearest: identify the affected fields, navigation and commands, keep unrelated work available, explain the wait, and restore interaction when the operation settles. Disabling only Submit while editable fields will later disappear is not a coherent save contract. For longer work, let the user continue with a preserved draft or snapshot and resolve conflicting completion explicitly. A staged result can wait for Apply. Choose from the product's context; a global lock or extra confirmation is not a universal default.

Carry that decision through every consequential wait, including reading, validation, confirmation, persistence and response handling. A discard choice covers the work the person could assess then. If newer work or a different target appears before commit, preserve it or obtain a current choice; silence cannot extend an old choice to unseen edits. An editor opened for one record must remain bound to that record, survive under a clear draft location, or close through an explicit preservation/discard decision. Navigation must not quietly transfer its Apply action to the newly selected record.

Specify what Cancel actually stops. Dismissal, abandoning a local result, requesting an external stop and undoing a committed effect are different actions. A cancelled or superseded local operation must stay ineligible to replace successor work even if its computation finishes. If an external save may already have committed, say that its outcome is pending or unknown and reconcile with the authoritative state; do not promise rollback from a closed dialog. Preserve a findable retry or return route, including choosing the same file again, with the state and duplication consequences made clear.

Make operation status perceivable without losing orientation. Name the target and action when ambiguity matters, keep appropriate cancellation/recovery outside any blocked region, preserve or deliberately restore focus, and announce meaningful changes through the target platform. “Saved” describes the acknowledged revision, not every later keystroke. An older read must not silently replace a newer current view after a successful mutation; retain the newer state or explicitly show staleness and recover. Distinguish draft, submitted snapshot, accepted record and displayed snapshot wherever the distinction changes the user's next action.

Put these decisions into the existing state/interaction artifact only when the scope exposes the overlap. Hand off the user-visible behavior, ownership, consequence and unresolved backend guarantee; let engineering choose the mechanism and verification select the smallest discriminating interleaving. For a situated tradeoff, read [the pending-edit design example](../examples/pending-edit/design-decision.md). A specification establishes intended behavior; implementation claims still require observing the actual affected controls and recovery path.

## Design platform adaptation as behavior

Do not shrink a desktop composition and call it mobile, stretch a phone layout into a workbench, or force web navigation onto a native application. For each supported platform, device class, window state, orientation, and input context, decide what:

- Remains visible.
- Reflows, docks, moves, or changes order.
- Collapses behind an understandable control.
- Becomes a summary with a path to detail.
- Uses a different interaction because hover, pointer precision, keyboard, touch, controller, voice, space, or motion is absent.
- Persists across resize, backgrounding, restart, or navigation.
- Must never disappear because it controls safety, status, orientation, or completion.

Use content extremes, system text scaling, zoom, localization, long names, large values, orientation changes, small windows, and input-mode changes to expose false assumptions. Preserve task continuity when presentation changes.

## Balance expert efficiency and inclusion

Do not equate density with failure or simplification with accessibility. For expert workflows:

1. Identify frequent and high-consequence tasks.
2. Preserve useful batch actions, shortcuts, command surfaces, saved views, compact modes, spatial relationships, and learned layouts.
3. Repair semantics, grouping, focus, labels, error recovery, discoverability, and keyboard operation.
4. Progressively disclose rare or dangerous actions rather than frequent expert controls.
5. Use role-, task-, and window-sensitive density instead of one universal simplified view.
6. Evaluate both expert performance and accessible completion.

Reject a simplification that improves screenshot neatness while increasing task time, error, loss of control, or navigation burden. Reject an efficiency defense that depends on inaccessible custom interaction or memorized workarounds.

## Compare consequential structures

Generate alternatives that change task sequence, information timing, navigation, object relationships, control model, recovery, or system cost—not superficial colorways. For each option, record user benefit, business effect, accessibility consequence, platform fit, technical dependency, failure mode, reversibility, and evidence gap.

Select against the primary task or loop, user consequence, evidence quality, severity, reversibility, platform conventions, and system-wide learning. Preserve rejected structures and the condition that would justify reconsidering them.

## Check coherence before creation

Confirm that every critical state has a trigger, perceivable status, permitted actions, feedback, exit, and recovery. Confirm that implementation does not need to invent object relationships, navigation, permissions, validation, error behavior, platform adaptation, input behavior, or cancellation. Stop polishing until those gaps are resolved or explicitly assumed.
## Make durability and synchronization legible

For offline or collaborative editing, distinguish saved locally, acknowledged remotely, and reflected in the current derived view. A single green sync icon cannot prove all three. Preserve the workspace/object identity across restart and migration; test identical object IDs under different workspaces and reconnecting replicas in both orders. Let the existing owner/generation contract govern promotion of a draft. CRDT convergence settles replica structure, while authority, supersession and forgetting retain their own semantics.

Test interrupted acknowledgement, process restart, stale promotion and a reconnect after forgetting before promising loss-free collaboration. This is a source-inspired acceptance lens, not a new memory implementation. Source: AppFlowy-Collab disk restore/migration tests at `4dfccefb9e4fd35240107b93fb4b5966295b452e` (AGPL-3.0), inspected 2026-09-07; no source code copied.

## Make a collection usable without prior vocabulary

For a library, archive, course catalog, documentation system or knowledge workspace, separate four entry intentions: retrieve a known item; browse a known subject; learn what subjects exist; encounter useful unfamiliar material. Search serves only part of that work. Give each supported intention an intelligible route from the real landing page.

Expose the collection's scope in literal language, meaningful subject shelves with counts, introductions to curated collections, preview information sufficient to choose, and related items with a stated relationship. Distinguish chronological intake from conceptual organization. Offer a controlled exploratory sample or neighboring subject without making random order the sole discovery mechanism. Keep technical/internal tags out of the public taxonomy unless they help the user choose.

For sequenced learning, show domain, audience, prerequisites, intended capability, numbered modules/lessons, starting action, position and next action. A collection membership is not a curriculum. A witty title can accompany a literal concept label; it cannot carry the only explanation. Say whether a mark means viewed, practiced, self-reported understanding or demonstrated performance. Preserve skip and revisit without falsely awarding mastery.

Inspect landing, overview, results, preview, detail, related material and resume as one navigable system. Every material edge needs an intelligible label, correct destination, return route, preserved context and recoverable failure. Deep links need enough orientation to identify the product and return to its overview. Retain filters, sort and position on return; make unsaved work and local-versus-remote save state explicit.
