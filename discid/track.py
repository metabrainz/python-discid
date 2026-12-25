# Copyright (C) 2013  Johannes Dewender
# Copyright (C) 2025, 2026  Philipp Wolfer
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU Lesser General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU Lesser General Public License for more details.
#
# You should have received a copy of the GNU Lesser General Public License
# along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
# Please submit bug reports to GitHub:
# https://github.com/metabrainz/python-discid/issues
"""Track class"""

from ctypes import c_char_p, c_int, c_void_p
from typing import TYPE_CHECKING

from discid.libdiscid import _LIB
from discid.util import _decode, _sectors_to_seconds

if TYPE_CHECKING:
    from .disc import Disc


class Track:
    """Track objects are part of the :class:`Disc` class.

    :param disc: the :class:`Disc` object
    :param number: the track number
    """

    def __init__(self, disc: "Disc", number: int):
        self._disc: Disc = disc
        self._number: int = number
        assert self._disc._handle
        assert self._disc._handle.value is not None

    def __str__(self):
        assert self._disc._success
        return str(self.number)

    _LIB.discid_get_track_offset.argtypes = (c_void_p, c_int)
    _LIB.discid_get_track_offset.restype = c_int

    def _get_track_offset(self):
        assert self._disc._success
        return _LIB.discid_get_track_offset(self._disc._handle, self.number)

    _LIB.discid_get_track_length.argtypes = (c_void_p, c_int)
    _LIB.discid_get_track_length.restype = c_int

    def _get_track_length(self):
        assert self._disc._success
        return _LIB.discid_get_track_length(self._disc._handle, self.number)

    try:
        _LIB.discid_get_track_isrc.argtypes = (c_void_p, c_int)
        _LIB.discid_get_track_isrc.restype = c_char_p
    except AttributeError:
        pass

    def _get_track_isrc(self):
        assert self._disc._success
        if "isrc" in self._disc._requested_features:
            try:
                result = _LIB.discid_get_track_isrc(self._disc._handle, self.number)
            except AttributeError:
                return None
            else:
                if not result:
                    return None
                return _decode(result)
        else:
            return None

    @property
    def number(self) -> int:
        """The track number"""
        return self._number

    @property
    def offset(self) -> int:
        """The track offset"""
        return self._get_track_offset()

    @property
    def sectors(self) -> int:
        """The track length in sectors"""
        return self._get_track_length()

    length = sectors
    """This is an alias for :attr:`sectors`"""

    @property
    def seconds(self) -> int:
        """Track length in seconds"""
        return _sectors_to_seconds(self.sectors)

    @property
    def isrc(self) -> str | None:
        """The International Standard Recording Code

        This will be :obj:`None` when the ``"isrc"`` feature was not requested
        or not supported, otherwise this is a :obj:`str <python:str>` object.
        """
        return self._get_track_isrc()


# vim:set shiftwidth=4 smarttab expandtab:
