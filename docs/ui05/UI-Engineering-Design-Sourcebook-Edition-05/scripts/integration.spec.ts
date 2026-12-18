import {test,expect} from '@playwright/test'
for(const width of [390,1440])test('React composition '+width,async({page})=>{
 await page.setViewportSize({width,height:900})
 await page.goto('/.check/')
 await expect(page.getByText('Survey 18')).toBeVisible()
 for(const key of ['radix','base',...(width===390?['workspace-nav','workspace-inspector']:[])]){
  const trigger=page.locator('[data-qa-dialog-trigger="'+key+'"]')
  await trigger.focus();await trigger.press('Enter')
  await expect(page.getByRole('dialog')).toBeVisible()
  await page.keyboard.press('Escape')
  await expect(trigger).toBeFocused()
 }
 await page.getByText('Weather',{exact:false}).first().click()
 await expect(page.getByText('Low cloud')).toBeVisible()
 await page.getByRole('searchbox').fill('fail')
 await page.getByText('Apply',{exact:true}).click()
 await page.getByText('Read failed. Try again').click()
 await expect(page.getByText('Survey fail')).toBeVisible()
 await page.getByText('Dark theme').click()
 await page.reload()
 await expect(page.locator('html')).toHaveAttribute('data-theme','dark')
})
test('mobile navigation, statuses and overlays',async({page})=>{
 await page.setViewportSize({width:390,height:844})
 await page.goto('/patterns/navigation.html')
 await page.getByText('Sections').click()
 await expect(page.getByRole('link',{name:'Ridge'})).toBeVisible()
 await page.screenshot({path:'evidence/navigation.png'})
 await page.goto('/examples/queue.html')
 for(const name of ['Loading','Empty','Error','Offline','Ready']){
  await page.locator('select').selectOption(name)
  await page.screenshot({path:'evidence/state-'+name+'.png'})
 }
 await page.goto('/examples/dispatch.html')
 await page.locator('button').first().click()
 await page.screenshot({path:'evidence/dialog.png'})
})
