use crate::alloc_types::String;
use crate::paths::Bip32Path;
use trezor_app_sdk::{Result, ResultExt, crypto};

pub const COIN: &str = "{{ app_name | replace: '\', '\\' | replace: '"', '\"' }}";
/// The testnet coin type: the fictional coin has no SLIP-44 id.
pub const SLIP44_ID: u32 = 1;

/// The address of the key at `dp`: its compressed public key, hex
/// encoded. A real coin hashes and encodes the key its own way here.
pub(crate) fn get_address(dp: &Bip32Path) -> Result<String> {
    let node = crypto::get_public_node(crypto::Curve::Secp256k1, dp.as_slice()).c()?;
    Ok(hex_encode(&node.public_key))
}

fn hex_encode(data: &[u8]) -> String {
    const DIGITS: &[u8; 16] = b"0123456789abcdef";
    let mut s = String::with_capacity(data.len() * 2);
    for byte in data {
        s.push(DIGITS[(byte >> 4) as usize] as char);
        s.push(DIGITS[(byte & 0x0f) as usize] as char);
    }
    s
}
