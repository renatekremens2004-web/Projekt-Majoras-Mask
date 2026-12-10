/* Native AT/AC combat shared by both giant-spider actors. No direct health writes. */
#define ATTACK_PHASE 0x1d4
#define ATTACK_TIME 0x1d8
#define SPIDER_HEALTH 0x1dc
INLINE void combatSound(u8*a,int id){FN(void(*)(u16,void*,int,void*,void*,void*),0x801a6bbc)(id,a+0xec,4,(void*)0x801d3de0,(void*)0x801d3de0,(void*)0x801d3de8);}
INLINE void combatInit(u8*a){
 AT(int,a,ATTACK_PHASE)=AT(int,a,ATTACK_TIME)=0;AT(int,a,SPIDER_HEALTH)=2;AT(u32,a,4)|=4;
 AT(u8,a,COLL+0x10)=0x11; /* AT_ON | AT_TYPE_ENEMY */
 AT(u32,a,COLL+0x18)=0xf7cfffff;AT(u8,a,COLL+0x1c)=0;AT(u8,a,COLL+0x1d)=8;
 AT(u8,a,COLL+0x2d)=1;AT(u32,a,COLL+0x20)=0x01883fba; /* weapons, not shield/roll */
 AT(u8,a,COLL+0x11)=9;
}
INLINE int combatHit(u8*a){
 if(!(AT(u8,a,COLL+0x11)&2))return 0;
 AT(u8,a,COLL+0x11)&=~2;AT(u8,a,COLL+0x2e)&=~2;
 if(AT(int,a,ATTACK_PHASE)==3&&AT(int,a,ATTACK_TIME)<10)return 0;
 u8*hit=AT(u8*,a,COLL+0x3c);u32 flags=hit?AT(u32,hit,0):0;
 int damage=flags&0x00003828?2:1; /* arrow/bomb: one hit; sword: two */
 AT(int,a,SPIDER_HEALTH)-=damage;AT(int,a,ATTACK_PHASE)=3;AT(int,a,ATTACK_TIME)=0;
 if(AT(int,a,SPIDER_HEALTH)>0)combatSound(a,0x386b);
 return AT(int,a,SPIDER_HEALTH)<=0;
}
/* Return true while winding up, lunging, or recovering; caller otherwise navigates. */
INLINE int combatMove(u8*a,u8*p){
 u8*pl=AT(u8*,p,0x1ccc);int phase=AT(int,a,ATTACK_PHASE),t=AT(int,a,ATTACK_TIME)++;
 float dx=AT(float,pl,0x24)-AT(float,a,0x24),dz=AT(float,pl,0x2c)-AT(float,a,0x2c),d=dx*dx+dz*dz;
 AT(float,a,MOVE_SPEED)=flt(0);
 if(!phase){if(d<flt(105*105)&&absf(AT(float,pl,0x28)-AT(float,a,0x28))<flt(40)){
  AT(int,a,ATTACK_PHASE)=1;AT(int,a,ATTACK_TIME)=0;float n=rootf(d);if(n<flt(1))n=flt(1);AT(float,a,0x1cc)=dx/n;AT(float,a,0x1d0)=dz/n;AT(s16,a,0xbe)=spiderYaw(dx,dz);combatSound(a,0x388d);return 1;
 }return 0;}
 if(phase==1){/* A clear crouch; the lunge is aimed once and can be dodged. */
  AT(float,a,0x5c)=flt(13)/flt(256);
  if(t>=7){AT(float,a,0x5c)=flt(1)/flt(16);AT(int,a,ATTACK_PHASE)=2;AT(int,a,ATTACK_TIME)=0;}return 1;
 }
 if(phase==2){
  if(t>=10||(AT(u8,a,COLL+0x10)&6)){AT(int,a,ATTACK_PHASE)=3;AT(int,a,ATTACK_TIME)=0;return 1;}
  float x=AT(float,a,0x24),y=AT(float,a,0x28),z=AT(float,a,0x2c);
  AT(float,a,0x24)+=AT(float,a,0x1cc)*flt(9);AT(float,a,0x2c)+=AT(float,a,0x1d0)*flt(9);
  FN(void(*)(void*,void*,float,float,float,int),0x800b763c)(p,a,flt(25),flt(30),flt(55),5);
  if(absf(AT(float,a,0x28)-y)>flt(12)){AT(float,a,0x24)=x;AT(float,a,0x28)=y;AT(float,a,0x2c)=z;AT(int,a,ATTACK_PHASE)=3;AT(int,a,ATTACK_TIME)=0;}
  else AT(float,a,MOVE_SPEED)=flt(9);
  return 1;
 }
 if(t>=24){AT(int,a,ATTACK_PHASE)=AT(int,a,ATTACK_TIME)=0;}return 1;
}
INLINE void combatRegister(u8*a,u8*p,int active){
 FN(void(*)(void*,void*),0x800e7bb8)(a,a+COLL);
 if(!(AT(int,a,ATTACK_PHASE)==3&&AT(int,a,ATTACK_TIME)<10))FN(int(*)(void*,void*,void*),0x800e2500)(p,p+0x18884,a+COLL);
 if(active&&AT(int,a,ATTACK_PHASE)==2)FN(int(*)(void*,void*,void*),0x800e2318)(p,p+0x18884,a+COLL);
 else{AT(u8,a,COLL+0x10)&=~6;AT(u8,a,COLL+0x2d)&=~2;}
}
