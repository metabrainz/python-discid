Changelog
=========

Changes in 1.5.0 (2026-12-25):
------------------------------
 * Fixed: If :func:`read` was called with ``features`` being a generator an empty
   feature list got passed to libdiscid.
 * Fixed: Type-hint for return value of :attr:`Disc.submission_url` and
   :attr:`Disc.toc_string` to always be :obj:`str <python:str>`. Both methods never
   return :obj:`None <python:None>`.
 * Fixed: :attr:`Disc.mcn` and :attr:`Track.isrc` consistently return
   :obj:`None <python:None>` if no MCN/ISRC is available, never an empty string.
 * Changed fallback implementation of :attr:`Disc.submission_url` for libdiscid < 0.6.0
   to no longer rely on regexing the submission URL.
 * Fixed: Skip only those tests that actually need a physical disc.
 * Switch build system to hatchling.
 * Changed test implementation from unittest to pytest and extended the tests.
 * Doc: Added note about choosing correct processor architecture on Windows/macOS.
 * Doc: Describe error handling and handling of missing libdiscid in :doc:`usage`.
 * On "make clean" also clean the doc build dir and generated sdist and whl files.
 * Update Makefile to use uv for the "build" and "upload" targets.
 * Point the Changelog URL to readthedocs instead of GitHub.

Changes in 1.4.2 (2026-07-10):
------------------------------
 * Provide Python wheel on PyPI.
 * Removed remaining Python 2 specific code from :file:`util.py`.

Changes in 1.4.1 (2026-06-24):
------------------------------
 * Mark package as typed by adding a :file:`py.typed` marker file.

Changes in 1.4.0 (2026-03-30):
------------------------------
 * Added type hints to the public API for better IDE support and type checking.
 * Added :attr:`Disc.pregap` property.
 * Fixed: mutable default arguments in function signatures.
 * Accept any :obj:`Sequence[int] <python:collections.abc.Sequence>` for ``offsets``
   in :func:`put`.
 * Removed Python 2 specific code and comments.
 * Improved code consistency with ruff formatting and linting.
 * Minimum supported Python version is now 3.10 (previously 3.9).
 * Enhanced documentation with type hints using sphinx-autodoc-typehints.
 * Fixed typos and broken links in documentation.

Changes in 1.3.0 (2025-07-26):
------------------------------
 * Modernized, PEP 518 compatible, build system using :file:`pyproject.toml`.
 * Minimum supported Python version is now 3.9.
 * :issue:`51` tests requiring a physical disc are not run by default anymore.
   Set the environment variable :envvar:`PYTHON_DISCID_TEST_DEVICE` to enable them
   or run :command:`make disccheck`.
 * Fixed :func:`put` to work with first track number greater than 1.
 * Add :attr:`Disc.cddb_query_string` property.

Changes in 1.2.0 (2019-02-23):
------------------------------
 * improve install with pip
 * add Makefile

Changes in 1.1.1 (2017-01-29):
------------------------------
 * workaround :issue:`43` for py2app problems
 * :issue:`41` improve windows example

Changes in 1.1.0 (2013-10-09):
------------------------------
 * feature :issue:`36` add :attr:`Disc.toc_string`
 * :issue:`38` remove :class:`DiscId` (deprecated since 0.5.0)

Changes in 1.0.3 (2013-10-06):
------------------------------
 * fix: :issue:`37` test_emptyness: Assertion disc->success failed

Changes in 1.0.2 (2013-06-27):
------------------------------
 * revert code to version 1.0.0 (see :issue:`35`)
 * fix: :issue:`35` deprecation warning for :data:`DEFAULT_DEVICE` shows always
 * renamed a api documentation page, a redirect was created

Changes in 1.0.1 (2013-06-26):
------------------------------
 * fix: :issue:`34` bring back :data:`DEFAULT_DEVICE` as deprecated

Changes in 1.0.0 (2013-06-25):
------------------------------
 * :issue:`30` :data:`DEFAULT_DEVICE` is now :func:`get_default_device()`
 * :issue:`32` :attr:`Disc.submission_url` doesn't point to a redirect now
 * fix: seconds are now rounded the same as on MB server (0.5->up)

Changes in 0.5.0 (2013-04-27):
------------------------------
 * feature: :issue:`10` add :attr:`Disc.mcn` and :attr:`Track.isrc`
 * feature: add :data:`LIBDISCID_VERSION_STRING`
 * feature: :issue:`28` add :attr:`Disc.seconds`, :attr:`Track.seconds`
   and aliases :attr:`Disc.length` and :attr:`Track.sectors`
 * :issue:`22` move :func:`read` and :func:`put` to module level
 * :issue:`25` provide a package `discid` rather than a module
 * :issue:`29` changed parameters for :func:`put` to include extra `sectors`
   and add :exc:`TOCError`
 * rename :class:`DiscId` to :class:`Disc`
 * fix: :issue:`27` move track attributes to :class:`Track`
 * fix: :issue:`24` only have "real" tracks in the list(s) (0 not special)
 * fix: :issue:`19` only read the requested features from disc (sparse)
 * fix: :issue:`26` remove :attr:`DiscId.webservice_url` (deprecated)
 * fix: detect the version of libdiscid 0.3.0 also in lib64 installations

Changes in 0.4.0 (2013-04-09):
------------------------------
 * feature: added :data:`FEATURES_IMPLEMENTED`, :attr:`DiscId.track_lengths`,
   :attr:`DiscId.webservice_url` and :attr:`DiscId.freedb_id`
 * feature :issue:`18`: disc access test suite
 * fix :issue:`21`: uninformative error on Windows

Changes in 0.3.0 (2013-03-11):
------------------------------
 * feature :issue:`20`: add :data:`FEATURES` list
 * feature: :func:`DiscId.put`, :attr:`DiscId.track_offsets`,
   :attr:`DiscId.sectors`, :attr:`DiscId.first_track_num`,
   :attr:`DiscId.last_track_num`
 * fix :issue:`17`: test fails on Mac OS X for default_device
 * fix :issue:`16`: prefer libdiscid in current directory
 * fix :issue:`15`: import can now raise :exc:`OSError`
 * fix :issue:`14`: find libdiscid in current folder (Linux/Unix)

Changes in 0.2.1 (2013-01-30):
------------------------------
 * fix :issue:`9`: test fails on Python 3.2 because of unicode literals

Changes in 0.2.0 (2013-01-30):
------------------------------
 * API change from :func:`DiscId.get_id` to :attr:`DiscId.id`
 * added :data:`DEFAULT_DEVICE` as a module constant
 * added :attr:`DiscId.submission_url`
 * added an actual documentation and links to linux packages
 * add tests and continuous integration configuration
 * add changelog

Changes in 0.1.0 (2013-01-12):
------------------------------
 * initial version with :func:`DiscId.read` and :func:`DiscId.get_id`
