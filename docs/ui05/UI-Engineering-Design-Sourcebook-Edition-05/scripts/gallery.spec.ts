import {test,expect} from '@playwright/test'
import {readdirSync,mkdirSync} from 'node:fs'
import AxeBuilder from '@axe-core/playwright'
mkdirSync('evidence',{recursive:true})
for(const folder of ['patterns','examples']) for(const file of readdirSync(folder).filter(x=>x.endsWith('.html'))){
 test(file,async({page})=>{
 const errors:string[]=[]
 page.on('pageerror',e=>errors.push(e.message))
 for(const width of [390,1440]){
 await page.setViewportSize({width,height:900})
 await page.emulateMedia({reducedMotion:'reduce',colorScheme:width===390?'light':'dark'})
 await page.goto('/'+folder+'/'+file)
 expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(width)
 if(folder==='examples')await page.screenshot({path:'evidence/'+file+'-'+width+'.png',fullPage:true})
 const violations=(await new AxeBuilder({page}).analyze()).violations.filter(v=>['serious','critical'].includes(v.impact||''))
 expect.soft(violations.map(v=>[v.id,v.nodes.map(n=>n.target)])).toEqual([])
 const b=page.locator('button').first()
 if(await b.isVisible())await b.click()
 switch(file){
 case 'drawer.html': case 'dialog.html':case 'dispatch.html':await expect(page.locator('dialog')).toBeVisible();await page.keyboard.press('Escape');await expect(b).toBeFocused();break
 case 'tabs.html':await page.keyboard.press('ArrowRight');await expect(page.locator('#night')).toBeVisible();break
 case 'table.html':await expect(page.locator('tbody tr').first()).toContainText('Peak');break
 case 'queue.html':await page.locator('select').selectOption('Error');await b.click();await expect(page.locator('[role=status]')).toHaveText('Synced');break
 case 'directory.html':await page.locator('input').fill('wet');await expect(page.locator('tbody tr')).toHaveCount(1);break
 case 'form.html':await page.locator('input').fill('2.1');await b.click();await expect(page.locator('output')).toContainText('2.1');break
 case 'mobile.html':await expect(page.locator('output')).toHaveText('1 bird');break
 case 'palette.html':await page.locator('input').fill('cy');await page.getByText('Cycle',{exact:true}).click();await expect(page.locator('[role=status]')).toHaveText('Cycling');break
 case 'loading.html':await page.locator('input').setInputFiles({name:'a.txt',mimeType:'text/plain',buffer:Buffer.from('abc')});await expect(page.locator('[role=status]')).toContainText('3 UTF');break
 case 'motion.html':case 'card.html':await expect(b).toHaveAttribute('aria-pressed','true');break
 }
 }
 expect(errors).toEqual([])
 })
}
