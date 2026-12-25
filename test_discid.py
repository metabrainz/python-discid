#!/usr/bin/env python
# Copyright (C) 2013  Johannes Dewender
# Copyright (C) 2017  Frederik “Freso” S. Olesen
# Copyright (C) 2025, 2026  Philipp Wolfer
# This test is free. You can redistribute and/or modify it at will.

import math
import os
from collections.abc import Sequence
from dataclasses import dataclass
from unittest.mock import Mock

import discid
import discid.util
import pytest


@dataclass
class DiscTestData:
    name: str
    first: int
    last: int
    sectors: int
    offsets: Sequence[int]
    id: str
    freedb: str

    @property
    def toc_string(self):
        toc = (self.first, self.last, self.sectors, *self.offsets)
        return " ".join(map(str, toc))


test_discs = [
    DiscTestData(
        name="Guano Apes - Don't give Me Names, without last data track",
        first=1,
        last=15,
        sectors=258725,
        offsets=[
            150,
            17510,
            33275,
            45910,
            57805,
            78310,
            94650,
            109580,
            132010,
            149160,
            165115,
            177710,
            203325,
            215555,
            235590,
        ],
        id="TqvKjMu7dMliSfmVEBtrL7sBSno-",
        freedb="b60d770f",
    ),
    DiscTestData(
        name="Lunar - There Is No 1, first track is 2",
        first=2,
        last=11,
        sectors=225781,
        offsets=(
            150,
            11512,
            34143,
            50747,
            63640,
            98491,
            123534,
            174410,
            195438,
            201127,
        ),
        id="6RDuz0d7.M5SVMLe1z4DP0yaEC8-",
        freedb="840bc20b",
    ),
    DiscTestData(
        name="Minimal",
        first=1,
        last=1,
        sectors=44942,
        offsets=[150],
        id="ANJa4DGYN_ktpzOwvVPtcjwP7mE-",
        freedb="02025501",
    ),
    DiscTestData(
        name="Korn - See You on the Other Side, with pre-gap audio track",
        first=1,
        last=14,
        sectors=275749,
        offsets=[
            5475,
            19645,
            34416,
            51655,
            68900,
            90015,
            111090,
            130510,
            158652,
            173635,
            189015,
            208122,
            224413,
            252866,
        ],
        id="CnkXRItZOUxex7JwyWmHfdbFdqE-",
        freedb="be0e130e",
    ),
]


@pytest.fixture
def sample_disc_data():
    return test_discs[0]


@pytest.fixture
def sample_disc(sample_disc_data):
    return discid.put(
        sample_disc_data.first,
        sample_disc_data.last,
        sample_disc_data.sectors,
        sample_disc_data.offsets,
    )


class TestModulePrivate:
    """Test internal utility functions.
    Not part of the actual API, but used internally to handle both bytes and str.
    """

    @pytest.mark.parametrize(
        ("input", "expected"), [("test", b"test"), (b"test", b"test"), ("", b"")]
    )
    def test_encode(self, input, expected):
        encoded = discid.util._encode(input)
        assert type(encoded) is bytes
        assert encoded == expected

    @pytest.mark.parametrize("input", [42, None, object()])
    def test_encode_raises_type_error(self, input):
        with pytest.raises(TypeError):
            discid.util._encode(input)

    @pytest.mark.parametrize(
        ("input", "expected"), [("test", "test"), (b"test", "test"), (b"", "")]
    )
    def test_decode(self, input, expected):
        decoded = discid.util._decode(input)
        assert type(decoded) is str
        assert decoded == expected

    @pytest.mark.parametrize("input", [42, None, object()])
    def test_decode_raises_type_error(self, input):
        with pytest.raises(TypeError):
            discid.util._decode(input)

    def test_encoding(self):
        string = "test"
        assert discid.util._decode(discid.util._encode(string)) == string
        bytestring = b"test"
        assert discid.util._encode(discid.util._decode(bytestring)) == bytestring

    @pytest.mark.parametrize(
        ("sectors", "expected_seconds"),
        [
            (0, 0),
            (discid.util.SECTORS_PER_SECOND, 1),
            (discid.util.SECTORS_PER_SECOND / 2, 1),
            (discid.util.SECTORS_PER_SECOND / 2 - 0.1, 0),
        ],
    )
    def test_sectors_to_seconds(self, sectors, expected_seconds):
        seconds = discid.util._sectors_to_seconds(sectors)
        assert expected_seconds == seconds
        assert isinstance(seconds, int)


