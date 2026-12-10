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

import pytest

from trezorlib.debuglink import DebugSession as Session
from trezorlib.exceptions import Cancelled, TrezorFailure
from trezorlib.messages import FailureType
from trezorlib.tools import parse_path

from . import app
from .common import parametrize_using_common_fixtures

pytestmark = [pytest.mark.models("core")]


def confirm_address_flow(session: Session):
    """Drives the address screen: confirms the address, then returns to the app."""

    def input_flow():
        yield  # the address screen
        session.debug.click(session.debug.screen_buttons.ok())
        session.debug.press_yes()  # continue to the app

    return input_flow


@parametrize_using_common_fixtures("get_address.json")
def test_get_address(session: Session, parameters, result):
    address_n = parse_path(parameters["path"])
    with session.test_ctx as client:
        client.set_input_flow(confirm_address_flow(session))
        address = app.get_address(session, address_n, show_display=True)
    assert address == result["address"]


def test_get_address_no_display(session: Session):
    address = app.get_address(
        session, parse_path("m/44h/1h/0h/0/0"), show_display=False
    )
    assert (
        address == "030e669acac1f280d1ddf441cd2ba5e97417bf2689e4bbec86df4f831bf9f7ffd0"
    )


def test_invalid_path(session: Session):
    """The manifest allows only the testnet BIP-44 paths; Core refuses the rest,
    which the app reports as a failed service call."""
    with pytest.raises(TrezorFailure, match="service error") as e:
        app.get_address(
            session, parse_path("m/44h/999h/0h/0/0"), show_display=True
        )
    assert e.value.code == FailureType.ProcessError


def test_get_address_cancel_show(session: Session):
    address_n = parse_path("m/44h/1h/0h/0/0")

    def input_flow():
        yield  # the address screen
        session.cancel()

    with pytest.raises(Cancelled), session.test_ctx as client:
        client.set_input_flow(input_flow)
        app.get_address(session, address_n, show_display=True)
