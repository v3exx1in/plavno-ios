"""Выводит ошибки из журнала пометкой: её видно на странице сборки без входа."""
import re, shutil, sys
lines = [re.sub(r'\x1b\[[0-9;]*[A-Za-z]', '', l).rstrip()[:400] for l in open(sys.argv[1], encoding='utf-8', errors='replace')]


def show(title, items):
    text = '\n'.join(items)[:12000]
    if text:
        text = text.replace('%', '%25').replace('\r', '').replace('\n', '%0A')
        sys.stdout.buffer.write(f'::error title={title}::{text}\n'.encode('utf-8'))


bad = [l for l in lines if re.search(r'error:|ERROR|FAILED|No space left|not found|Exception', l)]
show('Ошибки', list(dict.fromkeys(bad))[:60])
show('Конец журнала', [l for l in lines if l][-40:] + ['Свободно: %.1f ГБ' % (shutil.disk_usage('/').free / 2**30)])
