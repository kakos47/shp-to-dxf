const fs=require('fs'),vm=require('vm');
const html=fs.readFileSync(require('path').join(__dirname,'../SHP-to-DXF.html'),'utf8');
const code=html.match(/<script id="core">([\s\S]*?)<\/script>/)[1];
const sandbox={};vm.createContext(sandbox);vm.runInContext(code,sandbox);
try {
 let b=fs.readFileSync(process.argv[2]); let raw=b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength);
 let result=sandbox.convertShp(raw,{layer:'TEST_LAYER',flatten:process.argv[4]==='flat'});
 fs.writeFileSync(process.argv[3],result.dxf);
} catch(e) {console.error(e.message);process.exit(1);}
