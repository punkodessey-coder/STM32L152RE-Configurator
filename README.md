# STM32L152RE Configurator

A compact Windows configurator for **STM32L152RET6 (LQFP64)**. The goal is not to clone STM32CubeMX: it is a fast workflow built around ready-to-use peripheral modules, a small set of important settings, saved configurations and generated firmware projects.

## Product direction

- Select a module from a catalog and enable/disable it.
- Configure only the settings that matter for common use.
- Assign the module's required pins and detect pin conflicts.
- Save reusable module presets and complete device profiles.
- Generate a ready-to-build STM32CubeL1 HAL project, with optional LL/custom code where appropriate.
- Build and flash from Windows, with clear status and logs.

## Planned module catalog

| Module | Key settings |
|---|---|
| GPIO | mode, pull, output type, speed, initial level |
| UART/USART | baud, data bits, parity, stop bits, TX/RX, optional DMA |
| I2C | speed, addressing mode, SCL/SDA, optional DMA |
| SPI | master/slave, mode, bit order, clock divider, SCK/MISO/MOSI/CS |
| ADC | channel(s), resolution, sampling time, trigger, DMA |
| DAC | channel 1/2, output buffer, trigger |
| Timers/PWM | timer, channel, frequency, duty cycle |
| USB FS | device mode and supported USB class templates |
| RTC | clock source, calendar, alarms |
| Watchdog | IWDG/WWDG timeout and prescaler |
| LCD / touch sensing | basic controller and channel setup |
| Analog | comparator and operational amplifier setup |
| External Ethernet | optional W5500/ENC28J60 module over SPI, not an MCU-native peripheral |

## Hardware limits

STM32L152RET6 has no integrated Ethernet MAC/PHY. Ethernet support, if selected, must be an external-controller module and requires the corresponding hardware connected to SPI.

The factory system-memory bootloader is provided by ST. The app should offer supported entry/programming paths where available. A custom Flash-resident bootloader is a separate optional module, not a prerequisite for ordinary firmware generation.

Exact pin/alternate-function mappings, bootloader interfaces and electrical constraints must be verified against the device datasheet, reference manual and AN2606 before release. The current database is an initial capability inventory, not yet a complete pin-mux database.

## Current implementation status

This repository is being developed in stages. The current UI/configuration workspace is a prototype; it is **not yet** a complete firmware generator or a validated flashable image. The next milestones are the compact module catalog, module parameter presets, complete pin-mux validation, then HAL project generation and Windows programming integration.

## Windows build

Windows x64 packaging is performed only on manual request, not on every commit:

1. Open the repository's **Actions** tab.
2. Select **Windows desktop build**.
3. Press **Run workflow**.
4. Download the ZIP from the completed run's **Artifacts** section.

Local build: run `./build-windows.ps1` in PowerShell with Python 3.11 installed.

## References

- [ST STM32L152RE product page](https://www.st.com/en/microcontrollers-microprocessors/stm32l152re.html)
- [STM32L152RE datasheet DS10002](https://www.st.com/resource/en/datasheet/stm32l152re.pdf)
- [Reference manual RM0038](https://www.st.com/resource/en/reference_manual/cd00240193.pdf)
- [AN2606 — System memory boot mode](https://www.st.com/resource/en/application_note/an2606-stm32-microcontroller-system-memory-boot-mode-stmicroelectronics.pdf)
