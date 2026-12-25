Usage
=====

Basic
-----
The basic use case is::

 # this will load libdiscid
 import discid

 print(f"device: {discid.get_default_device()}")
 try:
     disc = discid.read()  # reads from default device
     print(f"id: {disc.id}")
     print(f"submission url:\n{disc.submission_url}")
 except discid.DiscError as err:
     print(f"Reading disc failed: {err}")

You can also set the device explicitly::

 device = discid.get_default_device()
 disc = discid.read(device)
 print(f"Disc ID: {disc.id}")

You can use other devices of course: see :func:`read`.

When anything goes wrong reading from the device, :exc:`DiscError` is raised.

Advanced
--------
:mod:`discid` can do more than just provide the MusicBrainz Disc ID.
You can get details about the tracks and fetch additional features
like the ISRCs and the MCN, which is basically the EAN/UPC of the disc::

 disc = discid.read(features=["mcn", "isrc"])
 print(f"mcn: {disc.mcn}")
 for track in disc.tracks:
     print(f"{track.number:>2}: {track.isrc:13}")

Without Disc Access
-------------------
When you just want to generate disc IDs and you have the necessary data
laying around, you can use :func:`put`.
You will need the numbers of the first track (normally 1, rarely some discs explicitly
start with a higher track number), the number of the last audio track (cut off trailing
data tracks), the total number of sectors for these tracks and the offset for every one
of the tracks up to the last audio track.

An example for the TOC
`TqvKjMu7dMliSfmVEBtrL7sBSno- <https://musicbrainz.org/cdtoc/TqvKjMu7dMliSfmVEBtrL7sBSno->`__::

 first = 1
 last = 15
 sectors = 258725
 offsets = [150, 17510, ..., 235590]
 disc = discid.put(first, last, sectors, offsets)
 print(f"id: {disc.id}")
 last_track = disc.tracks[-1]
 print(f"last track length: {last_track.seconds} seconds")

If invalid TOC data is provided to :func:`put` a :exc:`TOCError` will be raised.

.. note:: The example disc has track 16 as a multimedia/data track.
   The sector count for the disc is the ending sector for track 15!
   Depending on how you get this number, you might need to subtract
   11400 (2:32 minutes) from your sector count.
   Make sure the last track length is correct!

.. seealso:: :musicbrainz:`Disc ID Calculation` for details
   on which numbers to choose.

.. _missing_libdiscid:

Handle missing libdiscid
------------------------
Importing the :mod:`discid` module will open libdiscid at the same time and will raise
:exc:`OSError` when libdiscid is not found. To handle a missing libdiscid catch
this exception on import::

 try:
     import discid
 except OSError:
     discid = None
     print("libdiscid is unavailable")

 if discid:
     disc = discid.read()
     ...

.. _fetching_metadata:

Fetching Metadata
-----------------
You can use `python-musicbrainzngs`_ to fetch metadata for your disc.
The relevant function is :func:`musicbrainzngs.get_releases_by_discid`::

 import discid
 import musicbrainzngs

 musicbrainzngs.set_useragent("python-discid-example", "0.1", "your@mail")

 disc = discid.read()
 try:
     result = musicbrainzngs.get_releases_by_discid(disc.id,
                                                    includes=["artists"])
 except musicbrainzngs.ResponseError:
     print("disc not found or bad response")
 else:
     if result.get("disc"):
         first_release = result["disc"]["release-list"][0]
         print(f"artist:\t{first_release['artist-credit-phrase']}")
         print(f"title:\t{first_release['title']}")
     elif result.get("cdstub"):
         cdstub = result["cdstub"]
         print(f"artist:\t{cdstub['artist']}")
         print(f"title:\t{cdstub['title']}")

You can fetch much more data.
See :mod:`musicbrainzngs` for details.

.. note:: Please submit your disc ID with :attr:`Disc.submission_url`
   when it isn't found at the MusicBrainz server.

.. _python-musicbrainzngs: https://python-musicbrainzngs.readthedocs.org/
