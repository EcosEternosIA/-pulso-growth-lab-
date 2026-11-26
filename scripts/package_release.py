"""Create reproducible portfolio source archive and static-preview archive."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT.parent
IGNORE={'__pycache__','.DS_Store','runtime','.pytest_cache'}

def write_zip(path,files,prefix=''):
    with ZipFile(path,'w',compression=ZIP_DEFLATED,compresslevel=8) as z:
        for f in sorted(files):
            arc=(Path(prefix)/f.relative_to(ROOT)).as_posix() if prefix else f.relative_to(ROOT).as_posix()
            z.write(f,arc)
    print(path.name, 'files=',len(files),'size=',path.stat().st_size)

def included(f):
    return not any(x in IGNORE for x in f.relative_to(ROOT).parts) and f.is_file() and not f.name.startswith('preview-') and f.suffix not in ('.pyc','.zip')
files=[x for x in ROOT.rglob('*') if included(x)]
write_zip(OUT/'PULSO_Growth_Lab_GitHub_Complete.zip',files,'pulso-growth-lab')
site=[x for x in (ROOT/'public').rglob('*') if x.is_file()]
with ZipFile(OUT/'PULSO_Growth_Lab_Static_Demo.zip','w',ZIP_DEFLATED,compresslevel=8) as z:
    for f in sorted(site):z.write(f,f.relative_to(ROOT/'public'))
print('Static preview files=',len(site),'size=',(OUT/'PULSO_Growth_Lab_Static_Demo.zip').stat().st_size)
