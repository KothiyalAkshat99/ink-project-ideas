# Toolchain bump, March 2026

ci-2318 is the first CI build with the new toolchain image (msggen 2.4.0; protoc, paramgen and msgbind unchanged).
Source is the same commit as ci-2304. The msggen release notes say "new file banner, 4-space indentation".
Remote cache hit rate dropped from about 90 % to about 60 % after the bump.
