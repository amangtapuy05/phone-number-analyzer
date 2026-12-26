import csv,json,subprocess,sys
from pathlib import Path
from tempfile import TemporaryDirectory
app=Path(sys.argv[1]).resolve()
n='0812345678'
with TemporaryDirectory() as d:
    Path(d,'input.txt').write_text(n+'\n+62812345678\nabc\n0812\n0218350123\n')
    args=[n,'input.txt',n,'0218350123',n,n,'Hubungi +62 812-345-678 sekarang','input.txt','ID','112',n,n+'\n+62812345678',n,'data','data','data']
    cmd=''.join(f'{i}\n{a}\n' for i,a in enumerate(args,1))+'2\ninput.txt\n14\nbatch\n15\nbatch\nR\nUS\n10\n911\n00\n'
    out=subprocess.check_output([sys.executable,str(app)],cwd=d,text=True,input=cmd)
    for key in ('Telkomsel','Jabodetabek','Asia/Jakarta','EXACT_MATCH','MOBILE','Baris              1, 2','Posisi','Pola_internasional','Darurat            True','Valid 3  | Tidak valid 2'):
        assert key in out,key
    assert '0812' in Path(d,'data.txt').read_text()
    assert json.loads(Path(d,'data.json').read_text())[0]['Awalan']=='0812'
    rows=json.loads(Path(d,'batch.json').read_text())
    assert len(rows)==5 and rows[0]['E164']==rows[1]['E164'] and not rows[2]['Valid']
    assert len(list(csv.DictReader(Path(d,'batch.csv').open())))==5
    print('OK 16 menu')

# Periksa tata letak dan navigasi tanpa menunggu pemuatan metadata wilayah.
import os
for cols in (36, 80):
    menu = subprocess.check_output(
        [sys.executable, str(app), "--no-color"],
        input="09\nID\nM\n00\n", text=True,
        env={**os.environ, "COLUMNS": str(cols)},
    )
    assert "\x1b" not in menu
    assert menu.count("PHONE NUMBER ANALYZER") == 2
    assert "1 hasil" in menu
    assert ("NOMOR" in menu.split("DAFTAR & TEKS")[0].splitlines()[-1]) == (cols == 80)
print("OK tata letak dan navigasi")
