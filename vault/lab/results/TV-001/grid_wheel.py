"""Reference reader by Powei Lin, BSD-3-Clause. Import the verified pure Python wheel without installing."""
import hashlib,urllib.request,zipfile,sys
from pathlib import Path
URL='https://files.pythonhosted.org/packages/2b/e1/d3a77ef009d17c8b192a6014aa267b7c94c9bc2163eddc41fe1a71ac568d/aprilgrid-0.5.0-py3-none-any.whl'
DIGEST='52e3aa4de23cb5c67edd1610897be095ac46d563f282a98cd2ad7f7bf75e9181'
TARGET=Path(__file__).resolve().parents[2]/'.runtime'/'markers'/URL.split('/')[-1]
def grid_class():
    assert hashlib.sha256(TARGET.read_bytes()).hexdigest()==DIGEST
    sys.path.insert(0,str(TARGET))
    from aprilgrid import Detector
    assert sys.modules['aprilgrid'].__file__.startswith(str(TARGET))
    return Detector
if __name__=='__main__':
    if not TARGET.is_file():
        TARGET.parent.mkdir(exist_ok=True,parents=True)
        with urllib.request.urlopen(URL,timeout=60) as f:b=f.read(50000)
        assert hashlib.sha256(b).hexdigest()==DIGEST
        with TARGET.open('xb') as f:f.write(b)
    assert hashlib.sha256(TARGET.read_bytes()).hexdigest()==DIGEST
    with zipfile.ZipFile(TARGET) as z:print(z.read('aprilgrid-0.5.0.dist-info/licenses/LICENSE').decode().splitlines()[:3],DIGEST)
