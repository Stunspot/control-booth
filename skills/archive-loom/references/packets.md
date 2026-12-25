# Model-authored packet contract

Commands consume UTF-8 JSON files through `--input`. Write JSON with a serializer and actual newlines inside string values, then commit through the engine. JSON escaping is not shell escaping: pass the file path as an argument rather than interpolating a packet into shell code. Resolve output paths from the command response. Keep packets local to the requested vault or an explicitly selected working directory.

Use `task` and `catalog` to obtain current IDs, source digests, cue ranges and state. Never guess IDs or copy a digest from an unrelated example. Validate source references against the current vault. Each supplied anchor has this shape:

```json
{"source_id": "existing-source-id", "start": 10.0, "end": 18.5}
```

Timed anchors use nonnegative seconds in the imported source, with end at or after start. Untimed text uses `{ "source_id": "existing-source-id", "start": null, "end": null, "cue_id": "cue-000001" }` with a real returned cue ID. Media-only visual anchors additionally require `"evidence": "visual"` and a source with recorded duration; inspect the frame before using this label. An anchor locates supporting material, while the explanation states how it supports the interpretation.

## Complete single-source knit

| Field | Value |
|---|---|
| `source_sha256` | Current aggregate source digest returned by `task` |
| `mesh_markdown` | Complete canonical codefenced Yammerknit; the full artifact, not a filename |
| `concepts` | Concept records: `id`, `title`, `summary`, `topics`, `sigil`, `latent_function`, `anchors` |
| `relations` | Relation records: `from`, `to`, `type`, `explanation`, `anchors` |

Use safe stable slugs for concept IDs or follow the engine's returned identity. `from` and `to` must resolve to existing or newly supplied records. Every semantic relation has an intelligible explanation. Source-backed claims have source anchors. The saved mesh keeps all canonical fields even though only a subset is indexed for exploration.

## Cross-source weave

Supply `concepts` and `relations` in the same form plus `source_hashes`, a mapping of every used source ID to its current digest. Optional `title` and `mesh_markdown` preserve a complete collection-level mesh or explanation when requested. Bind all source-dependent inputs, including those reached through referenced concepts. Newly inferred edges retain their `model_inferred` origin.

Allowed relation types:

```text
explains  demonstrates  supports  contradicts  reframes  prerequisite
applies_to  analogy  cites  derived_from  personal_association
```

Keep the richer canonical bridge language in the mesh and relation explanation. Choose the closest truthful indexed relation; do not discard the bridge's effect or strategic value to fit one verb. An engine-accepted edge is a recorded interpretation, not semantic proof.

## Living question and reviewed coverage

Supply `title`, `question`, `requirements`, `coverage`, `status`, and `source_hashes` binding every source actually read, including sources reached through concept dependencies. A source-free open question may use an empty mapping. For `status: answered`, include `answer`, reviewed coverage for every requirement, and `answer_scope` (`full` or `bounded`). Any partial or missing requirement needs a bounded answer and specific `limitations`; unreviewed requirements or stale concepts prevent closure. These are declared evidence checks, not automatic evaluation of whether the answer is true. Each requirement has `id` and `title`. Each coverage record has `requirement_id`, `source_ids`, `concept_ids`, `status` and `explanation`. Coverage statuses are `supported`, `partial`, `missing` and `unreviewed`.

A `missing` row can have empty source/concept lists and a specific explanation of what was reviewed. An `unreviewed` row says no review verdict has been reached. A blank coverage list does not declare every requirement missing. The model chooses meaningful requirements and interprets evidence; the engine checks structure and binds the saved artifact to its inputs.

## Composition

Supply `kind`, `title`, `body`, `source_ids`, `concept_ids`, and `source_hashes` binding every source actually read, including sources reached through concepts or steps. Supported kinds are `comparison`, `learning-path`, `procedure`, `brief` and `source-packet`. The `body` is the complete authored artifact. Optional `steps` contain `title`, `explanation`, `source_ids` and `concept_ids` for meaningful ordered learning or procedure steps. A learning path defaults to `readiness: draft`. To declare `readiness: authored`, include `learning_goal`, `prerequisites` (say plainly when none are needed), at least one ordered step, and a substantive `practice` and `feedback` for each step. Feedback must distinguish the intended performance from its diagnosed mistake; sharing an objective name does not suffice. This qualifies the authored route’s declared structure, never learner mastery or pedagogical effectiveness. The complete current example is [worked-learning-path.json](../assets/packets/worked-learning-path.json); older fixture bytes remain preserved. Use source-backed prose and inspectable moments in the body as well as structured dependencies.

## Personal annotation

Use the `annotate` command with the target's existing ID and the owner's verbatim text. Preserve their authorship. A personal observation is not automatically a claim from the source or a model-inferred relation.

## Worked examples

`assets/packets/` contains a small synthetic corpus and complete packet examples. The sources concern work-in-progress limits and urgent-work exceptions. Their dialogue is deliberately invented for illustration; no real speaker, recording or source independence claim is implied. The example's full meshes demonstrate semantic clusters, typed bridges and a useful transfer without pretending that compact fixtures establish general management facts.

Read [example-workflow.md](example-workflow.md) before running them. The fixed locators make example identities repeatable; importing the same bytes with a different locator requires new task-derived IDs and hashes. Reuse the shapes and judgment patterns for real sources, not the example identities or conclusions.

For all source-bearing model work, a missing or stale declared digest is a rejected packet. Read the current evidence and revise the work before binding it again; a commit-time digest is not a substitute for the material the model actually used.
