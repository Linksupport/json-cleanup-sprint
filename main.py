import os

JS = """const fs=require('fs');
const rows=JSON.parse(fs.readFileSync(0,'utf8'));
const seen=new Set(),out=[];
for(const r of rows)if(!seen.has(r.id)){seen.add(r.id);out.push(r);}
out.sort((a,b)=>a.id<b.id?-1:a.id>b.id?1:0);
console.log(JSON.stringify(out));
"""


def main():
    try:
        os.makedirs('/output', exist_ok=True)
        path = '/output/entry.txt'
        with open(path, 'w', encoding='utf-8') as f:
            f.write(JS)
    except OSError:
        os.makedirs('output', exist_ok=True)
        with open(os.path.join('output', 'entry.txt'), 'w', encoding='utf-8') as f:
            f.write(JS)
    print(JS, end='')


if __name__ == '__main__':
    main()
