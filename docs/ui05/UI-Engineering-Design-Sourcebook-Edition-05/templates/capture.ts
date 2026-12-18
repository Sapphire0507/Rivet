import type {Page} from '@playwright/test'
// Call once per fixture state after the test drives the real interaction.
export async function capture(page:Page,label:string,ready:string){
 if(!/^[a-zA-Z0-9_-]+$/.test(label))throw Error("Use a file-safe label")
 await page.locator(ready).waitFor({state:'visible'})
 await page.evaluate(async()=>{
  await document.fonts.ready
  await Promise.all([...document.images].filter(i=>i.loading!=='lazy'||i.complete).map(i=>i.decode()))
 })
 for(const fullPage of [false,true]){
  await page.screenshot({path:'captures/'+label+(fullPage?'-full':'-fold')+'.png',fullPage,animations:'disabled'})
 }
 return {url:page.url(),viewport:page.viewportSize(),label,status:'CAPTURED' as const}
}
