"""Готовит исходники Telegram к сборке на Mac с Intel и Xcode 26.6.

Telegram 13.5 рассчитан на Xcode 27.1, но такие Mac GitHub почти не выдаёт.
Здесь убираются обращения к тому, чего нет до iOS 27, и берутся инструменты
для Intel. Если текст в исходниках другой, скрипт останавливается с ошибкой.
Запуск: python3 tools/xcode26.py <папка исходников>
"""
import os, re, sys
root = sys.argv[1]


def edit(path, *changes):
    full = os.path.join(root, path)
    text = open(full, encoding='utf-8', newline='').read()
    for old, new, count in changes:
        if text.count(old) != count:
            sys.exit(f'{path}: ждал {count}, нашёл {text.count(old)}: {old[:80]}')
        text = text.replace(old, new)
    open(full, 'w', encoding='utf-8', newline='').write(text)


def cut(path, start, end, new):
    """Заменяет кусок от start до end (end остаётся)."""
    full = os.path.join(root, path)
    text = open(full, encoding='utf-8', newline='').read()
    if text.count(start) != 1 or end not in text[text.index(start):]:
        sys.exit(f'{path}: не нашёл кусок {start[:80]}')
    a = text.index(start)
    b = text.index(end, a)
    open(full, 'w', encoding='utf-8', newline='').write(text[:a] + new + text[b:])


# Области экрана складного iPhone: API появился в iOS 27.1.
edit('submodules/Display/Source/ReservedArea.swift', (
    '    if #available(iOS 27.1, *) {\n        return view.reservedRegions(kind: .occlusion).filter(\\.isActive).map(\\.frame)\n    }\n', '', 1))
edit('submodules/Display/Source/WindowContent.swift', (
    '        if #available(iOS 27.1, *) {\n            return self.eventView.reservedRegions(kind: .division).first(where: \\.isActive)?.frame\n        }\n', '', 1))
# Показ экрана в звонках: остаётся прежний способ, через системное расширение.
edit('submodules/TelegramCallsUI/Sources/Screencast/ScreenCaptureKitScreencastSource.swift',
     ('#if canImport(ScreenCaptureKit)', '#if false', 4))
edit('submodules/TelegramCallsUI/BUILD', ('["-Wl,-weak_framework,ScreenCaptureKit"]', '[]', 1))
# Отладочная проверка SIM-карты.
cut('submodules/DebugSettingsUI/Sources/SimPlanStatusCheck.swift',
    '@available(iOS 27.0, *)\nprivate func authorizationName(', 'private func presentSimPlanStatusResult(',
    '@available(iOS 27.0, *)\n@MainActor\nprivate func runSimPlanStatusCheck(phoneNumber: String) async -> SimPlanStatusCheckReport {\n'
    '    return SimPlanStatusCheckReport(verdict: "NOT AVAILABLE in this build", details: [maskedPhoneNumber(phoneNumber), cellularLinesDescription(), deviceModelIdentifier()])\n}\n\n')
# Запрос геопозиции во встроенном браузере: до iOS 27 его решает сам WebKit.
cut('submodules/WebProxyTransport/Sources/WebProxyWebViewCarrier.swift',
    '    @available(macOS 27.0, iOS 27.0, *)\n    func webView(_ webView: WKWebView, requestGeolocationPermissionFor',
    '    /// Not macOS-only, and not optional: from iOS 18.4', '')
# Компилятор из Xcode 26.6 падает на этом модуле. Пробуем собрать его без оптимизации.
edit('submodules/TelegramUI/Components/ShareScreen/BUILD',
     ('"-warnings-as-errors",', '"-warnings-as-errors",\n        "-Onone",', 1))
# Инструменты сборки для Intel. Контрольные суммы из официальных релизов.
edit('versions.json',
     ('"xcode": "27.1"', '"xcode": "26.6"', 1),
     ('dd466352a3e4d3581b8898740ee1ff208866ccbe25f8d367c5dcb950219587e6', '14c9bcb01303b38192e0e2895051c1bcf19bf89d7e416f5aeeeb48b6b624cfbf', 1))
edit('MODULE.bazel',
     ('wasi-sdk-33.0-arm64-macos', 'wasi-sdk-33.0-x86_64-macos', 2),
     ('85c997a2665ead91673b5bb88b7d0df3fc8900df3bfa244f720d478187bbdc78', '18f3f201ba9734e6a4455b0b6410690395a55e9ffa9f6f5066f66083a94b93b3', 1),
     ('lean-4.34.1-darwin_aarch64', 'lean-4.34.1-darwin', 2),
     ('65f22a4f047738ec742667b3247e836a86ebf06eabc12655c3dee00637e37866', 'c2fee70250444e46c1106a27bddfef948d1e563eef431eaac05bb946b2f73d3a', 1))
print('Исходники готовы для Xcode 26.6 на Intel')
