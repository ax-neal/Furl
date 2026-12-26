# Translating Furl

The window speaks the language of Windows when it can, and English otherwise. The texts are the JSON files in this
folder, one per language. **Translating needs no Rust and no building**: a language file is all it takes, plus one
line of registration that a maintainer can add for you.

## The files

| File | What |
|---|---|
| `en.json` | English, the source. Every key that exists is here, and it is the fallback for all others. |
| `zh-CN.json` | Simplified Chinese. |
| `template.json` | A copy of the English file to start a new language from. |

Each file is a flat object: `"settings.theme": "Theme"`. Keys are grouped by where they show (`settings.`, `titlebar.`,
`common.`). A key that begins with `_` is a note for translators and is never shown. Places like `{cores}` are filled
in by the program; keep them, and move them where your language wants them.

A translation does not have to be complete. A key that is missing shows in English, so a partial translation is
welcome and can grow key by key. The reverse is an error: a key that English has not got is refused by the check
below, because it would never show.

## Adding a language

1. Copy `template.json` to the code of your language as Windows and the web write it: `de.json`, `fr.json`,
   `pt-BR.json`, `zh-TW.json`, ...
2. Translate the values. Leave the keys, and set `_meta` to your code and the name your language calls itself.
3. Check it: `python tools/check_locales.py` says what is missing, what is unknown, and where a `{place}` was lost.
4. Open a pull request with the file. To make the language choosable, one line joins `LANGUAGES` in
   `crates/furl-app/src/i18n.rs`; say in the pull request if you would like that done for you.

## Improving a translation

Edit the file and open a pull request. Wording follows `docs/DESIGN.md` section 7 in spirit: plain and short, sentence
case, no exclamation marks, and say what happened and what to do next. The two main actions keep their names, **Furl**
and **Unfurl**, in every language.

## What is not translated yet

So far: the whole window. Still English are the texts the engine and the command line compose, the
names and notes of the archive kinds, and what Explorer shows. The command line and the messages of the engine are still English in the code. Moving a text into `en.json` and reading it with `t("...")` (see
`crates/furl-app/src/i18n.rs`) is a welcome change of its own, a screen at a time.
