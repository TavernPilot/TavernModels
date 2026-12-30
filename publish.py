"""Publish networks for the advisor, see README.md."""

import argparse
import datetime
import hashlib
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPOSITORY = 'TavernPilot/TavernModels'
INDEX = ROOT / 'index.json'
FILE = 'networks.safetensors'
ABOUT = {'description', 'tags', 'training', 'results', 'link'}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('networks', type=Path)
    cli.add_argument('--program', type=Path, required=True, help='the tavern-advisor that is going to use them')
    cli.add_argument('--optional', action='store_true', help='to choose from, but not the recommended ones')
    args = cli.parse_args()
    run('git', 'pull', '--quiet', '--ff-only')
    models = json.loads(INDEX.read_text())['models'] if INDEX.exists() else []

    hello = greeting(args.program, args.networks)
    name, sha256 = hello['model']['name'], hashlib.sha256(args.networks.read_bytes()).hexdigest()
    assert hello['model']['identity'] == sha256
    if any(model['name'] == name for model in models):
        raise SystemExit(f'{name} is published already')
    page = f'https://github.com/{REPOSITORY}/releases'
    about = json.loads((ROOT / f'models/{name}.json').read_text())
    if wrong := about.keys() ^ ABOUT - {'link'}:
        raise SystemExit(f'models/{name}.json: {", ".join(wrong)} is missing or unknown')
    new = {'name': name, 'layout': hello['layout'], 'sha256': sha256, 'size': args.networks.stat().st_size,
           'urls': [f'{page}/download/{name}/{FILE}'], 'published': datetime.date.today().isoformat(),
           'link': f'{page}/tag/{name}'} | about
    # The first one for a layout is recommended.
    models = [*models, new] if args.optional else [new, *models]

    # The file has to be there before anybody is told about it.
    with tempfile.TemporaryDirectory() as folder:
        file = shutil.copy(args.networks, Path(folder) / FILE)
        run('gh', 'release', 'create', name, file, '--repo', REPOSITORY, '--title', name, '--notes', notes(new))
    INDEX.write_text(json.dumps({'models': models}, indent=2, ensure_ascii=False) + '\n')
    run('git', 'add', INDEX, ROOT / 'models')
    run('git', 'commit', '--quiet', '--message', f'publish {name}')
    run('git', 'push', '--quiet')
    print(f'{name} is published, sha256 {sha256}')


def notes(model):
    training, results = model['training'], model['results']
    return f"""{model['description']['zhCn']}

{model['description']['enUs']}

| | |
| --- | --- |
| 训练 | `{training['run']}` 第 {training['round']} 轮 |
| 考试 | 平均名次 {results['averagePlace']}，前四 {results['topFour']:.1%} |
| 标签 | {', '.join(model['tags'])} |
| 大小 | {model['size'] / 1e6:.1f} MB |
| SHA-256 | `{model['sha256']}` |
"""


def greeting(program, networks):
    """What the program says about itself with these networks. It ends when nobody asks anything."""
    said = subprocess.run([program, networks], stdin=subprocess.DEVNULL, capture_output=True, text=True)
    if said.returncode:
        raise SystemExit(f'the program does not start with them: {said.stderr.strip()}')
    return json.loads(said.stdout.splitlines()[0])


def run(*command):
    subprocess.run(command, cwd=ROOT, check=True)


if __name__ == '__main__':
    main()
