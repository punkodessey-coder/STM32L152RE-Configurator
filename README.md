# STM32L152RE Configurator

Browser-based pin/peripheral configuration starter for **STM32L152RET6 (LQFP64)**.

> Hardware note: this is an initial configurator foundation, not a replacement for STM32CubeMX or the ST datasheet. The package pin-number map is for STM32L152xE LQFP64. Peripheral alternate-function validation is deliberately marked incomplete until the complete AF matrix from DS10002 is imported and reviewed. Do not use generated code on hardware without checking the reference manual, datasheet, board schematic and electrical limits.

## Features in this first version
- Interactive 64-position LQFP64 package map with physical pin names/numbers.
- GPIO mode, output type, pull, speed and initial output level.
- Peripheral assignment workspace for USART, SPI, I2C, ADC, DAC, timers, USB, RTC, DMA and interrupts.
- Duplicate-pin conflict detection.
- JSON configuration import/export.
- Basic C header/source preview and download.
- Responsive, dependency-free web UI.

## Run
Open `index.html` in a modern browser. No build step or server is required.

## Important device facts
- Part: STM32L152RET6, LQFP64
- Core: Arm Cortex-M3, up to 32 MHz
- Memories: 512 KiB Flash, 80 KiB SRAM, 16 KiB EEPROM
- Peripheral inventory and exact pin functions must be checked against ST DS10002 and RM0038.

## Roadmap
1. Complete AF matrix for the exact LQFP64 package, with source references and AF numbers.
2. Clock tree and peripheral parameter editors.
3. DMA/NVIC routing and validation.
4. STM32CubeL1 HAL/LL code generation with startup/system files and linker script.
5. Optional local build integration with arm-none-eabi-gcc / STM32CubeIDE.

## References
- [ST product page — STM32L152RE](https://www.st.com/en/microcontrollers-microprocessors/stm32l152re.html)
- [ST datasheet DS10002](https://www.st.com/resource/en/datasheet/stm32l152re.pdf)
- [ST reference manual RM0038](https://www.st.com/resource/en/reference_manual/cd00240193.pdf)
