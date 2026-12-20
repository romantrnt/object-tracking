"""Load an unmodified, checksummed AllanTools release in a private lab directory."""
import sys,urllib.request,zipfile,hashlib,io
from pathlib import Path
FOLDER=Path(__file__).resolve().parents[2]/'.runtime'/'allan'
URL='https://files.pythonhosted.org/packages/e4/a1/d32722ff0475739230c28d3f1194cf16d360d4b328ff590f8ea4a00e6fca/allantools-2024.6-py3-none-any.whl'
DIGEST='0d0d20e3c45245c4aff5346c59ae0f6e56ed61e691e481a06ffbab94875df2c9'
def load(fetch=False):
    p=FOLDER/URL.split('/')[-1]
    if fetch and not p.exists():
        with urllib.request.urlopen(URL,timeout=60) as f:b=f.read(50000)
        assert hashlib.sha256(b).hexdigest()==DIGEST
        p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb') as f:f.write(b)
    b=p.read_bytes();assert hashlib.sha256(b).hexdigest()==DIGEST
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        for name in z.namelist():
            assert name.startswith(('allantools/','allantools-2024.6.dist-info/')) and '..' not in name
            d=FOLDER/name
            if fetch and not d.exists():
                d.parent.mkdir(exist_ok=True,parents=True)
                with d.open('xb') as f:f.write(z.read(name))
            assert d.read_bytes()==z.read(name)
    sys.path.insert(0,str(FOLDER))
    import allantools
    assert Path(allantools.__file__).is_relative_to(FOLDER)
    return allantools
if __name__=='__main__':print(load(True).__version__,DIGEST)
