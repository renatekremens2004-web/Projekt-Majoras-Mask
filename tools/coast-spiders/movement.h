/* Shared bounded sprint/ambush gait. Home bounds plus native wall/floor checks. */
#define MOVE_PHASE 0x1b0
#define MOVE_SPEED 0x1b4
INLINE s16 spiderYaw(float dx,float dz){
 float ax=absf(dx),az=absf(dz);if(ax+az<flt(1)/flt(100))return 0;
 float r=ax<az?ax/az:az/ax;int q=integer(r*(flt(10430)-flt(2238)*r));
 if(ax>az)q=16384-q;if(dz<flt(0))q=32768-q;if(dx<flt(0))q=-q;return q;
}
INLINE float bounded(float v,float lo,float hi){return v<lo?lo:v>hi?hi:v;}
INLINE void spiderMove(u8*a,u8*p,int tick,int seed,int swamp){
 u8*pl=AT(u8*,p,0x1ccc);float hx=AT(float,a,8),hz=AT(float,a,0x10),hy=AT(float,a,0xc);
 float x=AT(float,a,0x24),z=AT(float,a,0x2c),y=AT(float,a,0x28);int phase=(tick+seed*11)%96;
 float speed=phase<6||phase>=66&&phase<72?flt(0):phase<30?flt(43)/flt(10):flt(31)/flt(10);
 int corner=((tick/22)+seed+AT(int,a,MOVE_PHASE))&3;
 float tx=hx+flt(corner&1?52:-52),tz=hz+flt(corner&2?46:-46);
 float dx=AT(float,pl,0x24)-x,dz=AT(float,pl,0x2c)-z,d=dx*dx+dz*dz;
 if(d<flt(320*320)&&absf(AT(float,pl,0x28)-y)<flt(90)&&d>flt(70*70)){
  float n=rootf(d);tx=AT(float,pl,0x24)+(corner&1?-dz:dz)*flt(17)/n;tz=AT(float,pl,0x2c)+(corner&1?dx:-dx)*flt(17)/n;
 }
 if(phase==6&&d<flt(250*250))FN(void(*)(u16,void*,int,void*,void*,void*),0x801a6bbc)(0x388d,a+0xec,4,(void*)0x801d3de0,(void*)0x801d3de0,(void*)0x801d3de8);
 tx=bounded(tx,hx-flt(swamp?95:70),hx+flt(swamp?95:70));tz=bounded(tz,hz-flt(70),hz+flt(70));
 dx=tx-x;dz=tz-z;d=dx*dx+dz*dz;if(d>flt(4)&&speed>flt(0)){
  float n=rootf(d);if(speed>n)speed=n;AT(float,a,0x24)=x+dx*speed/n;AT(float,a,0x2c)=z+dz*speed/n;
  s16 wanted=spiderYaw(dx,dz),old=AT(s16,a,0xbe),delta=wanted-old;if(delta>8192)delta=8192;if(delta<-8192)delta=-8192;AT(s16,a,0xbe)=old+delta;
  FN(void(*)(void*,void*,float,float,float,int),0x800b763c)(p,a,flt(25),flt(30),flt(55),5);
  if(AT(float,a,0x28)>hy+flt(25)||AT(float,a,0x28)<hy-flt(8)){
   AT(float,a,0x24)=x;AT(float,a,0x28)=y;AT(float,a,0x2c)=z;AT(int,a,MOVE_PHASE)++;
  }
 }
 float mx=AT(float,a,0x24)-x,mz=AT(float,a,0x2c)-z;AT(float,a,MOVE_SPEED)=rootf(mx*mx+mz*mz);
}