class TestModule:
    def test_version_string(self):
        version_string = discid.LIBDISCID_VERSION_STRING
        assert version_string is not None, "No version string given"

    def test_default_device(self):
        device = discid.get_default_device()
        assert device is not None, "No default device given"

    def test_features(self):
        features = discid.FEATURES
        assert features is not None, "No feature list given"

    def test_features_implemented(self):
        features = discid.FEATURES_IMPLEMENTED
        assert features, "No feature list implemented"

    @pytest.mark.parametrize("device", ["non_existing_device", b"non_existing_device"])
    def test_invalid_device(self, device):
        with pytest.raises(discid.DiscError):
            discid.read(device)

    @pytest.mark.parametrize(
        ("first", "last", "sectors", "offsets"),
        [
            (1, 2, 150, [150]),
            (1, 2, 1000, [150, 500, 750]),
            (1, 2, 150, [150, 500]),
            (98, 100, 2000, [150, 500, 750]),
        ],
    )
    def test_put_fail(self, first, last, sectors, offsets):
        with pytest.raises(discid.TOCError):
            discid.put(first, last, sectors, offsets)

    @pytest.mark.parametrize("test_disc", test_discs)
    def test_put_success(self, test_disc):
        disc = discid.put(
            test_disc.first,
            test_disc.last,
            test_disc.sectors,
            test_disc.offsets,
        )
        assert disc.id == test_disc.id
        assert disc.freedb_id == test_disc.freedb
        assert disc.first_track_num == test_disc.first
        assert disc.last_track_num == test_disc.last
        assert disc.pregap == test_disc.offsets[0]
        assert disc.sectors == test_disc.sectors
        track_offsets = [track.offset for track in disc.tracks]
        assert track_offsets == list(test_disc.offsets)
        assert disc.sectors == disc.tracks[-1].offset + disc.tracks[-1].sectors
        assert disc.seconds == math.floor(disc.sectors / 75.0 + 0.5)
        assert disc.mcn is None
        assert type(disc.seconds) is int
        assert len(disc.tracks) == len(test_disc.offsets)
        for track in disc.tracks:
            assert track.seconds == math.floor(track.sectors / 75.0 + 0.5)
            assert type(track.seconds) is int
            assert track.isrc is None
        assert disc.toc_string == test_disc.toc_string
        cddb_query = [
            disc.freedb_id,
            disc.last_track_num,
            *track_offsets,
            disc.seconds,
        ]
        cddb_query_string = " ".join(map(str, cddb_query))
        assert disc.cddb_query_string == cddb_query_string

    def test_isrc_mcn_none(self, sample_disc):
        """Tests that MCN and ISRCs are returned as None if not present."""
        # Simulate a read with features "mcn" and "isrc"
        sample_disc._requested_features = ["mcn", "isrc"]
        assert sample_disc.mcn is None
        for track in sample_disc.tracks:
            assert track.isrc is None

    def test_read_fail(self, monkeypatch):
        err_msg = "some error"
        mock_read = Mock()
        mock_read.return_value = False
        monkeypatch.setattr(discid.disc._LIB, "discid_read_sparse", mock_read)
        monkeypatch.setattr(discid.disc._LIB, "discid_get_error_msg", lambda _: err_msg)
        with pytest.raises(discid.DiscError, match=err_msg):
            discid.read()
        mock_read.assert_called_once()

    def test_read_features_iterable(self, monkeypatch):
        """Test read passing all the features when called with a generator."""
        device = "/dev/cdrom"
        features = (f for f in discid.FEATURES_IMPLEMENTED)
        mock_read = Mock()
        mock_read.return_value = True
        monkeypatch.setattr(discid.disc._LIB, "discid_read_sparse", mock_read)
        disc = discid.read(device=device, features=features)
        mock_read.assert_called_once_with(
            disc._handle,
            device.encode(),
            sum(i for i in discid.disc._FEATURE_MAPPING.values()),
        )


class TestDisc:
    def test_default_device(self):
        # Can't be empty, in contrast to the test in TestModule
        device = discid.get_default_device()
        assert device, "No default device given"

    def test_features(self):
        # Can't be empty, in contrast to the test in TestModule
        features = discid.FEATURES
        assert features, "No feature list given"

    def test_submission_url(self, sample_disc, sample_disc_data):
        submission_url = sample_disc.submission_url
        assert submission_url.startswith(("http://", "https://"))
        encoded_toc = sample_disc_data.toc_string.replace(" ", "+")
        track_count = len(sample_disc_data.offsets)
        expected_url = (
            f"musicbrainz.org/cdtoc/attach?id={sample_disc_data.id}"
            f"&tracks={track_count}&toc={encoded_toc}"
        )
        assert submission_url.split("://")[1] == expected_url

    def test_submission_url_replacement(
        self, sample_disc, monkeypatch: pytest.MonkeyPatch
    ):
        monkeypatch.setattr(
            sample_disc,
            "_get_submission_url",
            lambda: "http://mm.musicbrainz.org/bare/cdlookup.html?id=foo",
        )
        assert (
            sample_disc.submission_url == "http://musicbrainz.org/cdtoc/attach?id=foo"
        )

    def test_toc_string_fallback(
        self, sample_disc, sample_disc_data, monkeypatch: pytest.MonkeyPatch
    ):
        """Test toc_string fallback implementation for libdiscid < 0.6.0."""
        monkeypatch.setattr(sample_disc, "_get_toc_string", lambda: None)
        toc_string = sample_disc.toc_string
        assert toc_string == sample_disc_data.toc_string


