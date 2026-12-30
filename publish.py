# /// script
# requires-python = ">=3.12"
# dependencies = ["cryptography"]
# ///
"""Publish networks for the advisor, see README.md."""

import argparse
import base64
import hashlib
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

from cryptography.hazmat.primitives.serialization import load_pem_private_key

ROOT = Path(__file__).resolve().parent
REPOSITORY = 'TavernPilot/TavernModels'
INDEX = ROOT / 'index.json'
FILE = 'networks.safetensors'


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('networks', type=Path)
    cli.add_argument('--program', type=Path, required=True, help='the tavern-advisor that is going to use them')
    cli.add_argument('--key', type=Path, default=Path.home() / '.config/tavernpilot/models.pem')
    args = cli.parse_args()
    key = load_pem_private_key(args.key.read_bytes(), None)
    run('git', 'pull', '--quiet', '--ff-only')
    index = json.loads(json.loads(INDEX.read_text())['index']) if INDEX.exists() else {'networks': []}

    hello = greeting(args.program, args.networks)
    name, sha256 = hello['model']['name'], hashlib.sha256(args.networks.read_bytes()).hexdigest()
    assert hello['model']['identity'] == sha256
    new = {'name': name, 'layout': hello['layout'], 'sha256': sha256, 'size': args.networks.stat().st_size,
           'urls': [f'https://github.com/{REPOSITORY}/releases/download/{name}/{FILE}']}
    index['networks'] = [old for old in index['networks'] if old['layout'] != new['layout']] + [new]

    # The file has to be there before anybody is told about it.
    with tempfile.TemporaryDirectory() as folder:
        file = shutil.copy(args.networks, Path(folder) / FILE)
        run('gh', 'release', 'create', name, file, '--repo', REPOSITORY, '--title', name,
            '--notes', f'SHA-256 `{sha256}`')
    text = json.dumps(index)
    signed = {'index': text, 'signature': base64.b64encode(key.sign(text.encode())).decode()}
    INDEX.write_text(json.dumps(signed, indent=2) + '\n')
    run('git', 'add', INDEX)
    run('git', 'commit', '--quiet', '--message', f'publish {name}')
    run('git', 'push', '--quiet')
    print(f'{name} is published, sha256 {sha256}')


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
