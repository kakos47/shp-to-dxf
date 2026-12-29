import os, struct, tempfile, subprocess, unittest, pathlib
import ezdxf
BASE = pathlib.Path(__file__).resolve().parents[1]
def shp(t, records):
    body=b''.join(struct.pack('>2i',i+1,len(r)//2)+r for i,r in enumerate(records))
    return struct.pack('>7i',9994,0,0,0,0,0,(100+len(body))//2)+struct.pack('<2i8d',1000,t,*([0]*8))+body
def point(t,x,y,z=None,m=None):
    return struct.pack('<idd',t,x,y)+(struct.pack('<d',z) if z is not None else b'')+(struct.pack('<d',m) if m is not None else b'')
def parts(t, groups, z=None, m=None):
    pts=[p for g in groups for p in g]; indices=[]; off=0
    for g in groups: indices.append(off); off+=len(g)
    flat=[c for p in pts for c in p]
    prefix=struct.pack('<i4d2i',t,0,0,0,0,len(groups),len(pts))
    result=prefix+struct.pack('<'+'i'*len(indices),*indices)+struct.pack('<'+'d'*len(flat),*flat)
    if z is not None: result+=struct.pack('<'+'d'*(len(z)+2),min(z),max(z),*z)
    if m is not None: result+=struct.pack('<'+'d'*(len(m)+2),min(m),max(m),*m)
    return result
def multipoint(t,pts,z=None):
    flat=[c for p in pts for c in p]
    r=struct.pack('<i4di',t,0,0,0,0,len(pts))+struct.pack('<'+'d'*len(flat),*flat)
    if z is not None: r+=struct.pack('<'+'d'*(2+len(z)),min(z),max(z),*z)
    return r
class Converter(unittest.TestCase):
    def convert(self,data,flatten=False,ok=True):
        with tempfile.TemporaryDirectory() as d:
            src=pathlib.Path(d)/'data.shp'; dst=pathlib.Path(d)/'out.dxf';src.write_bytes(data)
            got=subprocess.run(['node',str(BASE/'tests/run.cjs'),str(src),str(dst),'flat' if flatten else ''],capture_output=True,text=True)
            if not ok:
                self.assertNotEqual(got.returncode,0,got.stdout);self.assertFalse(dst.exists());return
            self.assertEqual(got.returncode,0,got.stderr)
            doc=ezdxf.readfile(dst)
            audit=doc.audit()
            self.assertEqual(len(audit.errors),0,str(audit.errors))
            self.assertEqual(len(audit.fixes),0,str(audit.fixes))
            self.assertIn('TEST_LAYER',doc.layers)
            return list(doc.modelspace())
    def test_point_null(self):
        p=self.convert(shp(1,[point(1,7400000.123456,500000.123456),struct.pack('<i',0)]))
        self.assertEqual(len(p),1);self.assertEqual(tuple(p[0].dxf.location),(7400000.123456,500000.123456,0))
    def test_point_z(self):
        p=self.convert(shp(11,[point(11,10,20,123.456,7)]))
        self.assertEqual(tuple(p[0].dxf.location),(10,20,123.456))
    def test_point_m_not_z(self):
        p=self.convert(shp(21,[point(21,10,20,m=77)]))
        self.assertEqual(tuple(p[0].dxf.location),(10,20,0))
    def test_lines_separate(self):
        lines=self.convert(shp(3,[parts(3,[[(1,2),(3,4)],[(8,9),(10,11)]])]))
        self.assertEqual(len(lines),2)
        self.assertEqual([tuple(v) for v in lines[0].points()],[(1,2,0),(3,4,0)])
        self.assertFalse(lines[0].is_closed)
        self.assertEqual([tuple(v) for v in lines[1].points()],[(8,9,0),(10,11,0)])
    def test_polygon_hole(self):
        a=[(0,0),(0,10),(10,10),(10,0),(0,0)]
        b=[(2,2),(8,2),(8,8),(2,8),(2,2)]
        rings=self.convert(shp(5,[parts(5,[a,b])]))
        self.assertEqual(len(rings),2)
        for ent, ring in zip(rings,[a,b]):
            self.assertTrue(ent.is_closed)
            self.assertEqual([tuple(v)[:2] for v in ent.points()],ring[:-1])
    def test_z_and_flatten(self):
        raw=shp(13,[parts(13,[[(10,20),(11,21)]],z=[9,10])])
        p=self.convert(raw)[0]
        self.assertTrue(p.is_3d_polyline);self.assertEqual([tuple(v) for v in p.points()],[(10,20,9),(11,21,10)])
        p=self.convert(raw,True)[0]
        self.assertTrue(p.is_2d_polyline);self.assertEqual([tuple(v) for v in p.points()],[(10,20,0),(11,21,0)])
    def test_multipart_polygon_z(self):
        raw=shp(15,[parts(15,[[(0,0),(0,2),(2,0),(0,0)]],z=[0,1,2,0],m=[1,2,3,1])])
        poly=self.convert(raw)[0]
        self.assertTrue(poly.is_3d_polyline);self.assertTrue(poly.is_closed)
        self.assertEqual([tuple(v) for v in poly.points()],[(0,0,0),(0,2,1),(2,0,2)])
    def test_multi(self):
        pts=self.convert(shp(18,[multipoint(18,[(1,2),(4,5)],z=[3,6])]))
        self.assertEqual([tuple(p.dxf.location) for p in pts],[(1,2,3),(4,5,6)])
    def test_truncated(self):
        self.convert(shp(1,[point(1,10,20)])[:-2],ok=False)
    def test_unsupported(self):
        self.convert(shp(31,[struct.pack('<i',31)]),ok=False)
    def test_nan(self):
        self.convert(shp(1,[point(1,float('nan'),20)]),ok=False)
    def test_bad_parts(self):
        r=bytearray(parts(3,[[(1,2),(3,4)]]));struct.pack_into('<i',r,44,1)
        self.convert(shp(3,[r]),ok=False)
    def test_wrong_type(self):
        self.convert(shp(1,[point(21,1,2,m=8)]),ok=False)
if __name__=='__main__': unittest.main()
