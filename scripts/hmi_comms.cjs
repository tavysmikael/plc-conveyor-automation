// Run only on this Compose bench; intentionally interrupts its local services.
const {chromium, expect} = require('@playwright/test');
const {execFileSync} = require('node:child_process');
const fs = require('node:fs');
const path = require('node:path');
const compose = (...args) => execFileSync('docker',['compose','--profile','demo',...args],{stdio:'inherit'});

async function main() {
  const browser = await chromium.launch();
  const page = await browser.newPage({viewport:{width:1440,height:1100},deviceScaleFactor:1});
  const visible = id => expect(page.locator('#'+id)).toBeVisible({timeout:20000});
  const click = async name => {
    const before = Number(await page.locator('#VAL_ScanCounter text').textContent());
    await page.getByRole('button',{name,exact:true}).click();
    await expect.poll(async () => (Number(await page.locator('#VAL_ScanCounter text').textContent()) - before + 65536) % 65536,
                      {timeout:10000}).toBeGreaterThanOrEqual(10);
  };
  const evidence = path.join(__dirname,'..','evidence');
  const report = {scenarios:[]};
  try {
    await page.goto('http://127.0.0.1:1881',{waitUntil:'networkidle'});
    await expect(page.locator('#VAL_ScanCounter text')).toHaveText(/^\d+$/, {timeout:15000});
    await visible('TEXT_HeartbeatStatus_1');
    await click('REARME');
    await visible('TEXT_Recovery_0');
    await click('PARTIDA');
    await visible('TEXT_Line_1');
    compose('stop','simulator');
    await visible('TEXT_HeartbeatStatus_0');
    await visible('TEXT_Alarm_2');
    await visible('TEXT_MotorStatus_0');
    await page.locator('svg').first().screenshot({path:path.join(evidence,'hmi-heartbeat.png')});
    compose('start','simulator');
    await visible('TEXT_HeartbeatStatus_1');
    await visible('TEXT_Line_2');
    report.scenarios.push('Simulator lost: stale indication, alarm 2, motor off; reconnect keeps latched fault');
    compose('stop','openplc');
    await visible('TEXT_PlcConnection_0');
    await page.locator('svg').first().screenshot({path:path.join(evidence,'hmi-disconnected.png')});
    compose('start','openplc');
    await visible('TEXT_PlcConnection_5');
    await visible('TEXT_Line_0');
    await visible('TEXT_Recovery_1');
    await visible('TEXT_MotorStatus_0');
    report.scenarios.push('PLC lost: FUXA disconnected indication; reboot has outputs off and requires reset/start');
    report.passed = true;
    console.log(JSON.stringify(report,null,2));
  } finally {
    compose('start','openplc','simulator');
    fs.writeFileSync(path.join(evidence,'hmi-comms.json'),JSON.stringify(report,null,2)+'\n');
    await browser.close();
  }
}
main().catch(error=>{console.error(error);process.exitCode=1;});
