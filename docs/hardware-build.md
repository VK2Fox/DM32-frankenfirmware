# First DM32 hardware build
Pinned RadioFoundry commit 72242ab0cea6bb463863e0fa5aa0bb4f8187b548. Target BOARD=dm32, HR_C7000 C-SKY GCC 14.2.0, upstream toolchain image ghcr.io/radiofoundry/rfoundry-csky-gcc14:20261011b. The upstream Docker launcher is used without modifications. GitHub Actions workflow DM32 baseline cross-build compiles and checks image size. Application region 0x0300C000 to exclusive 0x030E8000 (901120 bytes); codec and bootloader outside it. No hardware testing implied by compile success.
Artifact contains an explicitly labelled unmodified upstream image, hash and provenance; it is not a Frankenfirmware release. The expanded contact prototype is not linked into this build. Next integrate storage through the actual codeplug APIs with verified flash allocation, legacy migration and UI/CPS tests. Channel banks have an eight-bank unread bitmask; capacity changes require more than altering constants.
Local equivalent on Linux with Docker:
```
git submodule update --init --recursive upstream/radiofoundry
cd upstream/radiofoundry
tools/docker/csky-toolchain/run.sh make BOARD=dm32
tools/docker/csky-toolchain/run.sh make BOARD=dm32 size
```
No automatic release publishing or radio flashing.
