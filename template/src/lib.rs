//! A minimal modular app, meant as the starting point for a new one.
//!
//! The app serves two host requests for a fictional coin: get-address and
//! sign-message. Core starts the app for one request, the app receives it with
//! [`trezor_app_sdk::wire_receive`], dispatches it in [`handle_wire_message`]
//! and answers with the handler's response, or with a `Failure`.

#![cfg_attr(not(test), no_std)]

#[cfg(not(test))]
extern crate alloc;

use prost::Message;
use trezor_app_sdk::{
    Error, Result, ResultExt, WireDecode, WireEncode, error, wire_handler, wire_receive, wire_send,
};

// Include generated code
pub(crate) mod proto;

#[macro_use]
pub(crate) mod translations;

pub(crate) mod alloc_types;
mod common;
mod get_address;
mod paths;
mod sign_message;

use proto::common::{Failure, failure::FailureType};
use proto::messages::MessageType;

use proto::{{crate_name}}::{ {{- project-name | pascal_case }}GetAddress, {{ project-name | pascal_case }}SignMessage};

/// Wire codec for [`wire_handler!`] — encodes/decodes messages via [`prost`].
///
/// This is the only place in the app that ties the SDK's serializer-agnostic
/// `wire_handler!` macro to prost; the SDK crate itself has no prost dependency.
pub(crate) struct ProstCodec;

impl<T: Message + Default> WireDecode<T> for ProstCodec {
    fn decode(data: &[u8]) -> Result<T> {
        T::decode(data).map_err(|_| Error::InvalidMessage)
    }
}

impl<T: Message> WireEncode<T> for ProstCodec {
    fn encode(val: &T) -> crate::alloc_types::Vec<u8> {
        val.encode_to_vec()
    }
}

// One handler per request: decodes it, calls the function, encodes and sends
// the response under the given message type.
wire_handler!(
    handle_get_address,
    ProstCodec,
    {{ project-name | pascal_case }}GetAddress,
    MessageType::{{ project-name | pascal_case }}Address,
    get_address::get_address
);
wire_handler!(
    handle_sign_message,
    ProstCodec,
    {{ project-name | pascal_case }}SignMessage,
    MessageType::{{ project-name | pascal_case }}MessageSignature,
    sign_message::sign_message
);

/// Application entry point: receives one raw request, answers it and returns.
pub fn app() -> Result<()> {
    let (id, data) = wire_receive().c()?;
    handle_wire_message(id as i32, data.as_ref()).c()
}

/// Answers a request this app doesn't handle with its own `Failure`; it's the
/// host's mistake, so the app neither fails nor crashes.
fn unexpected_message() -> Result<()> {
    let failure = Failure {
        code: Some(FailureType::UnexpectedMessage as i32),
        message: Some("Unexpected message".into()),
    };
    wire_send(MessageType::Failure as u16, &failure.encode_to_vec())
}

/// Dispatches a request by its wire id to the handler of its message type.
pub fn handle_wire_message(id: i32, data: &[u8]) -> Result<()> {
    match id.try_into() {
        Ok(MessageType::{{ project-name | pascal_case }}GetAddress) => handle_get_address(data),
        Ok(MessageType::{{ project-name | pascal_case }}SignMessage) => handle_sign_message(data),
        _ => {
            error!("Unexpected message: {:?}", id);
            unexpected_message()
        }
    }
}

#[cfg(test)]
pub(crate) mod test_init {
    use std::sync::Once;
    use trezor_app_sdk::mock::sdk_init;
    pub static INIT: Once = Once::new();

    pub fn init_sdk() {
        INIT.call_once(sdk_init);
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn test_init_sdk() {
        test_init::init_sdk();
    }
}
