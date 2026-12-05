# Product specification — compact module configurator

## UX principle
Prefer ready-made functional modules over a full chip-peripheral laboratory. A user enables a module, chooses a preset, changes a few meaningful parameters, assigns pins, and gets a working project template.

## Main workflow
1. Create/open a device profile for STM32L152RET6.
2. Add one or more modules from the catalog.
3. Choose a preset (for example UART debug 115200 8N1, I2C standard 100 kHz, SPI master mode 0, ADC single channel + DMA, PWM output).
4. Assign or auto-select pins from the verified package pin-mux database.
5. Review resource conflicts and module dependencies.
6. Generate project sources, build, and optionally flash.
7. Save the whole profile or export/import an individual module preset.

## Module model
Each module should declare:
- stable module ID and display name;
- hardware peripheral instance(s) consumed;
- required and optional signals;
- validated pin alternatives with AF number;
- small set of user-facing parameters and defaults;
- clock dependencies;
- DMA/interrupt needs;
- source template and initialization/deinitialization hooks;
- validation rules and known board-level requirements.

## Initial built-in templates
- UART console: USART, TX/RX, baud rate, 8N1, optional RX DMA.
- I2C master: SCL/SDA, 100/400 kHz, own address optional.
- SPI master: SCK/MISO/MOSI, mode 0–3, clock divider, CS as GPIO.
- ADC input: selected analog input(s), sampling time, optional DMA circular mode.
- DAC output: DAC_OUT1/2, trigger optional.
- PWM output: timer/channel, frequency and duty.
- USB device: supported device class template where hardware/library support is verified.
- RTC calendar, watchdog, GPIO/EXTI, LCD, touch sensing, COMP and OPAMP.
- Optional external W5500/ENC28J60 Ethernet module over SPI.

## Windows release/build policy
- Do not trigger a Windows build on ordinary commits or intermediate fixes.
- Run the Windows 11 x64 packaging workflow manually only after the agreed feature set is implemented, reviewed and the release candidate is ready for final verification.
- Publish the installer/archive only after that final build succeeds.

## Generation target
A conventional STM32CubeL1 HAL project that can be opened in STM32CubeIDE and built with the GNU Arm Embedded toolchain. Generated application code is separated from user code and module templates. Generate a flashable HEX/BIN only after a successful compile. Include ELF/map/logs for diagnostics.

## Boot/programming
- Primary programming backend: ST-LINK over SWD, matching the user's existing STM32CubeProgrammer workflow.
- The Windows desktop app locates the official STM32_Programmer_CLI.exe, checks connected probes, accepts existing HEX/ELF/BIN images, writes them, verifies the written data and resets the target.
- For BIN images use the STM32L152RET6 Flash base address 0x08000000; HEX/ELF retain their embedded address information.
- Never silently erase or program when no firmware file is selected; require explicit user confirmation before flashing.
- Clearly distinguish the ST-LINK/SWD programming path from the STM32 factory ROM USB DFU bootloader.
- USB DFU and ROM bootloader transports remain out of scope until the exact MCU bootloader support and board wiring are independently verified.
- A generated C scaffold is not a flashable firmware image. Only offer “build and flash” once complete STM32CubeL1/CMSIS/startup/linker/toolchain project generation and a successful build are implemented.
- Optional custom bootloader may be added later as a separate module with explicit Flash layout, update transport, image integrity checks and recovery behavior.

## Validation gates
- Do not show a pin as compatible until its package-specific AF mapping is verified.
- Reject two modules claiming the same pin or exclusive peripheral instance.
- Detect clock, DMA, interrupt and timer-channel conflicts.
- Validate requested frequencies against clock tree and peripheral limits.
- Warn when an external module needs board-level wiring, pull-ups, crystal, power or level shifting.
- Every module preset needs a smoke-test or documented hardware validation status.

## Not a goal
No full graphical CubeMX clock-tree editor, exhaustive low-level register GUI or huge configuration surface. Keep advanced parameters behind an optional “Advanced” foldout.
