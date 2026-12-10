/* One ceiling leap per room load, then the existing floor navigation. */
#define AMBUSH 0x1bc
#define FALL_V 0x1c0
#define GROUND_Y 0x1c4
#define AMBUSH_TICK 0x1c8
#define LAND_X 0x1cc
#define LAND_Z 0x1d0
INLINE void spiderSound(u8*a,u16 id){FN(void(*)(u16,void*,int,void*,void*,void*),0x801a6bbc)(id,a+0xec,4,(void*)0x801d3de0,(void*)0x801d3de0,(void*)0x801d3de8);}
INLINE void ambushInit(u8*a){AT(int,a,AMBUSH)=AT(int,a,AMBUSH_TICK)=0;AT(float,a,GROUND_Y)=AT(float,a,0x28);AT(float,a,0x28)=flt(478);AT(s16,a,0xc0)=32767;AT(float,a,0xcc)=flt(0);}
INLINE int swampAmbush(u8*a,u8*p,Models*i){
 int state=AT(int,a,AMBUSH);if(state==4)return 0;u8*pl=AT(u8*,p,0x1ccc);int t=AT(int,a,AMBUSH_TICK)++;
 if(state==0){
  if(AT(s8,p,0x186e0)!=AT(s8,a,3)||AT(s8,p,0x186f4)>=0||AT(u8,p,0x18875)!=0){AT(int,a,AMBUSH_TICK)=0;return 1;}if(t<6)return 1;
  u8*nav=(u8*)i+i->scripts[0];int n=AT(int,nav,0),nearest=0;float best=flt(9999999),px=AT(float,pl,0x24),pz=AT(float,pl,0x2c);int q=((AT(u16,pl,0xbe)+8192)&65535)>>14;px+=flt(q==1?70:q==3?-70:0);pz+=flt(q==0?70:q==2?-70:0);
  for(int j=0;j<n;j++){float dx=flt(AT(s16,nav,4+j*6))-px,dz=flt(AT(s16,nav,8+j*6))-pz,d=dx*dx+dz*dz;if(d<best){best=d;nearest=j;}}
  AT(float,a,LAND_X)=flt(AT(s16,nav,4+nearest*6));AT(float,a,LAND_Z)=flt(AT(s16,nav,8+nearest*6));AT(int,a,AMBUSH)=1;AT(int,a,AMBUSH_TICK)=0;return 1;
 }
 if(state==1){if(t>=3){AT(int,a,AMBUSH)=2;AT(int,a,AMBUSH_TICK)=0;AT(float,a,FALL_V)=-flt(10);spiderSound(a,0x3868);}return 1;}
 if(state==2){
  float vel=AT(float,a,FALL_V)-flt(2);if(vel<-flt(34))vel=-flt(34);AT(float,a,FALL_V)=vel;AT(float,a,0x28)+=vel;
  float dx=AT(float,a,LAND_X)-AT(float,a,0x24),dz=AT(float,a,LAND_Z)-AT(float,a,0x2c),d=rootf(dx*dx+dz*dz);if(d>flt(1)){float speed=d<flt(20)?d:flt(20);AT(float,a,0x24)+=dx*speed/d;AT(float,a,0x2c)+=dz*speed/d;AT(s16,a,0xbe)=spiderYaw(dx,dz);}
  AT(s16,a,0xc0)=t<10?32767*(10-t)/10:0;AT(float,a,MOVE_SPEED)=flt(8);
  if(AT(float,a,0x28)<=AT(float,a,GROUND_Y)){AT(float,a,0x28)=AT(float,a,GROUND_Y);AT(s16,a,0xc0)=0;AT(float,a,0xcc)=flt(12);AT(int,a,AMBUSH)=3;AT(int,a,AMBUSH_TICK)=0;spiderSound(a,0x380d);FN(void(*)(void*,void*,float,float,float,int),0x800b763c)(p,a,flt(25),flt(30),flt(55),5);}
  return 1;
 }
 AT(float,a,0x5c)=(flt(80)+flt(t*4))/flt(1600);AT(float,a,MOVE_SPEED)=flt(0);
 if(t>=5){AT(float,a,0x5c)=flt(1)/flt(16);AT(int,a,AMBUSH)=4;}return 1;
}
