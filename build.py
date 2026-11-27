#!/usr/bin/env python3
"""Builds the two archives the prompt downloads: hal-sky-assets.tar.gz (fonts, model) and hal-sky-code.tar.gz (code).
Run after changing the engine: python3 build.py"""
import os
import tarfile
import gzip

HERE = os.path.dirname(os.path.abspath(__file__))


def add(tar, rel):
    p = os.path.join(HERE, rel)
    info = tar.gettarinfo(p, arcname=rel)
    info.mtime = 0
    info.uid = info.gid = 0
    info.uname = info.gname = ''
    with open(p, 'rb') as f:
        tar.addfile(info, f)


def build(name, files, out_dir):
    out = os.path.join(out_dir, name)
    with open(out, 'wb') as raw:
        with gzip.GzipFile(fileobj=raw, mode='wb', mtime=0) as gz:
            with tarfile.open(fileobj=gz, mode='w') as tar:
                for rel in files:
                    add(tar, rel)
    print(name, os.path.getsize(out) // 1024, 'KB', len(files), 'files')


if __name__ == '__main__':
    import sys
    out_dir = sys.argv[1] if len(sys.argv) > 1 else HERE
    assets = sorted('assets/' + d + '/' + f for d in ('fonts', 'models') for f in os.listdir(os.path.join(HERE, 'assets', d)))
    code = ['run.py', 'README.md', 'LICENSES.md', 'VERSION'] + sorted('sky/' + f for f in os.listdir(os.path.join(HERE, 'sky')) if f.endswith('.py'))
    build('hal-sky-assets.tar.gz', assets + ['LICENSES.md'], out_dir)
    build('hal-sky-code.tar.gz', code, out_dir)
