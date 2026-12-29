"""Additional release checks, synthetic data only; original converter unchanged."""
import pathlib,subprocess,tempfile,unittest,struct,re,json
import ezdxf
from test_converter import shp,point,parts,multipoint
BASE=pathlib.Path(__file__).resolve().parents[1]
class ReleaseTests(unittest.TestCase):
 def convert(self,raw,ok=True,flatten=False):
  with tempfile.TemporaryDirectory() as d:
   src=pathlib.Path(d)/'test.shp'; dst=pathlib.Path(d)/'test.dxf';src.write_bytes(raw)
   result=subprocess.run(['node',str(BASE/'tests/run.cjs'),str(src),str(dst),'flat' if flatten else ''],capture_output=True,text=True)
   if not ok:
    self.assertNotEqual(result.returncode,0);self.assertFalse(dst.exists());return
   self.assertEqual(result.returncode,0,result.stderr)
   doc=ezdxf.readfile(dst);self.assertEqual(doc.dxfversion,'AC1009')
   audit=doc.audit();self.assertFalse(audit.errors);self.assertFalse(audit.fixes)
   return list(doc.modelspace())
 def test_original_synthetic_sample(self):
  sample=BASE/'Example-polygon.shp'
  reference=ezdxf.readfile(BASE/'Example-polygon.dxf')
  audit=reference.audit();self.assertFalse(audit.errors);self.assertFalse(audit.fixes)
  rings=self.convert(sample.read_bytes()); originals=list(reference.modelspace())
  self.assertEqual(len(rings),2);self.assertEqual(len(originals),2)
  for got,expected,width in zip(rings,originals,(100,60)):
   self.assertTrue(got.is_closed)
   actual=[tuple(v) for v in got.points()]
   self.assertEqual(actual,[tuple(v) for v in expected.points()])
   self.assertEqual(max(v[0] for v in actual)-min(v[0] for v in actual),width)
   self.assertEqual(max(v[1] for v in actual)-min(v[1] for v in actual),width)
 def test_invalid_header_magic(self):
  raw=bytearray(shp(1,[point(1,1,2)]));struct.pack_into('>i',raw,0,123);self.convert(raw,ok=False)
 def test_null_only_and_record_length(self):
  self.convert(shp(0,[struct.pack('<i',0)]),ok=False)
  raw=bytearray(shp(1,[point(1,1,2)]));struct.pack_into('>i',raw,104,1);self.convert(raw,ok=False)
 def test_multipart_m_preserves_xy_not_m(self):
  raw=shp(23,[parts(23,[[(1,2),(3,4)],[(10,20),(30,40)]],m=[100,200,300,400])])
  lines=self.convert(raw);self.assertEqual(len(lines),2)
  self.assertEqual([tuple(v) for v in lines[1].points()],[(10,20,0),(30,40,0)])
 def test_flatten_multipoint_z(self):
  points=self.convert(shp(18,[multipoint(18,[(1,2),(3,4)],z=[99,101])]),flatten=True)
  self.assertEqual([tuple(e.dxf.location) for e in points],[(1,2,0),(3,4,0)])
 def test_layer_injection_and_layer_zero(self):
  html=BASE/'SHP-to-DXF.html'
  js="""const fs=require('fs'),vm=require('vm'); const src=fs.readFileSync(process.argv[1],'utf8').match(/<script id="core">([\\s\\S]*?)<\\/script>/)[1];const ctx={};vm.createContext(ctx);vm.runInContext(src,ctx);const b=Buffer.from(process.argv[2],'hex');const a=b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength);let invalid=0;for(const layer of ['A\\r\\n0\\r\\nPOINT','bad space','<tag>','X'.repeat(32)]){try{ctx.convertShp(a,{layer});}catch(e){invalid++;}}if(invalid!==4)process.exit(1);const result=ctx.convertShp(a,{layer:'0'});process.stdout.write(result.dxf);"""
  raw=shp(1,[point(1,1,2)])
  result=subprocess.run(['node','-e',js,str(html),raw.hex()],capture_output=True)
  self.assertEqual(result.returncode,0,result.stderr)
  with tempfile.TemporaryDirectory() as d:
   f=pathlib.Path(d)/'test.dxf';f.write_bytes(result.stdout)
   doc=ezdxf.readfile(f);self.assertFalse(doc.audit().errors)
   self.assertEqual(doc.modelspace()[0].dxf.layer,'0')
 def test_no_external_runtime_resources(self):
  html=(BASE/'SHP-to-DXF.html').read_text(encoding='utf-8')
  self.assertNotRegex(html,r'(?i)https?://|<script[^>]+src=|<link[^>]+href=|@import|\bfetch\s*\(|XMLHttpRequest|WebSocket')
  self.assertNotIn('innerHTML',html)
if __name__=='__main__':unittest.main()
