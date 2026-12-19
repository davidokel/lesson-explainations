import assert from 'node:assert/strict';
// A wrong first pick gets its own feedback and a second try; only the right
// pick opens the worked answer.
export async function checkChallenge(page,name){
 const box=page.locator('.challenge');
 if(!await box.count())return false;
 const answer=box.locator('.result'), retry=box.locator('.retry');
 assert(!await answer.isVisible());
 if(process.env.CASE_PREVIEW)await box.screenshot({path:'out/case-'+name+'.png'});
 const picks=await box.locator('.pick').all();
 const agrees=async b=>/^(yes|exactly|right|correct)\b/i.test((await b.evaluate(e=>e.nextElementSibling.textContent)).trim());
 const right=[];
 for(const b of picks)if(await agrees(b))right.push(b);
 assert.equal(right.length,1,'exactly one response agrees');
 const wrong=picks.find(b=>b!==right[0]);
 await wrong.click();
 assert(!await answer.isVisible(),'a wrong first pick keeps the answer hidden');
 assert(await retry.isVisible());
 assert(await wrong.isDisabled());
 const hint=await retry.innerText();
 await right[0].click();
 assert(await answer.isVisible());
 assert(!await retry.isVisible());
 assert.equal(await right[0].getAttribute('aria-pressed'),'true');
 const reasoning=answer.locator('details p');
 assert(!await reasoning.isVisible());
 await answer.locator('summary').click();
 assert(await reasoning.isVisible());
 assert.notEqual(hint,await answer.locator('[role=status]').innerText());
 assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await box.locator('.restart').click();
 assert(!await answer.isVisible());
 assert(!await wrong.isDisabled());
 await right[0].click();
 return true;
}
