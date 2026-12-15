release/ -- what is where (Kasia, gw-fw 4.2.0)

build-7781/, build-7782/   two CI builds of tag gw-fw-4.2.0. rootfs/ is the image tree as BitBake left it
                           (owned by the build user on disk: pseudo). rootfs.mtree is what pseudo knew:
                           real owners, modes, times, symlinks (bsdtar --format=mtree, /set defaults,
                           \040 for spaces). Trust the mtree for metadata, the files for content.
build-7781/rootfs.rerun.mtree   same build, mtree from re-running do_image (entries in another order)
build-7790/                a later build; someone touched modes
normalise.conf             what we agreed may be normalised. SOURCE_DATE_EPOCH for 4.2.0 = 1761955200
ci/                        tarballs the old CI script made for builds 7781 and 7782 (they differ)
ci/pairs/                  tarball pairs from my experiments with gzip settings
swu/                       SWUpdate bundles for both builds (cpio newc, sw-description must be first)
swu/staging-7782/          the files that go into the 7782 .swu, with their mtree
service-tool/              the defaults zip the Windows service tool ships (made with 7-Zip on the
                           Windows build agent, Europe/Warsaw time)

Conventions: paths without leading ./ ; canonical order = byte order of the full path (LC_ALL=C sort);
byte offsets count from 0 inside the member (like xxd); times are UTC seconds.
Not needed: PAX headers, xattrs, hard links, sparse files (none of our images use them).
