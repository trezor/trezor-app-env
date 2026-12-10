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

"""The host side of the app: one function per request, as a `trezorlib`
coin module would have them."""

from __future__ import annotations

from typing import TYPE_CHECKING

from .generated import messages as m

if TYPE_CHECKING:
    from trezorlib.client import Session
    from trezorlib.tools import Address


def get_address(session: Session, address_n: Address, show_display: bool) -> str:
    return session.call(
        m.{{ project-name | pascal_case }}GetAddress(address_n=address_n, show_display=show_display),
        expect=m.{{ project-name | pascal_case }}Address,
    ).address


def sign_message(
    session: Session, address_n: Address, message: bytes
) -> m.{{ project-name | pascal_case }}MessageSignature:
    return session.call(
        m.{{ project-name | pascal_case }}SignMessage(address_n=address_n, message=message),
        expect=m.{{ project-name | pascal_case }}MessageSignature,
    )
