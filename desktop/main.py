from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import webview


def app_root() -> Path:
    if getattr(sys, 'frozen', False):
        return Path(getattr(sys, '_MEIPASS', Path(sys.executable).parent))
    return Path(__file__).resolve().parents[1]


def find_programmer_cli() -> str | None:
    configured = os.environ.get('STM32_PROGRAMMER_CLI')
    candidates = [
        configured,
        shutil.which('STM32_Programmer_CLI'),
        os.path.join(os.environ.get('ProgramFiles', r'C:\Program Files'), 'STMicroelectronics', 'STM32Cube', 'STM32CubeProgrammer', 'bin', 'STM32_Programmer_CLI.exe'),
        os.path.join(os.environ.get('ProgramFiles(x86)', r'C:\Program Files (x86)'), 'STMicroelectronics', 'STM32Cube', 'STM32CubeProgrammer', 'bin', 'STM32_Programmer_CLI.exe'),
    ]
    for item in candidates:
        if item and Path(item).is_file():
            return str(Path(item))
    return None


class StLinkApi:
    def status(self) -> dict[str, Any]:
        cli = find_programmer_cli()
        if not cli:
            return {'ok': False, 'cli_found': False, 'connected': False, 'message': 'STM32CubeProgrammer CLI не найден. Установите STM32CubeProgrammer или задайте STM32_PROGRAMMER_CLI.'}
        try:
            result = subprocess.run([cli, '-l'], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=20, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
            output = (result.stdout or '') + '\n' + (result.stderr or '')
            connected = result.returncode == 0 and ('ST-LINK' in output.upper() or 'SN :' in output.upper() or 'SERIAL' in output.upper())
            return {'ok': result.returncode == 0, 'cli_found': True, 'connected': connected, 'message': output.strip() or ('ST-LINK найден' if connected else 'CLI выполнен, но устройство не обнаружено.')}
        except subprocess.TimeoutExpired:
            return {'ok': False, 'cli_found': True, 'connected': False, 'message': 'Истекло время ожидания ответа ST-LINK.'}
        except Exception as exc:
            return {'ok': False, 'cli_found': True, 'connected': False, 'message': str(exc)}

    def choose_firmware(self) -> str | None:
        result = webview.windows[0].create_file_dialog(webview.OPEN_DIALOG, allow_multiple=False, file_types=('Firmware (*.hex;*.bin;*.elf)', 'Intel HEX (*.hex)', 'Binary (*.bin)', 'ELF (*.elf)'))
        return result[0] if result else None

    def flash(self, firmware_path: str) -> dict[str, Any]:
        cli = find_programmer_cli()
        if not cli:
            return {'ok': False, 'message': 'Не найден STM32_Programmer_CLI.exe. Установите STM32CubeProgrammer.'}
        firmware = Path(firmware_path).expanduser()
        if not firmware.is_file() or firmware.suffix.lower() not in {'.hex', '.bin', '.elf'}:
            return {'ok': False, 'message': 'Выберите существующий файл прошивки .hex, .bin или .elf.'}
        command = [cli, '-c', 'port=SWD']
        command += ['-w', str(firmware), '0x08000000'] if firmware.suffix.lower() == '.bin' else ['-w', str(firmware)]
        command += ['-v', '-rst']
        try:
            result = subprocess.run(command, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=240, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
            output = ((result.stdout or '') + '\n' + (result.stderr or '')).strip()
            return {'ok': result.returncode == 0, 'returncode': result.returncode, 'message': output or ('Прошивка завершена.' if result.returncode == 0 else 'Ошибка STM32CubeProgrammer.')}
        except subprocess.TimeoutExpired:
            return {'ok': False, 'message': 'Прошивка превысила лимит ожидания 240 секунд.'}
        except Exception as exc:
            return {'ok': False, 'message': str(exc)}


if __name__ == '__main__':
    html = app_root() / 'index.html'
    if not html.exists():
        raise SystemExit(f'UI not found: {html}')
    window = webview.create_window('STM32L152RE Configurator', html.as_uri(), js_api=StLinkApi(), width=1500, height=950, min_size=(1050, 700), background_color='#101827')
    webview.start()
