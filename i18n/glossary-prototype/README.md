# Review Japanese admin terms with a glossary

Compare two Japanese PO catalogs and get review hints for new or edited translations that may have drifted from a shared glossary. The sample CSV takes its suggested terms from the existing Japanese catalog. A locale team would decide which terms to adopt and which contexts they apply to. [Translation-review discussion](https://github.com/emdash-cms/emdash/discussions/4820#discussioncomment-19572453) · [Sample CSV](./ja.csv)

## Keep the terminology decision with the glossary

```mermaid
flowchart TD
    A[Translator finds a term with competing translations] --> B[Propose a term and explain its context]
    B --> C[Locale contributors review the glossary entry]
    C --> D[Merge the glossary change and record the decision]
    D --> E[Submit a separate translation PR that links the decision]
    E --> F[Compare base and head and scan changed PO messages]
    F --> G{Preferred term missing?}
    G -->|Yes| H[Show the source, translation and suggested term]
    G -->|No| I[Continue regular translation review]
    H --> J[Editor or reviewer checks the context in the admin UI]
    J -->|Same meaning| K[Use the preferred term]
    J -->|Different meaning| L[Keep the contextual translation and explain it in the review]
    K --> I
    L --> I
    L -. Recurring exception .-> B
```

The original suggestion separates a vocabulary decision from the catalog edits that apply it. That gives later translators a place to find the rationale, including in locales with one active translator. For the pilot, treat hints as advisory and use regular human review for merge decisions.

The CSV uses three columns. `source` is the English term to match, `preferred` is the Japanese suggestion, and `note` explains when it applies. Singular and plural forms have separate rows. For example, `collection` and `collections` suggest `コンテンツタイプ` when they refer to the CMS's content model. The same English word in another context can call for a different translation.

## Try it on the existing catalog

From the repository root, use uv to run the prototype against two temporary copies. The second copy simulates a contributor using a different term in the **Collection** label. [uv documentation](https://docs.astral.sh/uv/)

```bash
glossary_demo_dir=$(mktemp -d)
cp packages/admin/src/locales/ja/messages.po "$glossary_demo_dir/base.po"
python3 - "$glossary_demo_dir/base.po" "$glossary_demo_dir/head.po" <<'PY'
from pathlib import Path
import sys

source, destination = map(Path, sys.argv[1:])
before = 'msgid "Collection"\nmsgstr "コンテンツタイプ"'
after = 'msgid "Collection"\nmsgstr "コレクション"'
catalog = source.read_text(encoding="utf-8")
assert before in catalog, "The example label changed. Choose an equivalent catalog entry."
destination.write_text(catalog.replace(before, after, 1), encoding="utf-8")
PY
uv run --script i18n/glossary-prototype/review.py \
  "$glossary_demo_dir/base.po" "$glossary_demo_dir/head.po"
```

Expect one hint for `Collection → コレクション`, with `コンテンツタイプ` as the suggested term. Pass `base.po` as both inputs to see the result for an unchanged catalog. Hints go to stdout and leave the exit status at zero.

The script compares messages by context and source text, so PO reordering and edits to references do not count as translation changes. Its scope is plain source text with non-empty translations. It skips obsolete and fuzzy entries, gettext plurals, and source text containing brace syntax or markup. The match uses English word boundaries and a Japanese substring. Review a hint in the real UI when meaning, grammar, or available space affects the wording.

## Open questions for the pilot

- Would these three columns cover an initial glossary? Astro Docs shows how a Markdown table can serve translators directly. If EmDash chooses CSV for tooling, keep it as the editable source and render a readable view only if translators need one.
- When a hint has a legitimate exception, can a short review explanation handle it? Consider a structured exception only after the same one recurs. Use the message's locale and identity if such an exception needs to be stored.
- Try a few real Japanese translation diffs before connecting the checker to a bot or workflow. Look at each hint with a native or fluent speaker, including phrases that were clearer with a different translation. Decide whether the hints are worth surfacing routinely.

## Related projects

- **Astro Docs** keeps a Markdown Japanese glossary with contextual notes for translators. Its current Japanese textlint config checks spacing. [Japanese translation guide](https://github.com/withastro/docs/blob/main/i18n-guides/%E6%97%A5%E6%9C%AC%E8%AA%9E.md#%E7%94%A8%E8%AA%9E%E9%9B%86) · [Japanese textlint config](https://github.com/withastro/docs/blob/main/.textlintrc.ja.json)
- **WordPress** uses GlotPress to import and export locale glossaries as CSV. The same English `activate` has different entries for a button and prose. [Japanese CSV](https://translate.wordpress.org/locale/ja/default/glossary/-export/) · [GlotPress implementation](https://github.com/GlotPress/GlotPress/blob/develop/gp-includes/routes/glossary-entry.php)
- **OpenStack** versions locale-specific glossary PO files. Its guide describes discussing terms in language teams, reviewing changes in Gerrit, and loading the result into Zanata for translation suggestions. [Glossary guide](https://docs.openstack.org/i18n/latest/glossary.html) · [Japanese glossary](https://github.com/openstack/i18n/blob/master/glossary/locale/ja/LC_MESSAGES/glossary.po)
- **Weblate** offers an opt-in glossary check that matches exact strings and expects the glossary to include variants. [Glossary check](https://docs.weblate.org/en/latest/user/checks.html#does-not-follow-glossary)
