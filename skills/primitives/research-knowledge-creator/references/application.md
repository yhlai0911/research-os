# Fixed application layout

Use a short lowercase hyphenated ID distinct from installed and bundled names.
For a new skill, locate the host's trusted Codex skill-creator initializer.
Run it in a separate staging area. Replace uppercase tokens with literal paths
and substitute the application ID in the name.

```sh
uv run python INIT_SKILL_PY research-ID --path STAGING --resources references,assets
uv run python CREATOR scaffold STATE STAGING/research-ID --cue 'distinct phrase' --cue 'local term'
```

If the initializer is unavailable, retain the interview and a design brief.
Locate a trusted skill-creator installation before creating a new skill. Keep
the creator separate from the application. The creator can interview, scaffold
an initialized skill and test contracts from a flat Research OS installation.

## Author the files

- `SKILL.md` carries only name and description in frontmatter, then active
  decisions, required inputs, stage owners, outputs, repair paths and limits.
  Remove every placeholder. Include the exact agreed terms for sharing.
- `agents/openai.yaml` contains the display name, short description, default
  prompt mentioning the skill and `policy.allow_implicit_invocation: false`.
  Research OS selects applications through their declared cues and receipts.
- `references/application.json` declares identity, version, compatible core,
  dependencies, cues, inspected HTTPS sources and reporting conventions.
  Use the exact agreed source URL and convention. For each source state
  edition, relevant section and scope in `use`. Avoid broad cue fragments.
- `references/discipline.json` covers framing, search, method, voice, structure,
  planning and citation. For each of idea, literature, data, topic, design,
  analysis, writing and review, supply an observable test and a stop condition.
  Keep the exact agreed stop in the relevant stage. Each track defines its
  question, terms, method, writing implications, countercheck and return rule.
- `assets/professional-checks.json` contains unique criterion IDs, applicable
  stages, requirements and retests. Include the exact agreed retest for the
  same stage. For a narrower specialty, add a unique ID, cues, a local guide
  under `references/` and additional criteria. Test them with and without
  that specialty. Prefer declarative guidance. Never run untrusted app code.

## Clean-room test and delivery

Run the creator's local check first. Review every file for private data, unsafe
instructions, unsupported claims, missing attribution and broken links.
Packaging needs a trusted matching Research OS checkout. Use fresh paths and
a disposable skills directory. Substitute concrete paths for the capitalized
arguments and the manifest ID for ID.

```sh
uv run python scripts/applications.py pack SKILL_DIR BUNDLE
uv run python scripts/applications.py validate BUNDLE
uv run python scripts/install_skills.py --target TEST_SKILLS
uv run python scripts/install_skills.py --target TEST_SKILLS --profile ID --app-dir BUNDLE
uv run python scripts/verify_install.py --target TEST_SKILLS --profile ID --app-dir BUNDLE
uv run python scripts/applications.py discover 'matching request' --target TEST_SKILLS
```

Test three matching prompts and two near misses without telling a fresh agent
which application to choose. Inspect its actual selection, evidence request,
stop and recovery behavior, including a missing input and a failing specialist
test. Retest the correction. Record scope, version, hash, expected versus
observed behavior and unresolved issues outside the package. Distinguish
static cue matching, verified installation, live agent behavior and independent
expert review. Report unavailable checks as pending.

For authorized distributable content only, create a local archive with
`uv run python scripts/applications.py archive BUNDLE OUTPUT.zip`. Confirm
a round trip with `uv run python scripts/applications.py unpack OUTPUT.zip
NEW_DIR --sha256 HEX` and validate NEW_DIR. Supply version, core requirement,
rights, source scope, limitations, checksum and installation steps. Recipients
need a trusted digest and should inspect the contents before installation.
An archive is a local artifact. Uploading or publishing requires explicit
destination-specific permission.
