// Native FUXA browser controls -> real OpenPLC -> physical model -> FUXA values.
const { chromium, expect } = require('@playwright/test');
const fs = require('node:fs');
const path = require('node:path');

async function main() {
  const browser = await chromium.launch({headless: true});
  const page = await browser.newPage({viewport: {width: 1440, height: 1100}, deviceScaleFactor: 1});
  const errors = [];
  page.on('pageerror', error => errors.push(String(error)));
  const report = {runtime: 'real OpenPLC v3 + native FUXA 1.2.9', scenarios: [], browserErrors: errors};
  const output = path.join(__dirname, '..', 'evidence');
  fs.mkdirSync(output, {recursive:true});
  const button = async label => {
    const before = Number(await page.locator('#VAL_ScanCounter text').textContent());
    await page.getByRole('button', {name:label, exact:true}).click();
    // Wait for fresh PLC scans, not a cached state label that was already true.
    // In particular Reset+Start in one scan is intentionally rejected by the PLC.
    await expect.poll(async () => (Number(await page.locator('#VAL_ScanCounter text').textContent()) - before + 65536) % 65536,
                      {timeout:10000}).toBeGreaterThanOrEqual(10);
  };
  const visible = (id, timeout=10000) => expect(page.locator('#'+id)).toBeVisible({timeout});
  const count = tag => page.locator('#VAL_'+tag+' text');
  const settle = async () => {
    await visible('TEXT_PieceStep_0');
    await visible('TEXT_Destination_0');
  };
  const clean = async () => {
    await button('PARADA');
    for (const label of ['Liberar leitura','Liberar saída','Reparar desviador','Liberar emergência']) await button(label);
    await button('Remover peça / limpar fila');
    // Retry a rejected reset while the actuator physically returns home.
    for (let attempt=0; attempt<20; attempt++) {
      await button('REARME');
      if (await page.locator('#TEXT_Recovery_0').isVisible()) break;
      await page.waitForTimeout(100);
    }
    await visible('TEXT_Recovery_0');
    await visible('TEXT_Line_0');
  };
  try {
    await page.goto(process.env.HMI_URL || 'http://127.0.0.1:1881', {waitUntil:'networkidle'});
    await expect(count('ScanCounter')).toHaveText(/^\d+$/, {timeout:15000});
    await visible('TEXT_HeartbeatStatus_1');
    await clean();
    const baseline = {a:Number(await count('CountA').textContent()), b:Number(await count('CountB').textContent()), total:Number(await count('Total').textContent())};
    await button('PARTIDA');
    await visible('TEXT_Line_1');
    for (let index=0; index<3; index++) {
      await settle();
      await button(index===1?'Inserir B':'Inserir A');
      await expect(count('Total')).toHaveText(String(baseline.total+index+1), {timeout:12000});
    }
    await settle();
    await expect(count('CountA')).toHaveText(String(baseline.a+2));
    await expect(count('CountB')).toHaveText(String(baseline.b+1));
    await page.locator('svg').first().screenshot({path:path.join(output,'hmi-aba.png')});
    report.scenarios.push({name:'ABA through browser', deltaA:2, deltaB:1, deltaTotal:3});

    await button('Congest. leitura');
    await button('Inserir A');
    await visible('TEXT_Alarm_4');
    await visible('TEXT_MotorStatus_0');
    await expect(count('Total')).toHaveText(String(baseline.total+3));
    await page.locator('svg').first().screenshot({path:path.join(output,'hmi-jam.png')});
    report.scenarios.push({name:'jam, cause 4, no count, motor off'});

    await clean();
    await visible('TEXT_MotorStatus_0');
    await button('PARTIDA');
    await button('Inserir B');
    await expect(count('Total')).toHaveText(String(baseline.total+4), {timeout:12000});
    await settle();
    report.scenarios.push({name:'clear, reset, explicit restart, confirmed B'});

    await button('Inserir A');
    await visible('TEXT_MotorStatus_1');
    await button('EMERGÊNCIA SIMULADA');
    await visible('TEXT_Alarm_1');
    await visible('TEXT_MotorStatus_0');
    await button('Liberar emergência');
    await button('REARME');
    await button('PARTIDA');
    await visible('TEXT_Line_2');
    await expect(count('Total')).toHaveText(String(baseline.total+4));
    report.scenarios.push({name:'simulated emergency, retained piece, no automatic restart'});
    await clean();
    report.final = {a:Number(await count('CountA').textContent()), b:Number(await count('CountB').textContent()), total:Number(await count('Total').textContent())};
    expect(errors).toEqual([]);
    report.passed = true;
    console.log(JSON.stringify(report, null, 2));
  } finally {
    fs.writeFileSync(path.join(output,'hmi-e2e.json'),JSON.stringify(report,null,2)+'\n');
    await browser.close();
  }
}
main().catch(error=>{console.error(error);process.exitCode=1;});
