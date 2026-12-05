# Product specification — compact module configurator

## UX principle
Prefer ready-made functional modules over a full chip-peripheral laboratory. A user enables a module, chooses a preset, changes a few meaningful parameters, assigns pins, and gets a working project template.

## Main workflow
1. Create/open a device profile for STM32L152RET6.
2. Add modules from the catalog and choose presets.
3. Assign pins and validate package-specific alternate functions.
4. Review resource, clock, DMA and interrupt conflicts.
5. Press **Build firmware**; generate source, compile and create ELF/HEX/BIN only on successful compilation.
6. Press **Flash firmware** separately; select the built image or an external image, then program/verify/reset through ST-LINK.
7. Display live compiler and programmer output in the application terminal.

## Current release boundary
- Firmware build pipeline currently generates and compiles GPIO-only profiles against STM32CubeL1 HAL/CMSIS and the STM32L152xE startup/linker configuration.
- The GUI's other peripheral editors are not yet fully implemented in the generator. Any enabled unsupported block must stop the build with an explicit diagnostic; never silently omit it.
- Clock startup currently uses internal HSI 16 MHz. The displayed clock settings must not be represented as applied to the generated binary until full clock-tree generation is implemented.
- GPIO alternate mode is only a scaffold; a peripheral-specific AF selection and initialization routine is required before it can be considered a working peripheral.
- This is not yet a complete all-peripheral product release. Each added module requires parameter-to-HAL code generation, validated pin mux, clock dependencies, compile tests and hardware smoke tests.

## Windows release/build policy
- Do not trigger a Windows build on ordinary commits or intermediate fixes.
- Run the Windows x64 packaging workflow manually only after the agreed feature set is reviewed and ready.
- Publish the archive only after that final packaging job succeeds.

## Toolchain requirements
- Windows 10/11 x64 and Python 3.11 for packaging.
- Arm GNU Toolchain (arm-none-eabi) on the user's PC, available on PATH or via ARM_GCC.
- STM32CubeProgrammer on the user's PC, available on PATH or standard ST installation path, or via STM32_PROGRAMMER_CLI.
- Internet access for the first build to download the official STM32CubeL1 source archive.

## Boot/programming
- Primary programming backend: ST-LINK over SWD using the official STM32_Programmer_CLI.exe.
- Accept HEX, ELF and BIN; BIN base address is 0x08000000; verify and reset after writing.
- Keep build and flash as separate explicit user actions.
- Require explicit confirmation before programming.
- Clearly distinguish ST-LINK/SWD from factory ROM USB DFU.
