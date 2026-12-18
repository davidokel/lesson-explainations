import assert from 'node:assert/strict';
export async function checkChallenge(page,name){
 const box=page.locator('.challenge');
 if(!await box.count())return false;
 const answer=box.locator('.result');
 assert(!await answer.isVisible());
 if(process.env.CASE_PREVIEW)await box.screenshot({path:'out/case-'+name+'.png'});
 const feedback=new Set();
 for(const button of await box.locator('.pick').all()){
   await button.click();
   assert(await answer.isVisible());
   assert.equal(await button.getAttribute('aria-pressed'),'true');
   feedback.add(await answer.locator('[role=status]').innerText());
   const reasoning=answer.locator('details p');
   assert(!await reasoning.isVisible());
   await answer.locator('summary').click();
   assert(await reasoning.isVisible());
   assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 }
 assert.equal(feedback.size,2);
 await box.locator('.restart').click();
 assert(!await answer.isVisible());
 await box.locator('.pick').first().click();
 return true;
}
