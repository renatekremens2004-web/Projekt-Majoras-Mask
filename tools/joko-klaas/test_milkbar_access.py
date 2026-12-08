from pathlib import Path
exec(Path(__file__).with_name('test_schedule.py').read_text().split('count=0')[0])
wr(0x800a5fe0,r.read(49));code=r.read(49)
entry=unpack_from('>8I',code,0x109b20+5*32);slot=next(i for i,e in enumerate(r.entries)if e[:2]==entry[:2]);door=r.read(slot);base=entry[2];profile=entry[5]
wr(base,door);script=unpack_from('>I',door,profile-base-128+10*4)[0]
wi(PLAY+0x1ccc,ACT)
for day in[1,2,3]:
 for hour in[22,23,1]:
  for mask in[0,7]:
   wi(SAVE+0x18,day);wr(SAVE+0xc,pack('>H',round(hour*65536/24)));wr(ACT+0x153,bytes([mask]));wr(RETURN+0x100,bytes(16))
   for reg,value in[(UC_MIPS_REG_A0,PLAY),(UC_MIPS_REG_A1,script),(UC_MIPS_REG_A2,RETURN+0x100),(UC_MIPS_REG_SP,STACK),(UC_MIPS_REG_RA,RETURN)]:uc.reg_write(reg,value)
   uc.emu_start(0x801333d8,RETURN,count=10000)
   assert uc.reg_read(UC_MIPS_REG_PC)==RETURN and uc.reg_read(UC_MIPS_REG_V0)==1
   assert rd(RETURN+0x100,1)==bytes([0x21 if mask else 0x22]),(day,hour,mask)
print('PASS: native Milk Bar schedule accepts the Romani Mask on Night 3, using the same membership message as Nights 1 and 2 (18 cases).')
