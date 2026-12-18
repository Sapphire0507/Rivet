import fs from 'node:fs'
import postcss from 'postcss'
import ts from 'typescript'
import {build} from 'esbuild'
for(const f of fs.readdirSync('templates').filter(x=>x.endsWith('.css')))postcss.parse(fs.readFileSync('templates/'+f,'utf8'),{from:f})
const blocks=fs.readdirSync('recipes').filter(x=>x.startsWith('B')).flatMap(f=>Array.from(fs.readFileSync('recipes/'+f,'utf8').matchAll(/```ts\n([\s\S]*?)```/g),m=>m[1]))
if(blocks.length!==20)throw Error('recipe count')
fs.mkdirSync('.check',{recursive:true})
const paths=blocks.map((code,i)=>{const p='.check/'+i+'.ts';fs.writeFileSync(p,code+'\nexport {}');return p})
const p=ts.createProgram(paths,{strict:true,noEmit:true,skipLibCheck:true,target:ts.ScriptTarget.ES2022})
const errors=ts.getPreEmitDiagnostics(p)
if(errors.length)throw Error(errors.map(x=>x.messageText).join('\n'))
await build({entryPoints:['templates/route.tsx','templates/react-patterns.tsx'],bundle:true,format:'esm',splitting:true,outdir:'.check',jsx:'automatic',write:false})
console.log('CSS, 20 recipe unions and JSX bundles passed')
await build({entryPoints:['scripts/fixture.tsx'],bundle:true,format:'esm',splitting:true,outdir:'.check',jsx:'automatic'})
fs.writeFileSync('.check/index.html','<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Survey fixture</title><link rel="stylesheet" href="compiled.css"><link rel="stylesheet" href="../templates/workspace-shell.css"><div id="app"></div><script type="module" src="./fixture.js"></script></html>')
