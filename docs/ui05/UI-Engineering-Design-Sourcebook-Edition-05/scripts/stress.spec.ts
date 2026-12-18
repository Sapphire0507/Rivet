import {test,expect} from '@playwright/test'
import {capture} from '../templates/capture'
import {mkdirSync,writeFileSync} from 'node:fs'
const labels=['तटीय अभयारण्य · पश्चिमी घाट','مرحبا بالعالم 123','東京都の調査記録','👩🏽‍🔬 é <script>','W'.repeat(180)]
test('320px long values, multilingual data, zero and large sets',async({page})=>{
 await page.setViewportSize({width:320,height:710})
 await page.goto('/examples/directory.html')
 await page.evaluate(values=>{
  const body=document.querySelector('tbody')!
  const frag=document.createDocumentFragment()
  for(let i=0;i<1000;i++){
   const tr=document.createElement('tr')
   tr.insertCell().textContent=values[i%values.length]
   tr.insertCell().textContent=String(i)
   frag.append(tr)
  }
  body.replaceChildren(frag)
 },labels)
 await expect(page.locator('tbody tr')).toHaveCount(1000)
 expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(320)
 await expect(page.locator('tbody script')).toHaveCount(0)
 await page.locator('input').fill('unmatched')
 await expect(page.locator('output')).toContainText('No matches')
})
test('missing media keeps its slot and text alternative',async({page})=>{
 await page.route('**/absent.jpg',route=>route.abort())
 await page.goto('/examples/edition.html')
 await page.evaluate(()=>{
  const im=new Image(480,180)
  const frame=document.createElement('div')
  frame.style.cssText='width:100%;aspect-ratio:8/3'
  im.style.cssText='display:block;width:100%;height:100%;object-fit:cover'
  frame.append(im)
  im.alt='Survey ridge at sunrise'
  im.onerror=()=>{im.dataset.failed='yes'}
  im.src='/absent.jpg'
  document.querySelector('svg')!.replaceWith(frame)
 })
 await expect(page.locator('img')).toHaveAttribute('data-failed','yes')
 await expect(page.getByRole('img',{name:'Survey ridge at sunrise'})).toBeVisible()
 expect((await page.locator('img').boundingBox())!.height).toBeGreaterThan(100)
 await page.locator('summary').click()
 await expect(page.locator('details')).toHaveAttribute('open','')
})
test('hold request until loading is observed then return an error',async({page})=>{
 let release!:()=>void
 const hold=new Promise<void>(resolve=>release=resolve)
 await page.route('**/survey.json',async route=>{await hold;await route.fulfill({status:503,body:'Unavailable'})})
 await page.goto('/examples/queue.html')
 await page.evaluate(()=>{
  const picker=document.querySelector('select')!
  function show(value:string){picker.value=value;picker.dispatchEvent(new Event('change'))}
  show('Loading')
  void fetch('/survey.json').then(r=>show(r.ok?'Ready':'Error'),()=>show('Error'))
 })
 await expect(page.locator('[role=status]')).toContainText('Fetching')
 release()
 await expect(page.locator('[role=status]')).toContainText('Sync failed')
 await page.getByRole('button').click()
 await expect(page.locator('[role=status]')).toHaveText('Synced')
})
test('dispatch fold and full-page matrix',async({page})=>{
 mkdirSync('captures',{recursive:true})
 const results=[]
 for(const [width,height] of [[390,844],[768,1024],[1024,768],[1440,900],[1920,1080]]){
  for(const colorScheme of ['light','dark'] as const){
   await page.setViewportSize({width,height})
   await page.emulateMedia({colorScheme,reducedMotion:'reduce'})
   await page.goto('/examples/dispatch.html')
   results.push(await capture(page,width+'-'+colorScheme,'main'))
  }
 }
 writeFileSync('captures/manifest.json',JSON.stringify(results,null,2))
})
