"""Python 3.9+. Check the ZIP files, extract into a new directory and verify all contents."""
from pathlib import Path, PurePosixPath
import os
import csv
import hashlib
import json
import re
import zipfile

def need(good, detail):
    if not good:
        raise ValueError(detail)

def checksum(p):
    m=hashlib.sha256()
    with p.open('rb') as f:
        for buf in iter(lambda:f.read(1024*1024),b''):
            m.update(buf)
    return m.hexdigest()

def main():
    root=Path(__file__).resolve().parent
    target=root/'Prism'
    with (root/'PACKS.csv').open(encoding='utf-8',newline='') as stream:
        items=list(csv.DictReader(stream))
    need(len(items)>1 and items[0]['archive']=='Prism_7194.zip','core')
    seen=set()
    for item in items:
        name=item['archive']
        need(re.fullmatch(r'Prism_7194(?:_SH0[1-5]0_\d{4}_\d{4})?\.zip',name),name)
        f=root/name
        need(f.is_file() and not f.is_symlink() and f.stat().st_size==int(item['bytes']),name)
        need(checksum(f)==item['sha256'],name)
        with zipfile.ZipFile(f) as z:
            need(len(z.namelist())==int(item['files']),name)
            for i in z.infolist():
                p=PurePosixPath(i.filename)
                need(p.parts[0]=='Prism' and 1<len(p.parts)<=4 and not any(
                    k in ('','..','.') or k.startswith('.') or any(c in k for c in ':\\\0') for k in p.parts),i.filename)
                need(p.as_posix()==i.filename and not i.is_dir() and i.file_size<10000000 and i.filename.lower() not in seen,i.filename)
                seen.add(i.filename.lower())
    need(len(seen)==223,'inventory')
    print('Archives verified:',len(items))
    if target.exists():
        raise FileExistsError('Prism already exists. Use a fresh copy to preserve any edits.')
    target.mkdir()
    for item in items:
        with zipfile.ZipFile(root/item['archive']) as z:
            for info in z.infolist():
                out=root.joinpath(*PurePosixPath(info.filename).parts)
                out.parent.mkdir(exist_ok=True,parents=True)
                need(target.resolve() in out.resolve().parents,out)
                with out.open('xb') as dest:
                    dest.write(z.read(info))
    hashes={line.split('  ',1)[1]:line[:64] for line in (target/'SHA256SUMS.txt').read_text(encoding='utf8').splitlines()}
    files={p.relative_to(target).as_posix():checksum(p) for p in target.rglob('*') if p.is_file() and p.name!='SHA256SUMS.txt'}
    need(hashes==files and len(files)==222,'SHA256SUMS')
    data=json.loads((target/'manifest.json').read_text(encoding='utf-8'))
    need(len(data['files'])==221,'manifest')
    for f in data['files']:
        need(files[f['file']]==f['sha256'] and (target/f['file']).stat().st_size==f['bytes'],f['file'])
    print('Files verified: 223 (222 SHA-256 entries and SHA256SUMS.txt)')
    count=0
    with (target/'shotlist.csv').open(encoding='utf8',newline='') as file:
        for row in csv.DictReader(file):
            a,b=int(row['start']),int(row['end'])
            need(a==count+1 and b-a+1==int(row['frames']) and row['fps']=='24',row['shot'])
            for t in range(a,b+1):
                f=target/'04_render'/row['shot']/('PA_%04d.png'%t)
                with f.open('rb') as r:
                    h=r.read(26)
                need(h[:8]==b'\x89PNG\r\n\x1a\n' and h[12:26]==b'IHDR\x00\x00\x05\x00\x00\x00\x02\xd0\x10\x02',f.name)
                count+=1
    need(count==192,'frame count')
    print('Frames verified: 192 RGB16 PNG, 1280x720, 24 fps, 8 seconds')
    print('Open Prism/07_output/Prism.mp4 or Prism/01_project/Prism.blend')

if __name__=='__main__':
    main()
