# ST-LINK programming

The Windows desktop build exposes ST-LINK programming through the official STM32_Programmer_CLI.exe installed with STM32CubeProgrammer.

1. Connect the board through its existing ST-LINK USB connection.
2. Install STM32CubeProgrammer. The CLI is searched in the standard ST installation folders and on PATH. You can also set STM32_PROGRAMMER_CLI.
3. Use Check ST-LINK to query connected probes.
4. Select an existing HEX, ELF, or BIN firmware image and choose Program + verify + reset.
5. BIN files are written at 0x08000000; HEX and ELF files carry their own addresses.

This stage programs an already-built firmware image. It does not yet compile the generated C scaffold into a complete firmware project. The current UI generator is not a complete STM32CubeL1 project generator and must not be presented as a flashable build.

ST-LINK communicates with the target over SWD through the board's ST-LINK interface. This is not the STM32 ROM USB DFU bootloader.