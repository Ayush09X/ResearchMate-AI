import {createServer} from 'node:http';
import {readFileSync,mkdtempSync} from 'node:fs';
import {execFile} from 'node:child_process';
import {promisify} from 'node:util';
import {tmpdir} from 'node:os';
import {join} from 'node:path';

async function probe(){
 const delay=()=>new Promise(r=>setTimeout(r,160))
 const doc={doc_id:'abc',filename:'sample.pdf',page_count:10,title:'Example'}
 const answer='|Measurement|Concentration|Condition|Number|Reference|Sample|\n|---|---|---|---|---|---|\n|Activity|800 µg/ml|Control|67.61|Test|Example|\n\n[sample.pdf · Page 9]'
 const citations=[{filename:doc.filename,doc_id:'abc',page_number:9,chunk_id:'abc_p9_c1'}]
 const term='&#x43;&#x44;&#x20;test'
 const result={...doc,documents:[doc],answer,citations,sections:[{section:'Test',supporting_pages:[1,6,7],content:term}],simple_explanation:term,technical_explanation:term,example:term,paper_context:term}
 for(const k of ['important_findings','algorithms','datasets','evaluation_metrics','limitations','research_gaps']) result[k]=[term]
 window.fetch=async url=>new Response(JSON.stringify(url.includes('conversations')?[{role:'assistant',content:answer,citations}]:result))
 let copied=''
 Object.defineProperty(navigator,'clipboard',{value:{writeText:t=>{copied=t}}})
 const button=t=>[...document.querySelectorAll('button')].find(b=>b.innerText.includes(t)).click()
 async function submit(){
 const i=document.querySelector('form input')
 Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set.call(i,'Test')
 i.dispatchEvent(new Event('input',{bubbles:true}))
 await delay()
 i.form.requestSubmit()
 await delay()
 }
 const pathIsReader=location.pathname.startsWith('/reader')
 const checks=[innerWidth]
 try{
 for(let i=0;i<10&&!document.querySelector(pathIsReader?'form input':'table');i++)await delay()
 if(location.pathname.startsWith('/reader'))await submit()
 const box=document.querySelector('table').parentNode
 checks.push(box.clientWidth,box.scrollWidth,document.documentElement.scrollWidth)
 button('Copy answer')
 await delay()
 checks.push(copied.includes('800 µg/ml') && copied.includes('Page 9'))
 button('· Page 9')
 await delay()
 checks.push(location.search.includes('page=9'),location.pathname)
 if(pathIsReader){
 for(const [tab,action] of [['Summary','Generate 9'],['Insights','Extract Grounded'],['Terminology','']]){
 button(tab);await delay()
 if(action)button(action);else await submit()
 await delay()
 checks.push(tab,document.body.innerText.includes('CD test'),document.body.innerText.match(/Page 1.{0,4}Page 6.{0,4}Page 7/s)?.[0])
 }
 }
 }catch(e){checks.push(e.message)}
 document.body.innerText='CHECK'+JSON.stringify(checks)
}
const server=createServer((req,res)=>{
 if(/^\/assets\/[\w.-]+$/.test(req.url)){
 res.setHeader('Content-Type',req.url.endsWith('.js')?'text/javascript':req.url.endsWith('.css')?'text/css':'font/woff2')
 res.end(readFileSync('dist'+req.url))
 }else{
 res.setHeader('Content-Type','text/html; charset=utf-8')
 res.end(readFileSync('dist/index.html','utf8').replace('<head>','<head><script>('+probe.toString()+')()</script>'))
 }
})
server.listen(0,'127.0.0.1',async()=>{
 try{
 for(const width of [390,1440])for(const path of ['/reader/abc','/chat?id=test']){
 const {stdout}=await promisify(execFile)('C:/Program Files/Google/Chrome/Application/chrome.exe',['--headless','--disable-background-networking','--no-first-run','--user-data-dir='+mkdtempSync(join(tmpdir(),'rm-layout-')),'--window-size='+width+',900','--virtual-time-budget=5000','--dump-dom','http://127.0.0.1:'+server.address().port+path],{windowsHide:true,timeout:15000})
 console.log(path,stdout.split('>CHECK').at(-1).slice(-180))
 }
 }finally{server.close()}
})
