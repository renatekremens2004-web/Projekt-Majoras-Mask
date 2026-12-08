exec(open(__import__('pathlib').Path(__file__).with_name('test_schedule.py')).read().split('count=0')[0])
for day,lang,time,flag in[(3,2,0xb000,0),(3,2,39900,0),(3,2,0xb000,0x20),(2,2,0xb000,0),(3,0,0xb000,0)]:
 for variant in[0,1,2,3]:
  for actor,role in[(ACT,0),(OTHER,1)]:
   wr(actor,bytes(0x168));wr(actor,pack('>H',0x2b));wr(actor+0x1c,pack('>H',24+role));call('init',actor)
  astro=0x806e0000;wr(astro,bytes(0x300));wr(astro,pack('>H',0x124));wr(astro+0x1c,pack('>H',variant));wi(astro+4,0x10019)
  wi(PLAY+0x1ce4,ACT);wi(ACT+0x12c,OTHER);wi(OTHER+0x12c,astro);wi(SAVE+0x18,day);wr(SAVE+0xc,pack('>H',time));wr(SAVE+0x3f42,bytes([lang]));wr(SAVE+0xf5b,bytes([flag]));call('update')
  changed=day==3 and lang==2 and time==0xb000 and not flag and variant==0
  assert unpack('>H',rd(astro+0x1c,2))[0]==(3 if changed else variant)
  assert ri(astro+4)==(0x19 if changed else 0x10019)
print('PASS: approach avoids the default automatic greeting; telescope-return states, other days, languages and branch remain untouched (20 cases).')
