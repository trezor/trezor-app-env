# This file is part of the Trezor project.
#
# Copyright (C) SatoshiLabs and contributors
#
# This library is free software: you can redistribute it and/or modify
# it under the terms of the GNU Lesser General Public License version 3
# as published by the Free Software Foundation.
#
# This library is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU Lesser General Public License for more details.
#
# You should have received a copy of the License along with this library.
# If not, see <https://www.gnu.org/licenses/lgpl-3.0.html>.

import hashlib

import pytest
from ecdsa import SECP256k1, VerifyingKey
from ecdsa.util import sigdecode_string

from trezorlib.debuglink import DebugSession as Session
from trezorlib.exceptions import Cancelled, TrezorFailure
from trezorlib.messages import FailureType
from trezorlib.tools import parse_path

from . import app

pytestmark = [pytest.mark.models("core")]

ADDRESS_N = parse_path("m/44h/1h/0h/0/0")
PUBLIC_KEY = bytes.fromhex(
    "030e669acac1f280d1ddf441cd2ba5e97417bf2689e4bbec86df4f831bf9f7ffd0"
)


@pytest.mark.parametrize(
    "message", [b"Sign this message.", "Ahoj, světe!".encode()], ids=["ascii", "utf8"]
)
def test_sign_message(session: Session, message: bytes):
    result = app.sign_message(session, ADDRESS_N, message)
    assert result.address == PUBLIC_KEY.hex()

    # The signature verifies on the host, independently of the device.
    key = VerifyingKey.from_string(PUBLIC_KEY, curve=SECP256k1)
    assert key.verify_digest(
        result.signature, hashlib.sha256(message).digest(), sigdecode=sigdecode_string
    )


def test_sign_message_not_utf8(session: Session):
    """The app refuses a message it cannot show, with its own Failure."""
    with pytest.raises(TrezorFailure) as e:
        app.sign_message(session, ADDRESS_N, b"\xff\xfe")
    assert e.value.code == FailureType.DataError
    assert e.value.message == "Message is not valid UTF-8"


def test_sign_message_cancel(session: Session):
    def input_flow():
        yield  # the message screen
        session.cancel()

    with pytest.raises(Cancelled), session.test_ctx as client:
        client.set_input_flow(input_flow)
        app.sign_message(session, ADDRESS_N, b"Sign this message.")
