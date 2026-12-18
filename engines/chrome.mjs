// Find a Chromium build without configuration: CHROME_PATH, system browsers,
// Playwright's own download, then preinstalled Playwright caches.
import {existsSync,readdirSync} from 'node:fs';
import {homedir} from 'node:os';
import {join} from 'node:path';
import {chromium} from 'playwright-core';

function cached(root){
 if(!existsSync(root))return [];
 return readdirSync(root).filter(d=>d.startsWith('chromium')).sort().reverse().flatMap(d=>[
  join(root,d,'chrome-linux64','chrome'),join(root,d,'chrome-linux','chrome'),
  join(root,d,'chrome-headless-shell-linux64','chrome-headless-shell'),
  join(root,d,'chrome-mac-arm64','Google Chrome for Testing.app','Contents','MacOS','Google Chrome for Testing'),
  join(root,d,'chrome-mac','Chromium.app','Contents','MacOS','Chromium')]);
}

export function chrome(){
 let bundled=null;try{bundled=chromium.executablePath()}catch{}
 const found=[process.env.CHROME_PATH,'/usr/bin/chromium','/usr/bin/chromium-browser','/usr/bin/google-chrome',
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',bundled,
  ...cached(process.env.PLAYWRIGHT_BROWSERS_PATH||''),...cached('/opt/pw-browsers'),
  ...cached(join(homedir(),'.cache','ms-playwright')),...cached(join(homedir(),'Library','Caches','ms-playwright'))]
  .find(p=>p&&existsSync(p));
 if(!found)throw Error('No Chromium found. Run ./setup.sh or set CHROME_PATH.');
 return found;
}

if(process.argv[1]&&import.meta.url.endsWith(process.argv[1].split('/').pop()))console.log(chrome());
