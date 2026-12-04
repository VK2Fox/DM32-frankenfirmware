from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from contact_image import build
raw=bytearray(b'\xff'*(1024*24))
raw[0]=42
raw[1023*24]=99
Path('build/contacts.ffc').write_bytes(build(raw,20000))
try:
    build(b'',20000)
except ValueError:
    pass
else:
    raise AssertionError('invalid legacy size accepted')
