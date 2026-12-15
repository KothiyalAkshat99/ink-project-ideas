# VP-300 pump firmware

Application firmware for the VP-300 volumetric infusion pump (STM32L4, bare metal).

## Building

- Target: `make -C target` (arm-none-eabi-gcc 13.2, see `target/README`).
- Host unit tests: `ceedling test:all` (Unity + CMock); coverage with `ceedling gcov:all`.

## Traceability

Every function in `src/` carries an `Implements:` tag and every Unity test a `Verifies:` tag,
see coding standard CS-7. Change-impact records are part of each pull request.
