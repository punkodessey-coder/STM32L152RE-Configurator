from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import threading
import urllib.request
import zipfile
from pathlib import Path
from typing import Any

import webview


PART = "STM32L152RET6"
FLASH_BASE = 0x08000000
GPIO_PORTS = set("ABCDEFGH")


def app_root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
    return Path(__file__).resolve().parents[1]


def user_workspace() -> Path:
    root = Path(os.environ.get("USERPROFILE", str(Path.home())))
    path = root / "Documents" / "STM32L152RE-Projects"
    path.mkdir(parents=True, exist_ok=True)
    return path


def emit(kind: str, message: str) -> None:
    try:
        payload = json.dumps({"kind": kind, "message": message}, ensure_ascii=False)
        webview.windows[0].evaluate_js(f"window.appendTerminal({payload})")
    except Exception:
        pass


def find_programmer_cli() -> str | None:
    candidates = [
        os.environ.get("STM32_PROGRAMMER_CLI"),
        shutil.which("STM32_Programmer_CLI"),
        os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"), "STMicroelectronics", "STM32Cube", "STM32CubeProgrammer", "bin", "STM32_Programmer_CLI.exe"),
        os.path.join(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"), "STMicroelectronics", "STM32Cube", "STM32CubeProgrammer", "bin", "STM32_Programmer_CLI.exe"),
    ]
    for item in candidates:
        if item and Path(item).is_file():
            return str(Path(item))
    return None


def find_arm_gcc() -> str | None:
    configured = os.environ.get("ARM_GCC")
    candidates = [
        configured,
        shutil.which("arm-none-eabi-gcc"),
        r"C:\Program Files (x86)\GNU Arm Embedded Toolchain\10 2021.10\bin\arm-none-eabi-gcc.exe",
        r"C:\Program Files\Arm GNU Toolchain arm-none-eabi\bin\arm-none-eabi-gcc.exe",
    ]
    for item in candidates:
        if item and Path(item).is_file():
            return str(Path(item))
    return None


def run_stream(command: list[str], cwd: Path | None = None, timeout: int = 900) -> tuple[int, str]:
    emit("command", "$ " + subprocess.list2cmdline(command))
    proc = subprocess.Popen(command, cwd=str(cwd) if cwd else None, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                            errors="replace", bufsize=1,
                            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    lines: list[str] = []
    assert proc.stdout is not None
    for line in proc.stdout:
        line = line.rstrip()
        lines.append(line)
        emit("log", line)
    try:
        code = proc.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait()
        raise RuntimeError(f"Команда превысила лимит ожидания {timeout} секунд.")
    return code, "\n".join(lines)


def cube_root() -> Path:
    cache = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "STM32L152RE-Configurator" / "STM32CubeL1"
    marker = cache / "Drivers" / "CMSIS" / "Device" / "ST" / "STM32L1xx" / "Include" / "stm32l1xx.h"
    if marker.is_file():
        return cache
    cache.parent.mkdir(parents=True, exist_ok=True)
    archive = cache.parent / "STM32CubeL1.zip"
    url = "https://github.com/STMicroelectronics/STM32CubeL1/archive/refs/heads/master.zip"
    emit("info", "Загружаю официальную библиотеку STMicroelectronics STM32CubeL1…")
    urllib.request.urlretrieve(url, archive)
    with zipfile.ZipFile(archive) as zf:
        zf.extractall(cache.parent)
    extracted = cache.parent / "STM32CubeL1-master"
    if not extracted.exists():
        raise RuntimeError("Архив STM32CubeL1 загружен, но каталог исходников не найден.")
    if cache.exists():
        shutil.rmtree(cache)
    extracted.rename(cache)
    archive.unlink(missing_ok=True)
    if not marker.is_file():
        raise RuntimeError("В загруженном STM32CubeL1 не найден заголовок stm32l1xx.h.")
    return cache


def validate_config(config: dict[str, Any]) -> list[tuple[str, dict[str, Any]]]:
    if config.get("part") not in (None, PART):
        raise ValueError(f"Конфигурация предназначена не для {PART}.")
    gpio = config.get("gpio", {})
    if not isinstance(gpio, dict):
        raise ValueError("Раздел GPIO имеет неверный формат.")
    result = []
    for pin, settings in gpio.items():
        if not isinstance(pin, str) or len(pin) < 3 or pin[0] != "P" or pin[1] not in GPIO_PORTS:
            raise ValueError(f"Недопустимый GPIO: {pin}")
        try:
            number = int(pin[2:])
        except ValueError:
            raise ValueError(f"Недопустимый номер вывода: {pin}")
        if number < 0 or number > 15:
            raise ValueError(f"Недопустимый номер вывода: {pin}")
        if not isinstance(settings, dict):
            raise ValueError(f"Настройки {pin} имеют неверный формат.")
        mode = settings.get("mode", "Input")
        if mode not in ("Input", "Output", "Analog"):
            raise ValueError(f"{pin}: режим {mode} пока не поддержан генератором. Для Alternate требуется выбор конкретной функции AF и периферийный драйвер.")
        if settings.get("speed", "Low") == "Very high":
            raise ValueError(f"{pin}: Very high speed не поддерживается текущим профилем STM32L1 HAL.")
        result.append((pin, settings))
    unsupported = [name for name, cfg in config.get("peripherals", {}).items()
                   if cfg.get("enabled", True) and name not in ("GPIO",)]
    if unsupported:
        raise ValueError("Сборка пока не поддерживает включённые блоки: " +
                         ", ".join(unsupported) +
                         ". Отключите их или дождитесь реализации драйверов. Программа не создаст неполноценную прошивку.")
    return result


def make_sources(project: Path, config: dict[str, Any], gpio: list[tuple[str, dict[str, Any]]], cube: Path) -> tuple[Path, Path]:
    cmsis = cube / "Drivers" / "CMSIS"
    device = cmsis / "Device" / "ST" / "STM32L1xx"
    hal = cube / "Drivers" / "STM32L1xx_HAL_Driver"
    inc = hal / "Inc"
    src = hal / "Src"
    startup_candidates = list((device / "Source" / "Templates" / "gcc").glob("startup_stm32l152xe*.s"))
    if not startup_candidates:
        startup_candidates = list((device / "Source" / "Templates").rglob("startup_stm32l152xe*.s"))
    if not startup_candidates:
        raise RuntimeError("Не найден startup_stm32l152xe.s в STM32CubeL1.")
    startup = startup_candidates[0]
    system_file = device / "Source" / "Templates" / "system_stm32l1xx.c"
    if not system_file.exists():
        matches = list((device / "Source").rglob("system_stm32l1xx.c"))
        if not matches:
            raise RuntimeError("Не найден system_stm32l1xx.c в STM32CubeL1.")
        system_file = matches[0]

    (project / "Core" / "Inc").mkdir(parents=True, exist_ok=True)
    (project / "Core" / "Src").mkdir(parents=True, exist_ok=True)
    (project / "Drivers").mkdir(exist_ok=True)
    shutil.copy2(startup, project / "Core" / "Src" / startup.name)
    shutil.copy2(system_file, project / "Core" / "Src" / "system_stm32l1xx.c")

    (project / "Core" / "Inc" / "stm32l1xx_hal_conf.h").write_text("""#ifndef STM32L1XX_HAL_CONF_H
#define STM32L1XX_HAL_CONF_H
#define HAL_MODULE_ENABLED
#define HAL_GPIO_MODULE_ENABLED
#define HAL_RCC_MODULE_ENABLED
#define HAL_CORTEX_MODULE_ENABLED
#define HAL_FLASH_MODULE_ENABLED
#define HAL_PWR_MODULE_ENABLED
#define HSE_VALUE 8000000U
#define MSI_VALUE 2097000U
#define HSI_VALUE 16000000U
#define LSI_VALUE 37000U
#define LSE_VALUE 32768U
#define VDD_VALUE 3300U
#define TICK_INT_PRIORITY 0x0FU
#define USE_RTOS 0U
#define PREFETCH_ENABLE 0U
#define INSTRUCTION_CACHE_ENABLE 0U
#define DATA_CACHE_ENABLE 0U
#define USE_HAL_ADC_REGISTER_CALLBACKS 0U
#define USE_HAL_CAN_REGISTER_CALLBACKS 0U
#define USE_HAL_COMP_REGISTER_CALLBACKS 0U
#define USE_HAL_CRC_REGISTER_CALLBACKS 0U
#define USE_HAL_DAC_REGISTER_CALLBACKS 0U
#define USE_HAL_DMA_REGISTER_CALLBACKS 0U
#define USE_HAL_I2C_REGISTER_CALLBACKS 0U
#define USE_HAL_I2S_REGISTER_CALLBACKS 0U
#define USE_HAL_IRDA_REGISTER_CALLBACKS 0U
#define USE_HAL_LCD_REGISTER_CALLBACKS 0U
#define USE_HAL_NOR_REGISTER_CALLBACKS 0U
#define USE_HAL_PCCARD_REGISTER_CALLBACKS 0U
#define USE_HAL_PCD_REGISTER_CALLBACKS 0U
#define USE_HAL_RNG_REGISTER_CALLBACKS 0U
#define USE_HAL_RTC_REGISTER_CALLBACKS 0U
#define USE_HAL_SD_REGISTER_CALLBACKS 0U
#define USE_HAL_SMARTCARD_REGISTER_CALLBACKS 0U
#define USE_HAL_SPI_REGISTER_CALLBACKS 0U
#define USE_HAL_SRAM_REGISTER_CALLBACKS 0U
#define USE_HAL_TIM_REGISTER_CALLBACKS 0U
#define USE_HAL_UART_REGISTER_CALLBACKS 0U
#define USE_HAL_USART_REGISTER_CALLBACKS 0U
#define USE_HAL_WWDG_REGISTER_CALLBACKS 0U
#include "stm32l1xx_hal_rcc.h"
#include "stm32l1xx_hal_gpio.h"
#include "stm32l1xx_hal_cortex.h"
#include "stm32l1xx_hal_flash.h"
#include "stm32l1xx_hal_pwr.h"
#endif
""", encoding="utf-8")

    (project / "Core" / "Src" / "main.c").write_text(generate_main(gpio), encoding="utf-8")
    (project / "STM32L152RET6_FLASH.ld").write_text("""ENTRY(Reset_Handler)
_estack = ORIGIN(RAM) + LENGTH(RAM);
_Min_Heap_Size = 0x200;
_Min_Stack_Size = 0x400;
MEMORY
{
  RAM (xrw) : ORIGIN = 0x20000000, LENGTH = 80K
  ROM (rx)  : ORIGIN = 0x08000000, LENGTH = 512K
}
SECTIONS
{
  .isr_vector : { . = ALIGN(4); KEEP(*(.isr_vector)) . = ALIGN(4); } >ROM
  .text : { . = ALIGN(4); *(.text) *(.text*) *(.glue_7) *(.glue_7t) *(.eh_frame) KEEP(*(.init)) KEEP(*(.fini)) . = ALIGN(4); _etext = .; } >ROM
  .rodata : { . = ALIGN(4); *(.rodata) *(.rodata*) . = ALIGN(4); } >ROM
  .ARM.extab : { *(.ARM.extab* .gnu.linkonce.armextab.*) } >ROM
  .ARM : { __exidx_start = .; *(.ARM.exidx*) __exidx_end = .; } >ROM
  _sidata = LOADADDR(.data);
  .data : { . = ALIGN(4); _sdata = .; *(.data) *(.data*) . = ALIGN(4); _edata = .; } >RAM AT> ROM
  . = ALIGN(4);
  .bss : { _sbss = .; __bss_start__ = _sbss; *(.bss) *(.bss*) *(COMMON) . = ALIGN(4); _ebss = .; __bss_end__ = _ebss; } >RAM
  ._user_heap_stack : { . = ALIGN(8); PROVIDE(end = .); PROVIDE(_end = .); . = . + _Min_Heap_Size; . = . + _Min_Stack_Size; . = ALIGN(8); } >RAM
  /DISCARD/ : { libc.a(*) libm.a(*) libgcc.a(*) }
}
""", encoding="utf-8")
    return hal, device


def generate_main(gpio: list[tuple[str, dict[str, Any]]]) -> str:
    lines = [
        '#include "stm32l1xx_hal.h"',
        "",
        "static void SystemClock_Config(void)",
        "{",
        "    RCC_OscInitTypeDef osc = {0};",
        "    RCC_ClkInitTypeDef clk = {0};",
        "    osc.OscillatorType = RCC_OSCILLATORTYPE_HSI;",
        "    osc.HSIState = RCC_HSI_ON;",
        "    osc.HSICalibrationValue = 0;",
        "    osc.PLL.PLLState = RCC_PLL_NONE;",
        "    if (HAL_RCC_OscConfig(&osc) != HAL_OK) Error_Handler();",
        "    clk.ClockType = RCC_CLOCKTYPE_SYSCLK | RCC_CLOCKTYPE_HCLK | RCC_CLOCKTYPE_PCLK1 | RCC_CLOCKTYPE_PCLK2;",
        "    clk.SYSCLKSource = RCC_SYSCLKSOURCE_HSI;",
        "    clk.AHBCLKDivider = RCC_SYSCLK_DIV1;",
        "    clk.APB1CLKDivider = RCC_HCLK_DIV1;",
        "    clk.APB2CLKDivider = RCC_HCLK_DIV1;",
        "    if (HAL_RCC_ClockConfig(&clk, FLASH_LATENCY_0) != HAL_OK) Error_Handler();",
        "}",
        "",
        "static void MX_GPIO_Init(void)",
        "{",
        "    GPIO_InitTypeDef gpio = {0};",
    ]
    ports = sorted({pin[1] for pin, _ in gpio})
    for port in ports:
        lines.append(f"    __HAL_RCC_GPIO{port}_CLK_ENABLE();")
    for pin, cfg in gpio:
        port, number = pin[1], int(pin[2:])
        mode = {"Input": "GPIO_MODE_INPUT", "Output": "GPIO_MODE_OUTPUT_PP",
                "Analog": "GPIO_MODE_ANALOG", "Alternate": "GPIO_MODE_AF_PP"}.get(cfg.get("mode"), "GPIO_MODE_INPUT")
        pull = {"None": "GPIO_NOPULL", "Pull-up": "GPIO_PULLUP", "Pull-down": "GPIO_PULLDOWN"}.get(cfg.get("pull"), "GPIO_NOPULL")
        speed = {"Low": "GPIO_SPEED_FREQ_LOW", "Medium": "GPIO_SPEED_FREQ_MEDIUM",
                 "High": "GPIO_SPEED_FREQ_HIGH", "Very high": "GPIO_SPEED_FREQ_VERY_HIGH"}.get(cfg.get("speed"), "GPIO_SPEED_FREQ_LOW")
        if cfg.get("mode") == "Output" and cfg.get("type") == "Open-drain":
            mode = "GPIO_MODE_OUTPUT_OD"
        lines += [f"    /* {pin}: {cfg.get('label', '')} */",
                  f"    gpio.Pin = GPIO_PIN_{number};", f"    gpio.Mode = {mode};",
                  f"    gpio.Pull = {pull};", f"    gpio.Speed = {speed};"]
        if cfg.get("mode") == "Output":
            level = "GPIO_PIN_SET" if cfg.get("level") == "High" else "GPIO_PIN_RESET"
            lines.append(f"    HAL_GPIO_WritePin(GPIO{port}, GPIO_PIN_{number}, {level});")
        lines.append(f"    HAL_GPIO_Init(GPIO{port}, &gpio);")
    lines += ["}", "", "void Error_Handler(void)", "{", "    __disable_irq();", "    while (1) { }", "}", "",
              "int main(void)", "{", "    HAL_Init();", "    SystemClock_Config();", "    MX_GPIO_Init();",
              "    while (1) { }", "}", ""]
    return "\n".join(lines)


class DesktopApi:
    def status(self) -> dict[str, Any]:
        cli = find_programmer_cli()
        if not cli:
            return {"ok": False, "cli_found": False, "connected": False,
                    "message": "STM32CubeProgrammer CLI не найден. Установите STM32CubeProgrammer."}
        try:
            code, output = run_stream([cli, "-l"], timeout=25)
            connected = code == 0 and ("ST-LINK" in output.upper() or "SN :" in output.upper() or "SERIAL" in output.upper())
            return {"ok": code == 0, "cli_found": True, "connected": connected,
                    "message": output or "Ответ от ST-LINK не получен."}
        except Exception as exc:
            return {"ok": False, "cli_found": True, "connected": False, "message": str(exc)}

    def choose_firmware(self) -> str | None:
        result = webview.windows[0].create_file_dialog(
            webview.OPEN_DIALOG, allow_multiple=False,
            file_types=("Firmware (*.hex;*.bin;*.elf)", "Intel HEX (*.hex)", "Binary (*.bin)", "ELF (*.elf)"))
        return result[0] if result else None

    def build_firmware(self, config_json: str) -> dict[str, Any]:
        emit("start", "Начало сборки прошивки STM32L152RET6")
        try:
            config = json.loads(config_json)
            gpio = validate_config(config)
            gcc = find_arm_gcc()
            if not gcc:
                raise RuntimeError("Не найден arm-none-eabi-gcc. Установите Arm GNU Toolchain (arm-none-eabi) и добавьте bin в PATH.")
            emit("info", "Проверка конфигурации завершена. GPIO: " + str(len(gpio)))
            cube = cube_root()
            project = user_workspace() / "STM32L152RET6_Firmware"
            if project.exists():
                shutil.rmtree(project)
            project.mkdir(parents=True)
            hal, device = make_sources(project, config, gpio, cube)
            cmsis = cube / "Drivers" / "CMSIS"
            source_files = [
                hal / "Src" / "stm32l1xx_hal.c",
                hal / "Src" / "stm32l1xx_hal_gpio.c",
                hal / "Src" / "stm32l1xx_hal_rcc.c",
                hal / "Src" / "stm32l1xx_hal_rcc_ex.c",
                hal / "Src" / "stm32l1xx_hal_cortex.c",
                hal / "Src" / "stm32l1xx_hal_flash.c",
                hal / "Src" / "stm32l1xx_hal_flash_ex.c",
                hal / "Src" / "stm32l1xx_hal_pwr.c",
                hal / "Src" / "stm32l1xx_hal_pwr_ex.c",
                project / "Core" / "Src" / "system_stm32l1xx.c",
                project / "Core" / "Src" / "main.c",
                project / "Core" / "Src" / "startup_stm32l152xe.s",
            ]
            for source in source_files:
                if not source.exists():
                    raise RuntimeError(f"Не найден исходный файл HAL/CMSIS: {source}")
            out = project / "build"
            out.mkdir()
            obj = out / "firmware.elf"
            command = [gcc, "-mcpu=cortex-m3", "-mthumb", "-O2", "-g3", "-ffunction-sections",
                       "-fdata-sections", "-Wall", "-Wextra", "-DSTM32L152xE", "-DUSE_HAL_DRIVER",
                       "-ICore/Inc", f"-I{hal / 'Inc'}", f"-I{device / 'Include'}",
                       f"-I{cmsis / 'Include'}", *[str(p) for p in source_files],
                       "-TSTM32L152RET6_FLASH.ld", "-Wl,--gc-sections", "-Wl,-Map=build/firmware.map",
                       "--specs=nano.specs", "--specs=nosys.specs", "-o", str(obj)]
            emit("stage", "Компиляция HAL, CMSIS и пользовательского кода…")
            code, output = run_stream(command, cwd=project, timeout=900)
            if code != 0:
                raise RuntimeError("Компилятор завершился с кодом " + str(code))
            objcopy = str(Path(gcc).with_name("arm-none-eabi-objcopy.exe" if os.name == "nt" else "arm-none-eabi-objcopy"))
            if not Path(objcopy).is_file():
                raise RuntimeError("Не найден arm-none-eabi-objcopy рядом с компилятором.")
            for fmt, args in [("hex", ["-O", " ihex"]), ("bin", ["-O", " binary"])]:
                output_file = out / f"firmware.{fmt}"
                fmt_args = ["-O", "ihex"] if fmt == "hex" else ["-O", "binary"]
                code, log = run_stream([objcopy, *fmt_args, str(obj), str(output_file)], cwd=project)
                if code != 0:
                    raise RuntimeError("Не удалось создать " + fmt.upper())
            emit("success", f"Сборка завершена. ELF/HEX/BIN: {out}")
            return {"ok": True, "project": str(project), "elf": str(obj),
                    "hex": str(out / "firmware.hex"), "bin": str(out / "firmware.bin"),
                    "message": "Прошивка успешно собрана."}
        except Exception as exc:
            emit("error", str(exc))
            return {"ok": False, "message": str(exc)}

    def flash(self, firmware_path: str) -> dict[str, Any]:
        emit("start", "Начало загрузки прошивки через ST-LINK / SWD")
        cli = find_programmer_cli()
        if not cli:
            return {"ok": False, "message": "Не найден STM32_Programmer_CLI.exe. Установите STM32CubeProgrammer."}
        firmware = Path(firmware_path).expanduser()
        if not firmware.is_file() or firmware.suffix.lower() not in {".hex", ".bin", ".elf"}:
            return {"ok": False, "message": "Выберите существующий файл прошивки .hex, .bin или .elf."}
        command = [cli, "-c", "port=SWD"]
        command += ["-w", str(firmware), "0x08000000"] if firmware.suffix.lower() == ".bin" else ["-w", str(firmware)]
        command += ["-v", "-rst"]
        try:
            code, output = run_stream(command, timeout=300)
            if code != 0:
                emit("error", "STM32CubeProgrammer завершился с кодом " + str(code))
                return {"ok": False, "message": output or "Ошибка STM32CubeProgrammer."}
            emit("success", "Запись, верификация и Reset завершены.")
            return {"ok": True, "message": output or "Прошивка загружена и проверена."}
        except Exception as exc:
            emit("error", str(exc))
            return {"ok": False, "message": str(exc)}


if __name__ == "__main__":
    html = app_root() / "index.html"
    if not html.exists():
        raise SystemExit(f"UI not found: {html}")
    webview.create_window("STM32L152RE Configurator", html.as_uri(),
                          js_api=DesktopApi(), width=1500, height=1000,
                          min_size=(1100, 750), background_color="#101827")
    webview.start()
