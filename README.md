# STM32L152RE Configurator

Windows desktop configurator for **STM32L152RET6 (LQFP64)**. It is intentionally a compact module-based utility rather than a full STM32CubeMX clone.

## Current desktop workflow

- Configure GPIO in the existing pinout UI and save/export the JSON profile.
- Press **Собрать прошивку** to generate a project in `Documents/STM32L152RE-Projects/STM32L152RET6_Firmware`, compile it and create `firmware.elf`, `firmware.hex` and `firmware.bin`.
- Press **Загрузить прошивку** to program a selected image using STM32CubeProgrammer CLI over ST-LINK/SWD. Programming verifies the written image and resets the MCU.
- Build and programming logs are streamed to the in-app terminal.

## Build prerequisites on the target PC

1. Windows 10/11 x64.
2. Install **Arm GNU Toolchain (arm-none-eabi)** and add its `bin` folder to PATH. Alternatively set `ARM_GCC` to the full path of `arm-none-eabi-gcc.exe`.
3. Install **STM32CubeProgrammer** and connect the board using its existing ST-LINK USB interface. The app searches the standard installation folders or PATH; alternatively set `STM32_PROGRAMMER_CLI`.
4. Internet connection is required on the first firmware build so the app can download the official STM32CubeL1 source package from STMicroelectronics' GitHub repository.

The desktop application itself can be packaged separately from the ARM compiler and STM32CubeProgrammer. Those vendor tools are not bundled in the ZIP.

## Supported generation scope in this release

The generated and compiled firmware currently supports **GPIO-only profiles** (input, output, analog, and GPIO alternate-mode initialization scaffold). Clock startup is generated for the internal 16 MHz HSI clock. The current module editor also exposes other peripherals, but their complete HAL drivers and parameter generation are not yet implemented. If an enabled unsupported peripheral is present, the build is deliberately stopped with an explicit error instead of producing a misleading firmware image.

This is an early working build pipeline, not yet a complete all-peripheral release. Peripheral modules should be enabled for build only after their driver generation, pin-mux validation, clock setup and build tests have been implemented.

## ST-LINK programming

- Uses official `STM32_Programmer_CLI.exe` through SWD.
- Accepts HEX, ELF and BIN files.
- BIN images are written at Flash base `0x08000000`; HEX/ELF keep their embedded addresses.
- Explicit confirmation is required before writing.
- USB DFU is a separate bootloader transport and is not used by this ST-LINK path.

## Windows packaging

Windows x64 packaging is intentionally **manual only**, not on each commit:

1. Open the repository's Actions tab.
2. Select **Windows desktop build**.
3. Press **Run workflow**.
4. Download the ZIP from the completed run's Artifacts section.

Local packaging: run `./build-windows.ps1` in PowerShell with Python 3.11 installed.

## Hardware reference

- [ST STM32L152RE product page](https://www.st.com/en/microcontrollers-microprocessors/stm32l152re.html)
- [STM32L152RE datasheet DS10002](https://www.st.com/resource/en/datasheet/stm32l152re.pdf)
- [Reference manual RM0038](https://www.st.com/resource/en/reference_manual/cd00240193.pdf)
- [AN2606 — System memory boot mode](https://www.st.com/resource/en/application_note/an2606-stm32-microcontroller-system-memory-boot-mode-stmicroelectronics.pdf)
