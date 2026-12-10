use crate::{
    common::{COIN, SLIP44_ID, get_address as derive_address},
    paths::Bip32Path,
    proto::{{crate_name}}::{ {{- project-name | pascal_case }}Address, {{ project-name | pascal_case }}GetAddress},
};
use trezor_app_sdk::{Result, ResultExt, crypto, modui};

pub(crate) fn get_address(msg: {{ project-name | pascal_case }}GetAddress) -> Result<{{ project-name | pascal_case }}Address> {
    let dp = Bip32Path::from_slice(&msg.address_n);

    let address = derive_address(&dp).c()?;
    // Lets the host prove later that this address belongs to this path.
    let mac = crypto::get_address_mac(dp.as_slice(), &address, SLIP44_ID).c()?;

    if msg.show_display == Some(true) {
        let account = dp.get_account_name(COIN);
        let path = dp.format_path();
        modui::verify_address("address", &address, account.as_deref(), Some(&path)).c()?;
    }

    Ok({{ project-name | pascal_case }}Address {
        address,
        mac: Some(mac.to_vec()),
    })
}
