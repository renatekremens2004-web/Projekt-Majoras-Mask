/* PAL Rev.1: interlude at the final Wrath death setup, then native ending. */
#include "../doctor/runtime.h"
typedef struct {u32 a,b;} Gfx;
typedef struct {
 u32 self,state,originalInit,originalDestroy,originalUpdate,originalDraw;
 u32 mesh,display,poses,script,musicOffset,musicBytes,fontList,notification,portal,leaf;
 u32 originalTransform,fragmentTable;
} Finale;
typedef struct {
 u32 owner,stage,tick,script,sequence[4];u16 font; s16 setting,bg;u16 flags;
 float fov; s16 ambient[3];u16 pad;u32 camera;
 u32 matrices[3][18][16];Gfx scroll[3][2];u32 piecesDrawn,deathRestarts;
} State;
typedef char StateFitsReservedSpace[sizeof(State)<=3568?1:-1];
#define SEQT ((u8*)(0x800a5fe0+0x132ef0+97*16))
#define FONTT ((u8*)(0x800a5fe0+0x132cd0))
INLINE u8* base(Finale*i){return (u8*)i-i->self;}
INLINE State* state(Finale*i){return (State*)(base(i)+i->state);}
INLINE void emit(Gfx**p,u32 a,u32 b){(*p)->a=a;(*p)->b=b;++*p;}
INLINE void seq(u32 cmd){FN(void(*)(u32),0x801a9868)(cmd);}
INLINE void sound(int id){FN(void(*)(int),0x8019ff78)(id);}
INLINE void stopSound(int id){FN(void(*)(void*,int),0x801a81e8)((void*)0x801d3dd4,id);}
INLINE void translate(float x,float y,float z){FN(void(*)(float,float,float,int),0x8018132c)(z,y,-x,0);}
INLINE void scale(float x,float y,float z){FN(void(*)(float,float,float,int),0x8018142c)(x,y,z,1);}
INLINE void yaw(int a){FN(void(*)(int,int),0x80181a3c)(a+0x4000,1);}
INLINE void load(u8*p,Gfx**head){void*m=FN(void*(*)(void*),0x80182ad0)(AT(u8*,p,0));if(m)emit(head,0xda380003,(u32)m&0x1fffffff);}
INLINE void restore(u8*a,u8*p,Finale*i,State*s){
 if(!s->camera)return;
 stopSound(0x3a0a);stopSound(0x3a0b);stopSound(0x1833);
 seq(0x4005007f);seq(0x100100ff);
 for(int j=0;j<4;j++)AT(u32,SEQT,j*4)=s->sequence[j];AT(u16,FONTT,194)=s->font;
 u8*c=(u8*)s->camera;AT(u16,c,0x14a)&=~1u;
 FN(int(*)(void*,int),0x800df888)(c,s->setting);AT(s16,c,0x148)=s->bg;AT(u16,c,0x14c)=s->flags;AT(float,c,0xfc)=s->fov;
 FN(int(*)(void*,void*,int),0x800b6fd8)(p,a,6);
 for(int j=0;j<3;j++)AT(s16,p,0x17090+2*j)=s->ambient[j];AT(u8,p,0x170e9)=0;s->camera=0;
}
void init(u8*a,u8*p,Finale*i){
 FN(void(*)(void*,void*),base(i)+i->originalInit)(a,p);
 if(AT(s16,a,0x1c)==30){State*s=state(i);s->owner=(u32)a;s->stage=s->tick=s->script=s->camera=s->piecesDrawn=s->deathRestarts=0;}
}
void destroy(u8*a,u8*p,Finale*i){State*s=state(i);if(s->owner==(u32)a)restore(a,p,i,s);FN(void(*)(void*,void*),base(i)+i->originalDestroy)(a,p);}
INLINE void camera(u8*a,u8*p,Finale*i,State*s){
 u8*c=AT(u8*,p,0x800);
 if(!s->camera){
  s->setting=AT(s16,c,0x142);s->bg=AT(s16,c,0x148);s->flags=AT(u16,c,0x14c);s->fov=AT(float,c,0xfc);
  for(int j=0;j<3;j++)s->ambient[j]=AT(s16,p,0x17090+j*2);
  FN(int(*)(void*,void*,int),0x800b6fd8)(p,a,7);AT(u16,c,0x14a)&=~1u;
  FN(int(*)(void*,int),0x800df888)(c,10);AT(s16,c,0x148)=-1;AT(u16,c,0x14c)|=1025;s->camera=(u32)c;
  for(int j=0;j<4;j++)s->sequence[j]=AT(u32,SEQT,j*4);s->font=AT(u16,FONTT,194);
  AT(u32,SEQT,0)=i->musicOffset;AT(u32,SEQT,4)=i->musicBytes;AT(u32,SEQT,8)=0x02020000;AT(u32,SEQT,12)=0;AT(u16,FONTT,194)=i->fontList;seq(97);
 }
 AT(u16,c,0x14a)&=~1u;FN(int(*)(void*,int,int),0x800df6ac)(c,10,3);AT(s16,c,0x148)=-1;AT(u16,c,0x14c)|=1025;
 int shot=s->stage,t=s->tick;float k=flt(t<100?t:100)/flt(100);k=k*k*(flt(3)-flt(2)*k);
 float x,y,z,at,fy=flt(60);
 if(shot==1){x=flt(180)+flt(80)*k;y=flt(100)+flt(20)*k;z=flt(-560)+flt(250)*k;at=flt(-820)+flt(150)*k;}
 else if(shot==2){x=flt(140)-flt(15)*k;y=flt(95);z=flt(-350)+flt(20)*k;at=flt(-540);}
 else if(shot==3){x=flt(125)+flt(155)*k;y=flt(95)+flt(40)*k;z=flt(-330)+flt(240)*k;at=flt(-540)+flt(220)*k;}
 else{
  int strength=t<8?8:t<30?3:t<60?1:0;
  int kick=t<8?t*2:t<24?24-t:0;
  x=flt(280+kick);y=flt(135);z=flt(-90);at=flt(-320);
  x+=flt(((t*13)%7-3)*strength)/flt(3);y+=flt(((t*7)%5-2)*strength)/flt(3);
 }
 AT(float,c,0x50)=at;AT(float,c,0x54)=fy;AT(float,c,0x58)=flt(0);
 AT(float,c,0x5c)=AT(float,c,0x74)=z;AT(float,c,0x60)=AT(float,c,0x78)=y;AT(float,c,0x64)=AT(float,c,0x7c)=-x;AT(float,c,0xfc)=flt(shot==2?48:60);
}
INLINE void lightning(u8*p,int x,int y,int z,int scale,int yaw){
 float pos[3]={flt(z),flt(y),flt(-x)};u32 white=0xfff0ffff,glow=0xff499eff;
 FN(void(*)(void*,void*,void*,void*,int,int,int,int),0x800b2538)(p,pos,&white,&glow,scale,yaw,7,1);
}
typedef struct {float pos[3],velocity[3],accel[3];u32 primary,environment;s16 alphaStep,scale;int life;s16 rotSpeed,yaw;u8 mode;} ImpactSpark;
INLINE void impact(u8*p,int t){
 ImpactSpark e;e.primary=0xffffffff;e.environment=0xff61baff;e.alphaStep=-30;e.scale=1500;e.life=16;e.rotSpeed=0x1000;e.yaw=t*1900;e.mode=1;
 for(int j=0;j<3;j++)e.accel[j]=flt(0);
 for(int j=0;j<4;j++){
  e.pos[0]=flt(-140+(t+j*7)%23);e.pos[1]=flt(50+j*14);e.pos[2]=flt(j*11-16);
  e.velocity[0]=flt(j-1);e.velocity[1]=flt(2+j)/flt(2);e.velocity[2]=flt(j%2?2:-2);
  FN(void(*)(void*,int,int,void*),0x800b09f4)(p,1,128,&e);
 }
}
void update(u8*a,u8*p,Finale*i){
 State*s=state(i);
 if(s->owner!=(u32)a||s->stage==0||s->stage==5){
  FN(void(*)(void*,void*),base(i)+i->originalUpdate)(a,p);
  if(s->owner==(u32)a&&s->stage==0&&AT(u8,a,0xb7)==0&&AT(s16,a,0x15c)>=999){
   s->stage=1;s->tick=0;s->script=0;AT(float,a,0x24)=flt(-160);AT(float,a,0x28)=flt(0);AT(float,a,0x2c)=flt(0);AT(s16,a,0xbe)=-0x4000;
  }else return;
 }
 if(s->stage==5)return;
 camera(a,p,i,s);s->tick++;
 if(s->stage==1){
  if(s->tick==24)sound(0x2800);
  if(s->tick<28&&s->tick%5==0)lightning(p,0,45,-822,35,s->tick*3000);
  if(s->tick>=180){s->stage=2;s->tick=0;}
 }else if(s->stage==2){
  if(FN(int(*)(void*,void*,void*,void*,void*),0x8010bd58)(a,p,base(i)+i->script,0,&s->script)){s->stage=3;s->tick=0;}
 }else if(s->stage==3){
  if(s->tick==1){seq(0x40050050);sound(0x3a0a);}
  if(s->tick==45)sound(0x1833);
  if(s->tick%5==0)lightning(p,0,73,-497,30+s->tick,0x4000);
  if(s->tick>=100){
   s->stage=4;s->tick=0;
   // Register the real person and display the native writing notification at
   // the exact laser onset. Queue processing also sets the saved event flag.
   int known=AT(u8,SAVE,0xf5b)&128;FN(void(*)(void*,int),0x801520f8)(p,55);
   int shown=FN(int(*)(void*),0x801521e0)(p);
   if(!shown&&!known){FN(void(*)(void*,int,void*),0x80151df4)(p,i->notification,0);sound(0x4855);}
   stopSound(0x3a0a);stopSound(0x1833);sound(0x3a0b);
  }
 }else if(s->stage==4){
  int t=s->tick;
  if(t==60)stopSound(0x3a0b);
  if(t==4){sound(0x28e1);impact(p,t);}
  if(t==13){sound(0x183c);impact(p,t);}
  if(t==22||t==36)impact(p,t);
  if(t>2&&t<38&&!(t>=4&&t<=6))FN(int(*)(void*),0x80137070)(a+0x190);
  if(t<25){AT(float,a,0x24)=flt(-160+(t>3?(t-3)*2:0));AT(s16,a,0x15e)=25-t;}
  if(s->tick<60&&s->tick%4==0){lightning(p,0,65,-480+s->tick%20*16,90,0x4000);lightning(p,20,90,-170,70,s->tick*1600);}
  int pulse=s->tick<8?s->tick*10:s->tick<18?80-s->tick*2:s->tick<60?20+s->tick%3*3:s->tick<80?(80-s->tick):0;
  AT(u8,p,0x170e9)=pulse>0;AT(u8,p,0x170ea)=255;AT(u8,p,0x170eb)=165;AT(u8,p,0x170ec)=226;AT(u8,p,0x170ed)=pulse;
  if(s->tick>=110&&AT(u8,p,0x1682e)==0){s->deathRestarts++;restore(a,p,i,s);s->stage=5;s->tick=0;}
 }
}
INLINE void rig(State*s,Finale*i,u8*p,int mode,int frame){
 int tick=AT(u32,p,0x18840),step=tick%3;u32(*dst)[16]=s->matrices[tick%3];
 s16*left=(s16*)(base(i)+i->poses+(mode*32+frame)*18*24);s16*right=(s16*)(base(i)+i->poses+(mode*32+(mode>=2?(frame<31?frame+1:31):((frame+1)&31)))*18*24);
 for(int j=0;j<18;j++)for(int col=0;col<4;col++)for(int row=0;row<4;row++){
  int n=col*4+row,v=row==3?(col==3?65536:0):((left[j*12+col*3+row]*(3-step)+right[j*12+col*3+row]*step)/3)*(col<3?4:4096);
  AT(u16,dst[j],n*2)=(u32)v>>16;AT(u16,dst[j],32+n*2)=v;
 }
}
// Only the temporary drawing matrices are scattered. Joint animation, action
// function and death-cutscene state remain intact for the ridiculous repeat.
void pieces(u8*p,int limb,u8*a,Finale*i){
 FN(void(*)(void*,int,void*),base(i)+i->originalTransform)(p,limb,a);
 State*s=state(i);if(s->owner!=(u32)a||s->stage!=4||s->tick<14)return;
 const u32 visible=(1u<<2)|(1u<<4)|(1u<<6)|(1u<<7)|(1u<<9)|(1u<<11)|(1u<<12)|(1u<<14)|(1u<<16)|(1u<<18)|(1u<<19)|(1u<<21)|(1u<<23)|(1u<<24)|(1u<<26)|(1u<<27);
 if(!(visible&(1u<<limb)))return;
 int t=s->tick-14;float*m=FN(float*(*)(void),0x801812c4)();
 m[12]+=flt(((limb*7)%11-5)*t)/flt(2);
 m[13]+=flt((5+limb%6)*t)-flt(t*t)/flt(9);if(m[13]<flt(5))m[13]=flt(5);
 m[14]+=flt(((limb*11)%13-6)*t)/flt(2);
 FN(void(*)(int,int),0x80181508)(t*(limb%2?1700:-1300),1);
 FN(void(*)(int,int),0x80181d88)(t*(limb%3?1100:-1500),1);
 float shrink=t<65?flt(1):t<80?flt(80-t)/flt(15):flt(0);scale(shrink,shrink,shrink);
 if(t<80)s->piecesDrawn++;
}
void draw(u8*a,u8*p,Finale*i){
 State*s=state(i);int burst=s->owner==(u32)a&&s->stage==4&&s->tick>=14;
 float whip=AT(float,a,0x77c);u8 shadow=AT(u8,a,0xab48);
 u32 saved[16];u32*parts=(u32*)(base(i)+i->fragmentTable);u8*object=(u8*)(AT(u32,(u8*)0x801efa00,24)|0x80000000u);
 if(burst){
  AT(float,a,0x77c)=flt(0);AT(u8,a,0xab48)=1;
  for(int j=0;j<16;j++){saved[j]=AT(u32,object,parts[j*2]);AT(u32,object,parts[j*2])=0x0b000000|parts[j*2+1];}
  Gfx**opa=(Gfx**)(AT(u8*,p,0)+0x2b0);emit(opa,0xdb06002c,((u32)base(i)+i->mesh)&0x1fffffff);
 }
 FN(void(*)(void*,void*),base(i)+i->originalDraw)(a,p);
 if(burst){
  AT(float,a,0x77c)=whip;AT(u8,a,0xab48)=shadow;
  for(int j=0;j<16;j++)AT(u32,object,parts[j*2])=saved[j];
  Gfx**opa=(Gfx**)(AT(u8*,p,0)+0x2b0);emit(opa,0xdb06002c,AT(u32,(u8*)0x801efa00,44));
 }
 if(s->owner!=(u32)a||s->stage==0||s->stage==5)return;
 u8*gfx=AT(u8*,p,0);Gfx**head=(Gfx**)(gfx+0x2b0);int tick=AT(u32,p,0x18840);
 FN(void(*)(void*),0x8012c73c)(gfx);
 emit(head,0xd9fff9ff,0); // Clear inherited boss face culling for both door faces.
 // The door mesh is the native always-loaded wooden MM door.
 translate(flt(-33),flt(0),flt(-839)+flt(1)/flt(10));yaw(0);scale(flt(1)/flt(100),flt(1)/flt(100),flt(1)/flt(100));load(p,head);emit(head,0xdb06002c,((u32)base(i)+i->mesh)&0x1fffffff);emit(head,0xde000000,0x0b000000|i->portal);emit(head,0xdb06002c,AT(u32,(u8*)0x801efa00,44));
 translate(flt(-33),flt(0),flt(-836));yaw(s->stage==1?(s->tick<24?0:s->tick<60?-(s->tick-24)*375:-13500):-13500);scale(flt(1)/flt(100),flt(1)/flt(100),flt(1)/flt(100));
 load(p,head);emit(head,0xdb06002c,((u32)base(i)+i->mesh)&0x1fffffff);emit(head,0xde000000,0x0b000000|i->leaf);emit(head,0xdb06002c,AT(u32,(u8*)0x801efa00,44));
 if(s->stage==1&&s->tick<70)return;
 int z=s->stage==1&&s->tick<170?-822+(s->tick-70)*285/100:-537;
 if(s->stage==4&&s->tick<14)z-=((14-s->tick)*s->tick)/4;
 translate(flt(0),flt(0),flt(z));yaw(0);scale(flt(1)/flt(16),flt(1)/flt(16),flt(1)/flt(16));
 int mode=s->stage==1?0:s->stage==2?1:s->stage==3?2:s->tick<60?3:4;
 int frame=mode<2?(tick/3)&31:mode==2?(s->tick*31/100):mode==3?s->tick:s->tick-60;if(frame>31)frame=31;
 rig(s,i,p,mode,frame);
 emit(head,0xdb06002c,((u32)base(i)+i->mesh)&0x1fffffff);emit(head,0xdb060030,(u32)s->matrices[tick%3]&0x1fffffff);
 FN(void(*)(void*,u32),0x800bdd44)(p,0x0b000000|i->display);
 emit(head,0xdb06002c,AT(u32,(u8*)0x801efa00,44));emit(head,0xdb060030,AT(u32,(u8*)0x801efa00,48));
 if(s->stage==4&&s->tick<60){
  // Majora's own original beam geometry/texture, now fired by the bird.
  Gfx**xlu=(Gfx**)(gfx+0x2c0);Gfx*scroll=s->scroll[tick%3];scroll[0].a=0xf2000000|((tick*11)&255);scroll[0].b=0x0007c0fc;scroll[1].a=0xdf000000;scroll[1].b=0;
  emit(xlu,0xdb060030,(u32)scroll&0x1fffffff);emit(xlu,0xe7000000,0);emit(xlu,0xfa000000,0xffe6f4d0);emit(xlu,0xfb000000,0xff3f9680);
  float grow=flt(s->tick<4?s->tick:4)/flt(4),width=flt(s->tick<12?14-s->tick/2:5+s->tick%4)/flt(100);if(s->tick>45)width*=flt(60-s->tick)/flt(15);
  translate(flt(0),flt(70),flt(-497));yaw(0);scale(width,width,flt(337)*grow/flt(20100));load(p,xlu);emit(xlu,0xde000000,0x0600c7d8);
  emit(xlu,0xfa000000,0xffffffff);emit(xlu,0xfb000000,0xffd0edff);translate(flt(0),flt(70),flt(-497));yaw(0);scale(width/flt(3),width/flt(3),flt(340)*grow/flt(20100));load(p,xlu);emit(xlu,0xde000000,0x0600c7d8);emit(xlu,0xdb060030,AT(u32,(u8*)0x801efa00,48));
 }
}
