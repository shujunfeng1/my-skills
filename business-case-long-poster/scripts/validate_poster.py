from pathlib import Path
import re
import sys


def main():
    if len(sys.argv) != 2:
        print('Usage: python validate_poster.py <html-path>')
        return 2

    path = Path(sys.argv[1])
    errors = []
    warnings = []

    if not path.is_file():
        print(f'ERROR: file not found: {path}')
        return 2

    try:
        text = path.read_text(encoding='utf-8')
    except UnicodeDecodeError as exc:
        print(f'ERROR: file is not valid UTF-8: {exc}')
        return 1

    required = {
        'doctype': '<!DOCTYPE html>',
        'utf8 meta': 'charset="UTF-8"',
        'poster container': 'class="poster"',
        'presenter block': 'class="presenter"',
        'steps section': 'class="steps"',
        'takeaways section': 'class="takeaways"',
    }
    for label, token in required.items():
        if token not in text:
            errors.append(f'missing {label}: {token}')

    forbidden = ['打印 / 保存 PDF', '全屏预览', 'class="toolbar"', '????']
    for token in forbidden:
        if token in text:
            errors.append(f'forbidden content found: {token}')

    if re.search(r'https?://', text, flags=re.IGNORECASE):
        errors.append('external URL found; the default poster must be self-contained')

    step_count = len(re.findall(r'<article class="step"', text))
    takeaway_count = len(re.findall(r'<div class="take"', text))
    if step_count < 3 or step_count > 5:
        errors.append(f'expected 3-5 step cards, found {step_count}')
    if takeaway_count != 4:
        errors.append(f'expected 4 takeaway cards, found {takeaway_count}')

    if re.search(r'\{\{[A-Z0-9_]+\}\}', text):
        warnings.append('unresolved template placeholders found')

    if not re.search(r'<meta\s+name="viewport"', text, flags=re.IGNORECASE):
        errors.append('missing viewport meta tag')

    print(f'File: {path}')
    print(f'Step cards: {step_count}')
    print(f'Takeaway cards: {takeaway_count}')
    for warning in warnings:
        print(f'WARNING: {warning}')
    for error in errors:
        print(f'ERROR: {error}')

    if errors:
        return 1
    print('PASS: structural checks completed')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
