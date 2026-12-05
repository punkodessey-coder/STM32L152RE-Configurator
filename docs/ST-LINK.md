# ST-LINK programming and build pipeline

The Windows desktop app calls the official `STM32_Programmer_CLI.exe` installed with STM32CubeProgrammer.

## Programming
1. Connect the board through its existing ST-LINK USB connection.
2. Install STM32CubeProgrammer.
3. Use **Check ST-LINK** to query connected probes.
4. Choose a HEX, ELF or BIN image.
5. Press **Загрузить прошивку** and confirm the operation.
6. The app writes, verifies and resets the target. BIN images use address 0x08000000.

## Build
- Press **Собрать прошивку** independently from programming.
- The current generator compiles GPIO-only configurations using STM32CubeL1 HAL/CMSIS, startup code and a linker script for STM32L152RET6.
- It creates ELF, HEX and BIN in Documents/STM32L152RE-Projects/STM32L152RET6_Firmware/build.
- Arm GNU Toolchain (arm-none-eabi) must be installed and discoverable via PATH or ARM_GCC.
- On first build, official STM32CubeL1 sources are downloaded to the user's LocalAppData cache.
- Enabled unsupported peripheral modules cause a hard validation error. Do not treat the GUI's peripheral list as fully generated code yet.

## Terminal
Compiler and STM32CubeProgrammer output are streamed to the in-app terminal. Build and flash have separate status indicators and buttons.

The ST-LINK connection is SWD through the board's ST-LINK interface. It is not the STM32 ROM USB DFU bootloader.
