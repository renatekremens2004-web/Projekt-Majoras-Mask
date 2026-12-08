#include "runtime.h"
/* Runs after the existing player update, preserving every earlier player hook.
   There are no inactive Doctor actors in other scenes and no save writes. */
void director(u8*player,u8*p,Info*i,int initial){
 u8*a=AT(u8*,p,0x1ce4);for(;a;a=AT(u8*,a,0x12c))if(AT(u16,a,0)==0x2c&&AT(u32,a,0x138))return;
 if(!initial&&(AT(u8,p,0x18875)||AT(u8,p,0x18845)||FN(int(*)(void*),0x80123894)(p)))return;
 Phase*r=findPhase(p,i);if(!r)return;
 float v[3];u16 yaw;position(i,r,v,&yaw);if(!roomLoaded(p,expectedRoom(p,v)))return;
 /* During a room fade there is no visible materialization. Later arrivals wait
    while inside the live camera cone; moving the camera permits the spawn. */
 if(!initial&&AT(u32,p,0x18840)>8){
  u8*c=AT(u8*,p,0x800+4*AT(s16,p,0x810));if(!c)return;
  float x=v[0]-AT(float,c,0x5c),y=v[1]+flt(34)-AT(float,c,0x60),z=v[2]-AT(float,c,0x64);
  float fx=AT(float,c,0x50)-AT(float,c,0x5c),fy=AT(float,c,0x54)-AT(float,c,0x60),fz=AT(float,c,0x58)-AT(float,c,0x64);
  float dot=x*fx+y*fy+z*fz,dd=x*x+y*y+z*z,ff=fx*fx+fy*fy+fz*fz;
  if(dot>flt(0)&&dot*dot>dd*ff*(flt(32)/flt(100)))return;
 }
 FN(u8*(*)(void*,void*,int,float,float,float,int,int,int,int),0x800ba9e4)(p+0x1ca0,p,0x2c,v[0],v[1],v[2],0,(s16)yaw,0,0);
}
