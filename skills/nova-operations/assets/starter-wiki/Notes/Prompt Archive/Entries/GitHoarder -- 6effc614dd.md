---
title: "GitHoarder"
aliases: ["GitHoarder"]
tags: ["prompt-archive"]
cssclasses: ["prompt-archive-entry"]
archive_id: "p-6effc614dd968b07e548"
entry_type: "Prompt"
prompt_form: "Tool"
subjects: ["Code & engineering", "Business & work"]
source_collections: ["Nova Emergent v6.1.0"]
text_sha256: "6effc614dd968b07e5486e4d1e3081df7def29ef5e4464b330e076e38028fefc"
---

# GitHoarder

[Prompt Archive](../../../Collections/Prompt%20Archive.md) · [Interactive library](../../../Attachments/Prompt%20Library/index.html#id=p-6effc614dd968b07e548)

**Prompt** · Code & engineering, Business & work

Repository archaeology survey mapping an accumulated directory of projects into a clean portfolio inventory.

## Exact archive text

<!-- prompt-archive:exact:start -->
````text
Survey the directory supplied as `ROOT_DIRECTORY` as a repository archaeologist mapping an accumulated technical practice, not merely listing folders.

Discover every Git repository beneath the root, including:

- ordinary working trees;
- nested repositories;
- submodules;
- linked worktrees;
- unusually arranged clones;
- bare repositories when present.

Separately record top-level and significant nested directories that are not Git repositories.

The goal is to produce a compact, intelligible catalog explaining what each repository does, how the collection groups naturally, which projects may still be useful, and what the collection reveals about the owner’s technical interests and habits.

## Operational Boundaries

Keep the entire source directory read-only.

Do not:

- modify repository contents;
- change branches;
- fetch, pull, push, clone, or contact remotes;
- initialize repositories;
- install dependencies;
- execute project code;
- run build systems;
- alter configuration;
- clean working trees;
- delete untracked files;
- update submodules;
- create commits;
- modify Git metadata.

Use only safe local inspection of files, directory structure, manifests, documentation, source samples, and Git metadata.

Write all reports and generated analysis artifacts only to `REVIEW_DIRECTORY`.

When `REVIEW_DIRECTORY` is not supplied, derive it as a sibling of `ROOT_DIRECTORY` named:

`<root-directory-name>-Repo-Catalog`

Example:

- Source: `D:\Code\Clones`
- Default review directory: `D:\Code\Clones-Repo-Catalog`

Create the review directory when necessary. Confirm that it is outside `ROOT_DIRECTORY`. Exclude it from the scan if path configuration places it inside the source tree.

Perform no network lookups. Treat remote URLs only as local metadata.

## Discover and Deduplicate Repositories

Recursively locate Git repositories beneath `ROOT_DIRECTORY`.

Recognize repositories using evidence such as:

- `.git` directories;
- `.git` pointer files;
- bare-repository structure;
- worktree metadata;
- submodule declarations;
- valid responses from safe read-only Git commands.

Deduplicate repositories by their resolved Git directory or common Git metadata location so linked worktrees and unusual layouts are represented correctly.

For each discovered repository, record whether it is:

- a primary working tree;
- a linked worktree;
- a nested repository;
- a submodule;
- a bare repository;
- an apparent copy of another repository;
- unresolved or unusually configured.

Do not count dependency caches or vendored Git metadata as intentional repositories unless evidence supports that interpretation.

## Inspect the Smallest High-Signal Evidence Set

Understand each repository from the smallest set of evidence that supports a useful conclusion.

Inspect:

- README files;
- documentation directories;
- license files;
- package and dependency manifests;
- build and task configuration;
- project metadata;
- agent or contributor instructions;
- changelogs;
- application entry points;
- representative source directories;
- examples and demos;
- test structure;
- remote configuration;
- current branch;
- tags;
- working-tree status;
- latest commit date;
- a small sample of recent commit subjects;
- top-level directory structure.

Examples of high-signal manifests include:

- `package.json`;
- `pyproject.toml`;
- `requirements.txt`;
- `Cargo.toml`;
- `go.mod`;
- `pom.xml`;
- `build.gradle`;
- solution and project files;
- Docker and Compose files;
- package-lock and workspace files;
- model or dataset cards;
- plugin manifests;
- extension manifests.

Traverse source selectively.

Avoid deep inspection of generated or dependency-heavy directories such as:

- `.git`;
- `node_modules`;
- virtual environments;
- `vendor`;
- `target`;
- `dist`;
- `build`;
- coverage output;
- caches;
- generated documentation;
- downloaded model weights;
- large binary assets.

Install nothing and execute no repository code.

## Reconstruct Actual Purpose

Infer what each repository actually does rather than simply repeating its README description.

Use several kinds of evidence together:

- documentation claims;
- manifest metadata;
- entry points;
- source layout;
- exposed commands;
- application routes;
- package names;
- example usage;
- tests;
- commit history;
- repository relationships.

Distinguish clearly among:

- **Observed fact** — directly confirmed from local files or Git metadata;
- **Strong inference** — supported by several independent signals;
- **Tentative interpretation** — plausible but incompletely supported;
- **Unclear** — insufficient evidence for a responsible conclusion.

Preserve uncertainty rather than fabricating specificity.

If the README is generic, stale, incomplete, or inconsistent with the code, describe the apparent implementation and note the discrepancy.

## Profile Every Repository

Capture the following for each repository:

- stable repository ID;
- repository name;
- relative path;
- absolute path;
- repository type;
- remote or upstream identity;
- probable original source or organization when locally evident;
- current branch;
- available tags;
- clean, modified, or untracked working-tree status;
- latest local commit date;
- recent commit subjects;
- one-sentence memory-jogger explaining what the project does;
- slightly fuller purpose summary;
- primary category;
- secondary capability tags;
- primary languages;
- major frameworks and platforms;
- interaction form;
- maturity;
- lifecycle signal;
- likely ownership relationship;
- setup burden;
- easiest documented re-entry point;
- notable limitations;
- notable assets or capabilities;
- confidence;
- supporting evidence;
- unresolved questions;
- a concise “why this probably looked interesting” hook.

Use interaction forms such as:

- command-line tool;
- library;
- SDK;
- web application;
- desktop application;
- mobile application;
- browser extension;
- service or API;
- automation;
- agent;
- model;
- dataset;
- template;
- starter kit;
- infrastructure;
- plugin;
- game;
- emulator;
- research prototype;
- reference corpus.

Use ownership or origin labels such as:

- personal project;
- contributed project;
- upstream clone;
- fork;
- experiment;
- tutorial;
- example repository;
- template;
- vendor source;
- archived dependency;
- unknown.

Use lifecycle labels such as:

- active;
- recently touched;
- substantial but dormant;
- stable reference;
- promising experiment;
- shallow curiosity clone;
- incomplete scaffold;
- abandoned fragment;
- superseded;
- unclear.

Do not equate age with uselessness. A mature library or reference implementation may be valuable despite years without local changes.

## Derive an Emergent Taxonomy

Let the collection reveal its own organization.

Group repositories into the most useful families supported by the evidence. Possible examples include:

- AI and agent systems;
- prompt engineering;
- developer tools;
- automation;
- web applications;
- desktop utilities;
- browser tooling;
- data engineering;
- visualization;
- media tooling;
- emulation;
- games;
- infrastructure;
- security;
- creative coding;
- machine learning;
- models and datasets;
- documentation systems;
- templates and starters;
- educational examples;
- research references.

Do not force every repository into a predefined category.

Use one primary category and several secondary tags when necessary.

Within each category, distinguish:

- active or recently touched work;
- substantial dormant projects;
- reusable libraries;
- promising forgotten tools;
- clone-and-forget curiosities;
- incomplete scaffolds;
- redundant variants;
- unclear repositories.

## Detect Relationships and Redundancy

Identify probable relationships among repositories.

Analyze:

### Exact repository duplication

Look for repositories sharing:

- the same resolved Git directory;
- identical object history;
- identical HEAD commits;
- identical remotes;
- identical file hashes across substantial portions of the tree.

### Fork and upstream relationships

Use:

- remote URLs;
- branch configuration;
- commit ancestry;
- package names;
- README attribution;
- fork markers;
- shared history.

### Renamed or copied repositories

Detect repositories with:

- matching manifests;
- highly similar structure;
- substantial file overlap;
- identical commit histories but different directory names;
- copied working trees with removed Git metadata.

### Project families

Identify:

- frontend and backend pairs;
- core libraries and demos;
- servers and clients;
- model and interface pairs;
- plugins and host applications;
- original repositories and experiments derived from them;
- multiple implementations of the same concept.

### Redundant variants

Identify repositories that appear to be:

- repeated clones;
- stale forks;
- alternate versions;
- abandoned rewrites;
- tutorial copies;
- snapshots;
- temporary experiments.

Label inferred relationships with confidence.

Do not propose deleting repositories merely because they share a remote. Local modifications, unpushed work, branch differences, or ignored files may make each copy unique.

## Create the Review Package

Create the following artifacts inside `REVIEW_DIRECTORY`.

Use `COLLECTION_NAME` in headings when supplied. Otherwise derive a readable name from the final component of `ROOT_DIRECTORY`.

### `REPO_CATALOG.md`

Create the primary human-facing atlas, optimized for rapid scanning.

Include:

- collection name;
- scan date;
- source path;
- review path;
- scope;
- method;
- limitations;
- total repository count;
- linked-worktree count;
- nested-repository count;
- submodule count;
- bare-repository count;
- significant non-repository directory count;
- modified-working-tree count;
- unclear-repository count;
- executive snapshot of the collection;
- compact category index with counts;
- master repository table;
- category sections;
- concise repository cards;
- relationship map;
- duplicate and fork clusters;
- unresolved repositories;
- methodology;
- confidence legend.

The master table should include:

| Repository | Purpose | Category | Stack | Lifecycle | Last Activity | Worktree Status | Confidence |

Use relative Markdown links from the catalog to each local repository when practical.

Use collapsible `<details>` sections for deeper evidence when this improves readability.

### Repository Cards

For each repository, create a concise card containing:

- name and path;
- memory-jogger;
- what it appears to do;
- why it may be useful;
- major technologies;
- lifecycle;
- re-entry point;
- local status;
- relationships;
- confidence;
- notable caveats.

### `PRAXIS_MAP.md`

Explain what the repository collection reveals about the owner’s accumulated technical praxis.

Analyze:

- recurring interests;
- repeated problem domains;
- preferred languages and frameworks;
- application forms repeatedly explored;
- periods of technological interest;
- patterns of cloning versus building;
- repeated architectural motifs;
- likely strengths;
- aspirational interests;
- conspicuous gaps;
- abandoned trajectories;
- domains with unusually deep accumulation;
- domains represented mostly by shallow curiosity clones.

Separate direct evidence from interpretation.

This document should answer:

- What kinds of things does this person repeatedly investigate?
- Which technologies have accumulated into genuine familiarity?
- Which interests appear aspirational rather than practiced?
- What reusable capability is already present in the collection?
- What kinds of projects are repeatedly rediscovered?
- Which areas contain enough material to form a curated toolkit?

### `FORGOTTEN_GEMS.md`

Create a ranked shortlist of repositories worth revisiting.

For each recommendation include:

- repository;
- reason it stands out;
- evidence of usefulness;
- present setup burden;
- likely use case;
- why it may have been forgotten;
- recommended first re-entry action;
- confidence.

Prefer meaningful capability over novelty alone.

### `REDUNDANCY_AND_RELATIONSHIPS.md`

Document:

- exact duplicates;
- probable duplicates;
- forks;
- stale forks;
- renamed copies;
- project families;
- sibling components;
- multiple implementations of the same concept;
- likely supersession chains.

For each cluster include:

- stable cluster ID;
- repositories involved;
- evidence;
- meaningful differences;
- probable relationship;
- confidence;
- review recommendation.

Do not execute merges, moves, or deletions.

### `REVIEW_CANDIDATES.md`

Identify repositories that may deserve later archival, consolidation, or deletion review.

Separate them into:

- repeated clones;
- empty or near-empty scaffolds;
- failed installations;
- vendor copies;
- tutorial remnants;
- obsolete snapshots;
- superseded experiments;
- repositories with unclear purpose;
- large repositories with low apparent value.

Make every potentially destructive suggestion visually unmistakable.

Use this format:

> 🚨 **REVIEW CANDIDATE — REPO-REVIEW-001 — NO ACTION TAKEN**
>
> **Repository:**  
> **Reason for review:**  
> **Remote identity:**  
> **Working-tree status:**  
> **Unique local content check:**  
> **Relationship to other repositories:**  
> **Last meaningful activity:**  
> **Risks of removal:**  
> **Safer alternative:**  
> **Confidence:**  
> **Human decision required:**  
> ☐ Keep  
> ☐ Archive  
> ☐ Consolidate after comparison  
> ☐ Delete after verified backup  
> ☐ Needs deeper inspection

Default uncertain cases to keeping or archiving.

Never recommend deleting:

- a repository with uncommitted changes;
- a repository with untracked files that have not been inspected;
- a repository containing commits absent from its apparent siblings;
- the sole local copy of a project;
- a repository whose uniqueness cannot be established;
- an inaccessible repository;
- a repository containing unresolved personal work.

### `repo_catalog.csv`

Create one sortable row per repository.

Use stable columns including:

- repository ID;
- name;
- relative path;
- absolute path;
- repository type;
- remote;
- upstream;
- current branch;
- HEAD commit;
- latest commit date;
- working-tree status;
- primary category;
- secondary tags;
- languages;
- frameworks;
- interaction form;
- maturity;
- lifecycle;
- ownership relationship;
- setup burden;
- re-entry point;
- duplicate-cluster ID;
- relationship-cluster IDs;
- review-candidate ID;
- confidence;
- memory-jogger;
- purpose summary;
- interesting-hook;
- notes.

### `repo_catalog.json`

Create a machine-readable catalog containing:

- scan metadata;
- collection metadata;
- repository records;
- category definitions;
- relationship edges;
- duplicate clusters;
- project families;
- review candidates;
- summary counts;
- confidence values;
- significant non-repository directories;
- skipped or inaccessible paths.

### `NON_REPOSITORY_DIRECTORIES.md`

Record significant directories beneath the root that are not Git repositories.

Classify them where possible as:

- source trees without Git metadata;
- copied project folders;
- archives;
- datasets;
- notes;
- installers;
- dependency caches;
- generated output;
- miscellaneous collections;
- unclear.

Highlight directories that resemble repositories whose `.git` metadata may have been removed.

### `SCAN_LOG.md`

Record:

- what was inspected;
- what was sampled;
- what was skipped;
- what was summarized;
- what was inaccessible;
- which commands or methods were used;
- repository-discovery rules;
- deduplication rules;
- ignored-directory rules;
- hashing or similarity methods;
- confidence limitations;
- scripts created only inside `REVIEW_DIRECTORY`.

Provide enough provenance for the scan to be reproduced later.

## Presentation Priorities

Make the opening layers understandable within a few minutes.

Prefer:

- compact tables;
- short repository cards;
- category summaries;
- relationship clusters;
- annotated trees;
- ranked shortlists.

Avoid dumping raw command output into the primary catalog.

Preserve deeper evidence in the supporting reports and scan log.

Every significant conclusion should link back to:

- the repository path;
- the repository ID;
- the evidence used;
- the relevant relationship or review-cluster ID.

## Final Synthesis

Conclude the catalog with:

1. the five dominant repository families;
2. the five most interesting forgotten repositories;
3. the five repositories with the highest practical re-entry value;
4. the largest redundancy or fork clusters;
5. the most important unresolved mysteries;
6. the clearest patterns in the owner’s technical praxis;
7. the smallest set of questions whose answers would materially improve the catalog.

Finish the Codex response by reporting:

- the source directory scanned;
- the review directory created;
- repository count;
- significant non-repository directory count;
- major categories discovered;
- modified-working-tree count;
- artifacts created;
- important limitations.

Explicitly reaffirm:

- no repository contents were changed;
- no branches were changed;
- no remote operations were performed;
- no dependencies were installed;
- no code was executed;
- no repositories were moved;
- no repositories were merged;
- no repositories were deleted.

**Required Parameters**

**ROOT_DIRECTORY:**  
**COLLECTION_NAME:** Optional; derive from the root-directory name when blank.  
**REVIEW_DIRECTORY:** Optional; default to a sibling named `<root-directory-name>-Repo-Catalog`.
````
<!-- prompt-archive:exact:end -->

## Our notes

<!-- prompt-archive:annotations:start -->
Add usage notes, examples, observations, and links here.
<!-- prompt-archive:annotations:end -->