@pytest.mark.skipif(
    not os.environ.get("PYTHON_DISCID_TEST_DEVICE"),
    reason="tests require physical CD drive with inserted disc",
)
class TestRealDisc:
    """Test reading the disc currently in the drive"""

    def test_read_simple(self):
        disc = discid.read()  # read from default drive
        assert len(disc.id) == 28, "Invalid Disc ID"
        assert len(disc.freedb_id) == 8, "Invalid FreeDB Disc ID"
        assert disc.submission_url, "Invalid submission url"
        assert disc.toc_string, "Invalid toc string"
        assert disc.first_track_num >= 1
        assert disc.last_track_num <= 99
        assert disc.last_track_num - disc.first_track_num + 1 == len(disc.tracks), (
            "Wrong amount of tracks"
        )
        assert disc.sectors == disc.tracks[-1].offset + disc.tracks[-1].sectors
        assert disc.pregap == disc.tracks[0].offset

        for i, track in enumerate(disc.tracks):
            assert track.offset <= disc.sectors, "Invalid offset"
            if i > 0:
                previous_offset = disc.tracks[i - 1].offset
                assert track.offset >= previous_offset, "Invalid offset series"

        # additional features should be unset, not empty
        assert disc.mcn is None
        for track in disc.tracks:
            assert track.isrc is None

        # check idempotence (use output again as input to put)
        disc_id = disc.id
        freedb_id = disc.freedb_id
        submission_url = disc.submission_url
        toc_string = disc.toc_string
        first = disc.first_track_num
        last = disc.last_track_num
        sectors = disc.sectors
        track_sectors = [track.sectors for track in disc.tracks]
        track_offsets = [track.offset for track in disc.tracks]
        cddb_query_string = disc.cddb_query_string

        disc = discid.put(first, last, sectors, track_offsets)
        assert disc.id == disc_id, "different id after put"
        assert disc.freedb_id == freedb_id, "different freedb id after put"
        assert disc.submission_url == submission_url, (
            "different submission_url after put"
        )
        assert disc.toc_string == toc_string, "different toc_string after put"
        assert disc.first_track_num == first, "different first track after put"
        assert disc.last_track_num == last, "different last track after put"
        assert disc.sectors == sectors, "different sector count after put"
        new_offsets = [track.offset for track in disc.tracks]
        assert new_offsets == track_offsets, "different offsets after put"
        new_sectors = [track.sectors for track in disc.tracks]
        assert new_sectors == track_sectors, "different lengths after put"
        assert disc.cddb_query_string == cddb_query_string, (
            "different cddb_query_string after put"
        )

    def test_read_features(self):
        disc = discid.read(features=["mcn", "isrc"])  # read from default drive
        assert len(disc.id) == 28, "Invalid Disc ID"
        assert disc.submission_url, "Invalid submission url"
        assert disc.toc_string, "Invalid toc string"

        if "mcn" in discid.FEATURES:
            # mcn is None or a non-empty string, depending on the disc.
            assert disc.mcn is None or len(disc.mcn) > 0
        else:
            assert disc.mcn is None

        for track in disc.tracks:
            if "isrc" in discid.FEATURES:
                # isrc is None or a non-empty string, depending on the disc.
                assert track.isrc is None or len(track.isrc) > 0
            else:
                assert track.isrc is None

    def test_read_put(self, sample_disc_data):
        # a read followed with a put, which should clear the features
        disc = discid.read(features=["mcn", "isrc"])  # read from default drive
        disc = discid.put(
            sample_disc_data.first,
            sample_disc_data.last,
            sample_disc_data.sectors,
            sample_disc_data.offsets,
        )
        assert disc.mcn is None
        assert len(disc.tracks) == len(sample_disc_data.offsets)
        for track in disc.tracks:
            assert track.isrc is None


if __name__ == "__main__":
    pytest.main()


# vim:set shiftwidth=4 smarttab expandtab:
