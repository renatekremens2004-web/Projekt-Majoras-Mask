#define BROOD_CODE_ONLY
#ifndef SPIDER_BROOD
#define SPIDER_BROOD
#endif
#include "runtime.c"

INLINE void startBrood(u8*a,Data*i,State*s,float dx,float dz){
 s->phase=BROOD;s->brood=1;s->timer=0;s->mode=0;s->anim=1;s->animTick=0;s->loaded=-1;
 s->attacks=s->damage=s->hurt=0;
 float n=rootf(dx*dx+dz*dz);if(n<flt(1))n=flt(1);
 s->ex=dx/n;s->ez=dz/n;
 // Load the four poses and one segmented bank exactly once. No part of
 // the old RSP display list references the CPU-only pose source.
 for(int j=0;j<4;j++)FN(void(*)(void*,u32,u32),0x80080ce0)(s->poses+j*1176,i->start[1]+j*4*1176,1176);
 Nest*r=(Nest*)(s->poses+NEST);
 for(int j=0;j<COUNT;j++)r->child[j].age=0;
 sound(a,0x3884);
}

void broodUpdate(u8*a,u8*p,Data*i){
 State*s=S(a);u8*pl=AT(u8*,p,0x1ccc);
 float dx=AT(float,pl,0x24)-AT(float,a,0x24),dz=AT(float,pl,0x2c)-AT(float,a,0x2c);
 if(!s->brood)startBrood(a,i,s,dx,dz);
 Nest*r=(Nest*)(s->poses+NEST);
 int t=++s->timer;
 if(s->mode){
  // Let both graphics buffers finish before restoring the complete pose pool.
  if(++s->mode>=4){
   s->phase=3;s->cooldown=60;s->burst=20;s->mode=s->timer=s->animTick=0;
   s->loaded=-1;AT(float,a,0x5c)=flt(1)/flt(16);sound(a,0x388d);
  }
  return;
 }
 // Turn the abdomen towards Link, recoil, then turn back to hunt him.
 if(t<18||t>160)fastturn(a,t<18?yaw(-s->ex,-s->ez):yaw(dx,dz));
 if(t<15){
  AT(float,a,0x24)-=s->ex*flt(7);AT(float,a,0x2c)-=s->ez*flt(7);
 }
 int swell=t<SECOND-17?t-HATCH:t-SECOND;
 if(swell>=-14&&swell<18){
  int pulse=swell<0?swell+14:((swell&2)?8:-4);
  AT(float,a,0x5c)=flt(42+pulse)/flt(672);
 }else AT(float,a,0x5c)=flt(1)/flt(16);
 ground(a,p);
 FN(void(*)(void*,void*),0x800e7bb8)(a,a+COLL);
 FN(int(*)(void*,void*,void*),0x800e26e8)(p,p+0x18884,a+COLL);
 if(t==HATCH||t==SECOND)sound(a,0x3887);
 if(t==HATCH+11||t==SECOND+9)sound(a,0x39c2);
 if(t>=HATCH&&t<278&&t%13==0)sound(a,0x388c);
 int count=0,squashed=0;
 for(int j=0;j<COUNT;j++){
  Young*b=r->child+j;u8*c=b->cyl;
  int birth=(j<16?HATCH:SECOND)+(j*7%16)/2;
  if(t==birth){
   int k=((j*7)%17)-8;
   float side=flt(k)/flt(5);
   b->dx=s->ex+side*s->ez;b->dz=s->ez-side*s->ex;
   b->x=AT(float,a,0x24)+s->ex*flt(85)+s->ez*flt(k*2);
   b->z=AT(float,a,0x2c)+s->ez*flt(85)-s->ex*flt(k*2);
   b->y=AT(float,a,0x28);b->age=1;b->leap=0;
   FN(int(*)(void*,void*,void*,void*),0x800e1134)(p,c,a,i->collider);
   AT(u8,c,0x10)=0x11;AT(u8,c,0x11)=9;AT(u8,c,0x12)=0;AT(u8,c,0x13)=0;
   AT(u32,c,0x18)=0xf7cfffff;AT(u8,c,0x1c)=0;AT(u8,c,0x1d)=8;AT(u32,c,0x20)=0x01883fba;
   AT(u8,c,0x2d)=1;AT(s16,c,0x40)=16;AT(s16,c,0x42)=30;
   s->hatched++;
  }
  if(!b->age)continue;
  if(AT(u8,c,0x11)&2){
   s->kills++;squashed=1;b->age=0;continue;
  }
  if(AT(u8,c,0x10)&6){
   if(AT(u8,c,0x10)&2)s->bites++;
   b->leap=-16;AT(u8,c,0x10)&=~6;
  }
  int age=b->age++,cycle=(age+11*j)%64;
  int sink=t-270-(j*5%23);
  if(sink>=9){b->age=0;continue;}
  count++;
  // Four walking frames run on different clocks, even in a tight knot.
  b->frame=((age*3+j)/((j&1)+2))&3;
  float x=AT(float,pl,0x24)-b->x,z=AT(float,pl,0x2c)-b->z;
  float len=rootf(x*x+z*z);if(len<flt(1))len=flt(1);
  float speed=flt(5+(j%4));
  int strike=0;
  b->lift=flt(0);
  if(age<14){
   // Spray out at different angles and fall onto the sloping field.
   speed=flt(6+j%7);
   b->lift=flt((14-age)*(6+age+(j%4)*2))/flt(2);
  }else if(b->leap>0){
   int q=b->leap--;b->lift=flt(q*(9-q)*2);
   speed=flt(14);strike=q<9;
   if(q==1)b->leap=-12;
  }else if(b->leap<0){
   b->leap++;speed=flt(-6);
  }else{
   // Skirt the player in both directions. Each individual commits to
   // the direction of its lunge so a well timed dodge makes it miss.
   float side=flt((j&1)?1:-1)*flt(len<flt(170)?12:4)/flt(10);
   float approach=len<flt(57+(j*17)%92)?flt(-1):flt(1);
   b->dx=(x*approach+side*z)/len;b->dz=(z*approach-side*x)/len;
   if(len<flt(146)&&cycle<12&&sink<0){
    b->leap=9;b->dx=x/len;b->dz=z/len;
   }
   if(cycle>=42&&cycle<48){speed=flt(0);b->frame=j&3;}
  }
  float norm=rootf(b->dx*b->dx+b->dz*b->dz);
  if(norm<flt(1))norm=flt(1);
  b->dx/=norm;b->dz/=norm;
  float pos[3];pos[0]=b->x+b->dx*speed;pos[1]=b->y+flt(38);pos[2]=b->z+b->dz*speed;
  void*poly;
  float floor=FN(float(*)(void*,void*,void**,float*),0x800c3de8)(p,p+0x830,&poly,pos);
  if(absf(floor-b->y)<flt(30)){b->x=pos[0];b->z=pos[2];b->y=floor;}
  else b->leap=-4;
  if(sink>0){b->lift=-flt(sink*4);continue;}
  AT(s16,c,0x46)=integer(b->x);AT(s16,c,0x48)=integer(b->y+b->lift);AT(s16,c,0x4a)=integer(b->z);
  if(age>=10)FN(int(*)(void*,void*,void*),0x800e2500)(p,p+0x18884,c);
  if(strike)FN(int(*)(void*,void*,void*),0x800e2318)(p,p+0x18884,c);
 }
 if(squashed)sound(a,0x386b);
 s->living=count;if(count>s->peak)s->peak=count;
 if(t>SECOND+10&&!count)s->mode=1;
}

void drawBrood(u8*a,Gfx**head,Data*i){
 State*s=S(a);
 Nest*r=(Nest*)(s->poses+NEST);
 emit(head,0xdb06002c,(u32)(s->poses+BROOD_BANK)&0x1fffffff);
 emit(head,0xe7000000,0);emit(head,0xd7000000,0);
 // The field's two-cycle setup mixes fog into unlit RGBA meshes.
 // Draw these silhouettes with one opaque cycle and no fog.
 emit(head,0xe3000a01,0);emit(head,0xe200001c,0x00552078);
 emit(head,0xd9c0f9ff,0x00200005);emit(head,0xfcffffff,0xfffe793c);
 int pushed=0;
 for(int j=0;j<COUNT;j++){
  Young*b=r->child+j;
  if(!b->age)continue;
  u32*m=r->mtx[s->buffer][j];
  // One modelview matrix per instance, no per-child joint palettes.
  int scale=462+(j%5)*60;
  int x=integer(b->dx*flt(scale)),z=integer(b->dz*flt(scale));
  int px=integer(b->x*flt(65536)),py=integer((b->y+b->lift)*flt(65536)),pz=integer(b->z*flt(65536));
  for(int k=0;k<16;k++)m[k]=0;
  AT(s16,m,0)=z>>16;AT(u16,m,32)=z;
  AT(s16,m,4)=(-x)>>16;AT(u16,m,36)=-x;
  AT(u16,m,42)=scale;AT(s16,m,16)=x>>16;AT(u16,m,48)=x;
  AT(s16,m,20)=z>>16;AT(u16,m,52)=z;
  AT(s16,m,24)=px>>16;AT(u16,m,56)=px;AT(s16,m,26)=py>>16;AT(u16,m,58)=py;
  AT(s16,m,28)=pz>>16;AT(u16,m,60)=pz;AT(s16,m,30)=1;
  emit(head,pushed?0xda380003:0xda380002,(u32)m&0x1fffffff);pushed=1;
  emit(head,0xde000000,0x0b000000|i->broodDL[b->frame]);
 }
 if(pushed)emit(head,0xd8380002,64);
 emit(head,0xe7000000,0);
}
