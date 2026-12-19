#!/usr/bin/env python3
"""Builds the two archives the prompt downloads: hal-p3d-assets.tar.gz (fonts, map) and hal-p3d-code.tar.gz (code).
Run after changing the engine: python3 build.py"""
import os, tarfile, gzip
HERE = os.path.dirname(os.path.abspath(__file__))
def add(tar, rel):
    p = os.path.join(HERE, rel); info = tar.gettarinfo(p, arcname=rel); info.mtime = 0; info.uid = info.gid = 0; info.uname = info.gname = ''
    with open(p, 'rb') as f: tar.addfile(info, f)
def build(name, files, out_dir):
    out = os.path.join(out_dir, name)
    with open(out, 'wb') as raw:
        with gzip.GzipFile(fileobj=raw, mode='wb', mtime=0) as gz:
            with tarfile.open(fileobj=gz, mode='w') as tar:
                for rel in files: add(tar, rel)
    print(name, os.path.getsize(out) // 1024, 'KB', len(files), 'files')
if __name__ == '__main__':
    import sys
    out_dir = sys.argv[1] if len(sys.argv) > 1 else HERE
    assets = sorted('assets/fonts/' + f for f in os.listdir(os.path.join(HERE, 'assets', 'fonts'))) + ['assets/world.json']
    code = ['run.py', 'README.md', 'LICENSES.md', 'VERSION'] + sorted('p3d/' + f for f in os.listdir(os.path.join(HERE, 'p3d')) if f.endswith('.py'))
    build('hal-p3d-assets.tar.gz', assets + ['LICENSES.md'], out_dir)
    build('hal-p3d-code.tar.gz', code, out_dir)
