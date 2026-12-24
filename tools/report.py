"""Выводит ошибки из журнала пометкой: её видно на странице сборки без входа."""
import re, shutil, sys
lines = [re.sub(r'\x1b\[[0-9;]*[A-Za-z]', '', l).rstrip()[:400] for l in open(sys.argv[1], encoding='utf-8', errors='replace')]


def show(title, items):
    text = '\n'.join(items)[:12000]
    if text:
        text = text.replace('%', '%25').replace('\r', '').replace('\n', '%0A')
        sys.stdout.buffer.write(f'::error title={title}::{text}\n'.encode('utf-8'))


# Падение самого компилятора Swift: причина и место написаны рядом с «Stack dump».
crash = []
for i, l in enumerate(lines):
    if re.search(r'Stack dump:|SIL verification failed|SIL memory lifetime|Begin Error in Function|Assertion failed|please submit a bug report', l):
        crash += [x for x in lines[max(0, i - 6):i + 14] if 'swiftc ' not in x and 'swift-frontend -frontend' not in x]
    elif re.search(r'^\d+\.\s+While |^\d+\.\s+Compiling with|^In function:', l):
        crash.append(l)
show('Компилятор упал', list(dict.fromkeys(crash))[:90])
bad = [l for l in lines if re.search(r'error:|ERROR|FAILED|No space left|not found|Exception', l)]
show('Ошибки', list(dict.fromkeys(bad))[:60])
show('Конец журнала', [l for l in lines if l][-40:] + ['Свободно: %.1f ГБ' % (shutil.disk_usage('/').free / 2**30)])
