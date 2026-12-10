use crate::{
    common::{COIN, get_address},
    paths::Bip32Path,
    proto::{{crate_name}}::{ {{- project-name | pascal_case }}MessageSignature, {{ project-name | pascal_case }}SignMessage},
};
use trezor_app_sdk::{
    Error, Result, ResultExt, crypto,
    crypto::{HasherExt as _, HashingAlgorithm},
    modui::{self, Extra, Field},
};

pub(crate) fn sign_message(msg: {{ project-name | pascal_case }}SignMessage) -> Result<{{ project-name | pascal_case }}MessageSignature> {
    let dp = Bip32Path::from_slice(&msg.address_n);
    let text = core::str::from_utf8(&msg.message)
        .map_err(|_| Error::DataError("Message is not valid UTF-8"))
        .c()?;

    confirm_message(&dp, text).c()?;

    let mut hasher = crypto::get_hasher(HashingAlgorithm::Sha256);
    hasher.update(&msg.message);
    let digest: [u8; 32] = hasher.finalize().as_ref().try_into().unwrap();

    // 65 bytes: the recovery id, then r || s.
    let sig = crypto::ecdsa_sign_digest(
        crypto::EcdsaCurve::Secp256k1,
        dp.as_slice(),
        &digest,
        true,
        crypto::CanonicalSig::Any,
    )
    .c()?;

    // The last screen of the flow; it offers no way back out.
    modui::done("signed", tr!("{{crate_name}}__message_signed"));

    Ok({{ project-name | pascal_case }}MessageSignature {
        signature: sig[1..].to_vec(),
        address: get_address(&dp).c()?,
    })
}

/// Shows the message with the signing account in the menu, and waits for the
/// person to hold to confirm.
fn confirm_message(dp: &Bip32Path, text: &str) -> Result<()> {
    let account = dp.get_account_name(COIN);
    let path = dp.format_path();
    let mut facts = crate::alloc_types::Vec::with_capacity(2);
    if let Some(account) = account.as_deref() {
        facts.push(Field::text(tr!("words__account"), account));
    }
    facts.push(Field::text(tr!("address_details__derivation_path"), &path));
    let extras = [Extra::new(tr!("words__account"), &facts)];

    let message = [Field::text(tr!("{{crate_name}}__message"), text)];
    modui::review("message", tr!("{{crate_name}}__sign_message"), &message)
        .extras(&extras)
        .confirm_strong()
        .c()
}
