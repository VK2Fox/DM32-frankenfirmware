import sys, pathlib, unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"tools"))
from pistar_directory import parse, merge, SOURCES
class Tests(unittest.TestCase):
 def test_bm(self):
  r=parse(SOURCES[0],"# header\n101;0;Example;Test\n102;2;Private;Test")
  self.assertEqual(len(r),1)
  self.assertEqual(r[0]["address"],"101")
 def test_html(self):
  self.assertEqual(parse(SOURCES[1],"<table><tr><td>TG 101</td><td>Example</td></tr></table>")[0]["address"],"101")
 def test_networks_and_custom(self):
  a=parse(SOURCES[0],"101;0;Example;Test")[0]
  b=parse(SOURCES[1],"<tr><td>TG 101</td><td>Other</td></tr>")[0]
  self.assertEqual(len(merge([a,b],[])),2)
  self.assertEqual(len(merge([a,b],[dict(a,hidden="1")])),1)
  self.assertEqual(merge([a],[dict(a,name="Mine")])[0]["name"],"Mine")
 def test_modes(self):
  self.assertEqual(parse(SOURCES[6],"9999;Unlink;Test")[0]["kind"],"gateway_command")
  self.assertEqual(parse(SOURCES[8],"00001;Example;Test;host;123;000;")[0]["address"],"00001")
  self.assertEqual(parse(SOURCES[13],"001;host;4004")[0]["address"],"XLX001")
  self.assertEqual(parse(SOURCES[14],"M17-001 host 17000")[0]["address"],"M17-001")
 def test_empty(self):
  with self.assertRaises(ValueError): parse(SOURCES[0],"<html>error</html>")
if __name__=="__main__": unittest.main()
