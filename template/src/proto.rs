// Include generated protobuf code

pub mod common {
    include!(concat!(env!("OUT_DIR"), "/hw.trezor.common.rs"));
}

pub mod {{crate_name}} {
    include!(concat!(env!("OUT_DIR"), "/hw.trezor.{{crate_name}}.rs"));
}

pub mod messages {
    include!(concat!(env!("OUT_DIR"), "/hw.trezor.messages.rs"));
}
