#!/usr/bin/env python3

import argparse
import ast
import re
from pathlib import Path


def manifest(path, edition):
    wanted = (
        {'english', 'telugu'}
        if edition == 'mixed'
        else {edition}
    )

    files = {}

    for node in ast.parse(path.read_text()).body:
        if not isinstance(node, ast.FunctionDef):
            continue

        if node.name not in wanted:
            continue

        for call in ast.walk(node):
            if (
                isinstance(call, ast.Call)
                and isinstance(call.func, ast.Name)
                and call.func.id == 'download'
            ):
                repo = ast.literal_eval(call.args[0])

                for name, size in ast.literal_eval(
                    call.args[2]
                ).items():
                    files[repo, name] = size

    if not files:
        raise ValueError('Empty model manifest')

    return files


def progress(log, files):
    stage, total = 1, 7
    label = 'Preparing installation'

    repo, current = '', ''
    done = set()

    reuse = integrity = final_check = False

    for raw in log.splitlines():
        line = raw.strip()

        m = re.fullmatch(
            r'=+\s*STAGE (\d+)/(\d+):\s*(.*?)\s*=+',
            line
        )

        if m:
            stage = int(m[1])
            total = int(m[2])
            label = m[3]

            repo, current = '', ''
            done.clear()

            reuse = integrity = final_check = False

        elif stage == 5:

            if line.startswith('Repository: '):
                repo = line[12:]
                current = ''

            elif line.startswith('Checking: '):
                name = line[10:]

                current = (
                    name if (repo, name) in files else ''
                )

            elif line.startswith('VERIFIED: '):
                key = repo, line[10:]

                if key in files:
                    done.add(key)
                    current = ''

            elif line == '[REUSE] All required models verified.':
                reuse = True

            elif line == '===== FINAL MODEL VERIFICATION =====':
                final_check = True

            elif line == 'MODEL PREPARATION: PASSED':
                integrity = True

    text = f'Stage {stage}/{total}: {label}'
    fraction = 0

    if stage == 5:

        size = sum(files[k] for k in done)
        maximum = sum(files.values())

        if reuse or integrity:
            fraction = 1 if integrity else 0.9

            if reuse:
                text += '\nExisting models verified'
                text += ' - no download needed'
            else:
                text += '\nModel preparation passed'

        else:
            fraction = 0.9 * size / maximum

            text += (
                f'\n{len(done)}/{len(files)} files size-checked'
                f'\n{size / 2**30:.2f} / '
                f'{maximum / 2**30:.2f} GiB'
                f' ({100 * size / maximum:.1f}%)'
            )

        if final_check and not integrity:
            text += '\nFinal SHA-256 verification'

        elif current and not integrity:
            text += '\nChecking/downloading: ' + current

    percent = min(
        99,
        max(
            0,
            int(100 * (stage - 1 + fraction) / max(total, 1))
        )
    )

    return percent, text


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument('log', type=Path)

    parser.add_argument(
        'edition',
        choices=['english', 'telugu', 'mixed']
    )

    parser.add_argument(
        '--zenity',
        action='store_true'
    )

    args = parser.parse_args()

    base = Path(__file__).resolve().parents[2]

    files = manifest(
        base / 'model_manager/download_models.py',
        args.edition
    )

    log = (
        args.log.read_text(errors='replace')
        if args.log.exists()
        else ''
    )

    percent, text = progress(log, files)

    if args.zenity:
        print(percent)
        print('# ' + text.replace('\n', ' | '))
    else:
        print(text)
        print(f'Milestone progress: {percent}%')


if __name__ == '__main__':
    main()
