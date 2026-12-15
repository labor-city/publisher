import copy, json, tempfile, unittest
from pathlib import Path
from validate_catalog import validate
class ValidationTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.root=Path(self.tmp.name)
        self.path=self.root/'games/studio/game/game.json'
        self.path.parent.mkdir(parents=True)
        (self.path.parent/'assets').mkdir()
        self.data=json.loads((Path(__file__).resolve().parents[1]/'examples/game.json').read_text())
        self.data['slug']='game';self.data['developer']['slug']='studio';self.data['links']['play']='https://labor.city/numora/play/'
        for name in ['cover','icon','screenshot-01']:
            (self.path.parent/f'assets/{name}.webp').write_bytes(b'RIFF'+b'\x00'*4+b'WEBP'+b'\x00'*4)
    def tearDown(self): self.tmp.cleanup()
    def check(self):
        self.path.write_text(json.dumps(self.data))
        return validate(self.path,self.root)
    def test_valid_structure(self): self.assertEqual(self.check()['slug'],'game')
    def test_wrong_slug(self):
        self.data['slug']='wrong'
        with self.assertRaises(ValueError): self.check()
    def test_no_rights(self):
        self.data['rightsConfirmed']=False
        with self.assertRaises(ValueError): self.check()
    def test_bad_link(self):
        self.data['links']['play']='javascript:alert(1)'
        with self.assertRaises(ValueError): self.check()
    def test_private_ip(self):
        self.data['links']['play']='https://127.0.0.1/'
        with self.assertRaises(ValueError): self.check()
    def test_traversal(self):
        self.data['media']['cover']='../cover.webp'
        with self.assertRaises(ValueError): self.check()
    def test_extra_file(self):
        (self.path.parent/'bad.js').write_text('bad')
        with self.assertRaises(ValueError): self.check()
    def test_bad_signature(self):
        (self.path.parent/'assets/cover.webp').write_text('not image')
        with self.assertRaises(ValueError): self.check()
if __name__=='__main__': unittest.main()
