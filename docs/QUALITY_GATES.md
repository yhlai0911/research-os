# Quality gates

## Skill gate

Every skill must satisfy:

- official initializer provenance;
- exact catalog name and description;
- correct invocation policy;
- one distinct leading concept;
- checkable and exhaustive completion criteria;
- explicit partial, blocked, or stop branches;
- no TODO, empty resource directory, or local README;
- direct, conditional pointers to one-level references;
- config-first canonical-path resolution for every workspace skill;
- one resolved-context Artifact index for current pointers and task outcomes;
- a fresh-agent success case, near-miss, and blocked case.
- an entry in the pinned upstream port map when it implements a retained Matt mechanism.
- a deterministic shared packet when several review contexts must inspect the same revision;
- a recovery path, not only a stop state, when the skill claims to resolve canonical conflicts.

## Repository gate

Run:

```bash
uv run python scripts/sync_catalog.py --check
uv run python scripts/applications.py index
uv run python scripts/validate_repository.py
uv run pytest
```

The catalog, generated metadata, docs, project version, and discovered skill directories must agree exactly.

The Matt port map must name the pinned upstream commit, contain exactly the 41 upstream skills in that commit once each, point every retained mechanism to an existing Research OS skill, and give an explicit reason for every rejected domain-specific behavior.

## Application and specialist review

The [application contract](APPLICATIONS.zh-TW.md) applies equally to bundled and community packages. Each release candidate must demonstrate these checks.

1. Validate the skill identity, version, exact core compatibility, dependencies, stage practices, source guidance, check IDs and local specialist guides. Regenerate the bundled discovery index only for changes to bundled metadata or core inventory.
2. Test a positive trigger, near miss, mixed domain and method, missing requirement, and a changed file after binding. A generic path cannot waive a matched professional requirement. Independent application receipts must coexist with the core.
3. Verify a portable third-party round trip in a fresh target. Confirm that discovery, validation and installation leave application scripts unexecuted. Reject archive paths outside the declared package, mismatched checksums, shadowing, symlinks, and unfinished drafts. Review the content and sharing rights before use.
4. For an academic deliverable, map each required criterion to evidence and a reproducible retest. Require an independent specialist to check the frozen work, state objections and specify evidence that would reverse the verdict. A valid manifest, successful installation, page count or rubric score cannot establish scholarly adequacy.

The automated contract and interoperability checks are in `tests/test_app_ecosystem.py`. Separate expert review establishes substantive quality.

## Research artifact gate

An artifact is complete only when:

1. its inputs and provenance are named;
2. decisions are distinguished from discovered facts;
3. unsupported claims carry a non-verified status;
4. completion follows current readback;
5. a falsifier, rival, or failure branch is recorded where applicable;
6. the artifact points to its source of truth instead of copying it.
7. the output profile does not upgrade planned work into executed results.

## Release gate

A release ZIP must be produced from a clean committed source tree. The archive is deterministic, contains `MANIFEST.sha256`, and has an external SHA-256 sidecar plus a receipt naming the source commit and file count.

Build releases on a POSIX platform with descriptor-relative `os.open`, `O_NOFOLLOW`, `O_DIRECTORY`, and `O_NONBLOCK` support (for example, Linux or macOS). Packaging fails closed when these primitives are unavailable; it does not fall back to following symlinks. This restriction applies to release creation, not to reading or installing an existing release.

The inventory starts from tracked regular files and explicitly applies repository `.gitignore` rules, including to files already tracked. Global Git excludes and `.git/info/exclude` do not affect the archive. Credential-like paths fail the release before artifact filtering; generated caches, backups, renders, and old release outputs are excluded. Filename checks are not a full secret-content scanner. Symlinks, submodules, unresolved index entries, missing source files, and unsafe manifest paths are rejected. Source changes detected during packaging prevent publication, and temporary output files use unique, exclusive creation.

Before release, forward evaluations run the public prompts against fresh agents in isolated workspaces. At minimum they cover a vague seed, an imported equation or method, an existing design, a blocked novelty or data premise, and a manuscript request without results.

## Codex installation gate

The public installation path must:

1. identify the 44 core skills and distinguish separately installed applications,
2. default to `$CODEX_HOME/skills` or `~/.codex/skills` without a placeholder;
3. fail before writing when any destination or ownership marker conflicts;
4. install every catalogued `SKILL.md` and `agents/openai.yaml`;
5. write a source-commit and per-skill-hash receipt;
6. pass `uv run python scripts/verify_install.py`;
7. document the actual target and current host refresh/discovery procedure; never use a turn change or installed-file check as native loading evidence;
8. avoid claiming that a Claude plugin manifest proves Codex installation.

## Claude Code installation gate

The Claude Code installation path must:

1. target either `~/.claude/skills` or an explicit project `.claude/skills`;
2. generate invocation frontmatter from catalog metadata without changing source `SKILL.md`;
3. disable model invocation for every user-only skill;
4. hide every model-only skill from the user command menu;
5. reject symlink mode because generated files differ from source;
6. preserve the same all-target conflict preflight and rollback behavior;
7. record both source and installed hashes with `harness: claude-code`;
8. pass `uv run python scripts/verify_install.py --harness claude-code`;
9. document `/skills`, live detection, and the restart condition for a newly created top-level skills directory.

## User-documentation gate

Entry guides must agree with the merged catalog and source commit. Check local links/anchors, executable installer/render examples, bilingual feature coverage, platform prerequisites and historical-video labels. Remove an unpublished-prototype warning after the feature reaches main; never invent a new public video URL. Historical migration/audit records retain their dated scope.

## Reading-view and paper gate

Generate a reading view before its reply. Check actual targets and controls; missing files, wrong bytes or unavailable delivery do not pass. Browser acceptance, saved-reply interaction, native chat and native skill invocation need distinct evidence.

A scholarly delivery needs current academic/citation reviews, actual LaTeX and bibliography reruns, no unresolved citation/reference/glyph diagnostics, all-page first-delivery visual QA and a hash-matched source package. Mechanical checks do not assess scholarly merit. See [the delivery guide](DELIVERABLES.en.md). Release building requires POSIX primitives; portable copy installation does not imply Windows release/security tests passed.
