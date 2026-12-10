use crate::alloc_types::{String, ToString, Vec};

// BIP-44 for basic (legacy) Bitcoin accounts, and widely used for other currencies:
// https://github.com/bitcoin/bips/blob/master/bip-0044.mediawiki
const PATTERN_BIP44: &str = "m/44'/coin_type'/account'/change/address_index";

const HARDENED: u32 = 0x8000_0000;

/// A BIP-32 path, as the host sends it: one `u32` per level, hardened levels
/// with the top bit set. Core has already checked it against the manifest.
pub(crate) struct Bip32Path {
    path: Vec<u32>,
}

impl Bip32Path {
    pub fn from_slice(path: &[u32]) -> Self {
        Self {
            path: path.to_vec(),
        }
    }

    pub fn as_slice(&self) -> &[u32] {
        &self.path
    }

    /// The path as the person reads it: `m/44'/1'/0'/0/0`.
    pub fn format_path(&self) -> String {
        let mut s = String::from("m");
        for segment in &self.path {
            s.push('/');
            if segment & HARDENED != 0 {
                s.push_str(&(segment ^ HARDENED).to_string());
                s.push('\'');
            } else {
                s.push_str(&segment.to_string());
            }
        }
        s
    }

    /// The account's name, `<coin> #<n>`, from the `account` level of the
    /// BIP-44 pattern, counted from 1.
    pub fn get_account_name(&self, coin: &str) -> Option<String> {
        let account_pos = PATTERN_BIP44.find("/account")?;
        let level = PATTERN_BIP44[..account_pos].matches('/').count();
        let num = *self.path.get(level)?;
        let mut s = String::from(coin);
        s.push_str(" #");
        s.push_str(&((num & !HARDENED) + 1).to_string());
        Some(s)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn format_path() {
        let dp = Bip32Path::from_slice(&[44 | HARDENED, 1 | HARDENED, HARDENED, 0, 5]);
        assert_eq!(dp.format_path(), "m/44'/1'/0'/0/5");
        assert_eq!(Bip32Path::from_slice(&[]).format_path(), "m");
    }

    #[test]
    fn account_name() {
        let dp = Bip32Path::from_slice(&[44 | HARDENED, 1 | HARDENED, 2 | HARDENED, 0, 0]);
        assert_eq!(dp.get_account_name("Coin").as_deref(), Some("Coin #3"));
        assert_eq!(
            Bip32Path::from_slice(&[44 | HARDENED]).get_account_name("Coin"),
            None
        );
    }
}
