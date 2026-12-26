//! The language of the window. The texts live in `locales/` at the root of the repository, one JSON file per language,
//! so that translating Furl needs no Rust: see `locales/README.md`. English is the source and the fallback: a key that
//! a translation has not got yet shows in English instead of not at all.

use std::collections::HashMap;
use std::sync::{OnceLock, RwLock};

use windows::Win32::Globalization::{GetLocaleInfoEx, LOCALE_SNAME};
use windows::core::PCWSTR;

/// A language people can choose, besides following Windows.
pub struct Language {
    /// As Windows and the web write it: "en", "zh-CN", "de", ...
    pub code: &'static str,
    /// What it calls itself, shown as it is in every language.
    pub name: &'static str,
    table: &'static str,
}

/// Every language there is. A new one is a file in `locales/` and a line here; the first is the fallback.
pub const LANGUAGES: &[Language] = &[
    Language { code: "en", name: "English", table: include_str!("../../../locales/en.json") },
    Language { code: "zh-CN", name: "简体中文", table: include_str!("../../../locales/zh-CN.json") },
];

/// What the settings remember: "system", or the code of a language.
pub const SYSTEM: &str = "system";

fn tables() -> &'static [HashMap<String, String>] {
    static TABLES: OnceLock<Vec<HashMap<String, String>>> = OnceLock::new();
    TABLES.get_or_init(|| LANGUAGES.iter().map(|language| parse(language.table)).collect())
}

/// The flat object of a language file. Keys that begin with "_" are notes for translators, not texts.
fn parse(table: &str) -> HashMap<String, String> {
    let value: serde_json::Value = serde_json::from_str(table).unwrap_or_default();
    let Some(object) = value.as_object() else { return HashMap::new() };
    object
        .iter()
        .filter(|(key, _)| !key.starts_with('_'))
        .filter_map(|(key, text)| text.as_str().map(|text| (key.clone(), text.to_string())))
        .collect()
}

/// Which of `LANGUAGES` is showing.
fn current() -> &'static RwLock<usize> {
    static CURRENT: OnceLock<RwLock<usize>> = OnceLock::new();
    CURRENT.get_or_init(|| RwLock::new(0))
}

/// The language of Windows, as a code: "zh-CN", "en-US", ...
fn system_code() -> String {
    // LOCALE_NAME_MAX_LENGTH is 85; a length of 0 would mean "up to the next zero" in other calls of this kind.
    let mut buffer = [0u16; 85];
    let n = unsafe { GetLocaleInfoEx(PCWSTR::null(), LOCALE_SNAME, Some(&mut buffer)) };
    if n <= 1 {
        return String::new();
    }
    String::from_utf16_lossy(&buffer[..(n - 1) as usize])
}

/// The language a code stands for: the same code, or the same language in another country ("de-AT" is "de"). Chinese
/// is the exception: the script matters more than the language, so a Traditional system does not get Simplified texts
/// until there are Traditional ones.
fn language_of(code: &str) -> usize {
    if let Some(i) = LANGUAGES.iter().position(|language| language.code.eq_ignore_ascii_case(code)) {
        return i;
    }
    let primary = code.split(['-', '_']).next().unwrap_or_default();
    let traditional = ["zh-tw", "zh-hk", "zh-mo", "zh-hant"].iter().any(|c| code.to_lowercase().starts_with(c));
    if traditional {
        return 0;
    }
    LANGUAGES.iter().position(|language| language.code.split('-').next() == Some(primary)).unwrap_or(0)
}

/// Chooses what `t` answers, from what the settings remember. Windows that are already open keep their texts; new
/// sheets and the next start speak the new language.
pub fn set_language(choice: &str) {
    let index = if choice == SYSTEM { language_of(&system_code()) } else { language_of(choice) };
    if let Ok(mut current) = current().write() {
        *current = index;
    }
}

/// The choices as the settings show them: following Windows first, then every language by its own name.
pub fn choices() -> Vec<String> {
    let mut choices = vec![t("settings.language.system")];
    choices.extend(LANGUAGES.iter().map(|language| language.name.to_string()));
    choices
}

/// Where a remembered choice stands in `choices()`.
pub fn choice_index(choice: &str) -> usize {
    if choice == SYSTEM { 0 } else { language_of(choice) + 1 }
}

/// What a place in `choices()` is remembered as.
pub fn choice_of(index: usize) -> &'static str {
    index.checked_sub(1).and_then(|i| LANGUAGES.get(i)).map_or(SYSTEM, |language| language.code)
}

/// The text for a key in the language that is showing, in English when it has none, and the key itself when even
/// English has none, so that a missing text is seen and reported instead of leaving a blank.
pub fn t(key: &str) -> String {
    let tables = tables();
    let index = current().read().map_or(0, |current| *current);
    tables[index].get(key).or_else(|| tables[0].get(key)).cloned().unwrap_or_else(|| key.to_string())
}

/// A count with its word: `counted(n, "info.files.one", "info.files.many")`. The number is written as it is;
/// callers that want separators put them in themselves.
pub fn counted(n: u64, one: &str, many: &str) -> String {
    t_with(if n == 1 { one } else { many }, &[("count", &crate::base::format::count(n))])
}

/// The same, with `{name}` places filled in: `t_with("settings.cores.all", &[("cores", "8")])`.
pub fn t_with(key: &str, places: &[(&str, &str)]) -> String {
    let mut text = t(key);
    for (name, value) in places {
        text = text.replace(&format!("{{{name}}}"), value);
    }
    text
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn every_language_file_reads_and_only_has_known_keys() {
        let tables = tables();
        assert!(!tables[0].is_empty(), "English is the source");
        for (language, table) in LANGUAGES.iter().zip(tables) {
            for key in table.keys() {
                assert!(tables[0].contains_key(key), "{} has {key}, which English has not", language.code);
            }
        }
    }

    #[test]
    fn a_code_finds_its_language() {
        assert_eq!(LANGUAGES[language_of("en-US")].code, "en");
        assert_eq!(LANGUAGES[language_of("zh-CN")].code, "zh-CN");
        assert_eq!(LANGUAGES[language_of("zh-SG")].code, "zh-CN");
        assert_eq!(LANGUAGES[language_of("zh-TW")].code, "en", "no Traditional texts yet");
        assert_eq!(LANGUAGES[language_of("fr-FR")].code, "en", "nothing for it yet");
        assert_eq!(LANGUAGES[language_of("")].code, "en");
    }

    #[test]
    fn choices_round_trip() {
        for choice in [SYSTEM, "en", "zh-CN"] {
            assert_eq!(choice_of(choice_index(choice)), choice);
        }
        assert_eq!(choices().len(), LANGUAGES.len() + 1);
    }
}
