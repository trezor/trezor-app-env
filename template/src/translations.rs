// Include generated translations: `tr!("key")` is the key's text in the
// language the app was built for. A key missing from that language's JSON
// does not compile.

include!(concat!(env!("OUT_DIR"), "/translations.rs"));

#[cfg(test)]
mod tests {
    #[test]
    #[cfg(feature = "lang_en")]
    fn test_english_key() {
        assert_eq!(tr!("{{crate_name}}__sign_message"), "Sign message");
    }

    #[test]
    #[cfg(feature = "lang_cs")]
    fn test_czech_key() {
        assert_eq!(tr!("{{crate_name}}__sign_message"), "Podepsat zprávu");
    }
}
