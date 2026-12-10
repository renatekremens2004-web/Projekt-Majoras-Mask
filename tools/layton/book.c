/* Native, frozen-world reader for the user-supplied guide. */
#include "../doctor/runtime.h"
typedef struct {u32 pages,scratch,legends,columns,rows,digits;u32 sources[];}Book;
typedef struct {u32 magic;int open,page,zoom,x,y;u8 pad[40];u8 pixels[163840];u8 overview[24576];u8 lists[2][8192];}State;
typedef struct {u32 a,b;} Gfx;
INLINE void emit(Gfx**p,u32 a,u32 b){(*p)->a=a;(*p)->b=b;++*p;}
INLINE State* state(Book*i){return (State*)((u8*)i+i->scratch);}
INLINE void load(Book*i,State*s){FN(void(*)(u32,void*,u32),0x800811c8)(i->sources[s->page*2],s->pixels,i->sources[s->page*2+1]);
 for(int y=0;y<256;y++)for(int x=0;x<192;x+=2){
  int packed=0;
  for(int k=0;k<2;k++){
   int value=15,xx=x+k;
   if(xx<170&&y<213){int total=0;
    for(int dy=0;dy<3;dy++)for(int dx=0;dx<3;dx++){
     int sx=xx*3+dx,sy=y*3+dy;
     int at=((sy>>6)*8+(sx>>6))*2048+(sy&63)*32+((sx&63)>>1);
     int pair=s->pixels[at];total+=(sx&1)?pair&15:pair>>4;
    }value=(total+4)/9;
   }packed=(packed<<4)|value;
  }
  s->overview[((y>>6)*3+(x>>6))*2048+(y&63)*32+((x&63)>>1)]=packed;
 }
 FN(void(*)(void*,u32),0x8008a780)(s->pixels,188416);}
int bookUpdate(u8*p,Book*i){
 State*s=state(i);u16 pressed=AT(u16,p,0x20),held=AT(u16,p,0x14);
 if(s->magic!=0x424f4f4b){s->magic=0x424f4f4b;s->open=s->page=s->zoom=0;s->x=96;s->y=200;}
 if(s->open){
  if(pressed&0x5000){s->open=0;return 1;}
  int before=s->page;
  if(pressed&0x20&&s->page>0)s->page--;
  if(pressed&0x10&&s->page+1<i->pages)s->page++;
  if(before!=s->page)load(i,s);
  if(pressed&0x8000)s->zoom^=1;
  if(s->zoom){
   if(held&0x200)s->x-=4;if(held&0x100)s->x+=4;
   if(held&0x800)s->y-=4;if(held&0x400)s->y+=4;
   if(s->x<0)s->x=0;if(s->x>192)s->x=192;
   if(s->y<0)s->y=0;if(s->y>400)s->y=400;
  }
  return 1;
 }
 u8*player=AT(u8*,p,0x1ccc);
 if(player&&AT(u8,player,0x153)==1&&AT(u8,player,0x1fc)==0&&(pressed&0x400)&&
    !FN(int(*)(void*),0x80123894)(p)){
  s->open=1;load(i,s);return 1;
 }
 return 0;
}
INLINE void tile(Gfx**h,u8*texture,int x,int y,int width,int height,int div,int crop,int cropHeight){
 int ww=(crop+div-1)/div,hh=(cropHeight+div-1)/div;
 int x0=x<0?0:x,y0=y<0?0:y,x1=x+ww>320?320:x+ww,y1=y+hh>240?240:y+hh;
 if(x1<=x0||y1<=y0)return;
 emit(h,0xe7000000,0);emit(h,0xfd900000,(u32)texture&0x1fffffff);
 emit(h,0xf5900000,0x07098260);emit(h,0xe6000000,0);
 emit(h,0xf3000000,0x07000000|((width*height/4-1)<<12)|512);
 emit(h,0xe7000000,0);emit(h,0xf5800800,0x00098260);
 emit(h,0xf2000000,((width-1)*4<<12)|(height-1)*4);
 emit(h,0xe4000000|((x1-1)*4<<12)|(y1-1)*4,(x0*4<<12)|y0*4);
 emit(h,0xe1000000,(((x0-x)*(div*32))<<16)|((y0-y)*(div*32)));
 emit(h,0xf1000000,((div*4096)<<16)|(div*1024));
}
void bookDraw(u8*p,Book*i){
 State*s=state(i);if(s->magic!=0x424f4f4b||!s->open)return;
 u8*gfx=AT(u8*,p,0);Gfx**overlay=(Gfx**)(gfx+0x2a0);
 int frame=AT(u32,s->pad,0)^1;AT(u32,s->pad,0)=frame;
 Gfx*cursor=(Gfx*)s->lists[frame&1];Gfx**h=&cursor;
 emit(overlay,0xde000000,(u32)cursor&0x1fffffff);
 emit(h,0xe7000000,0);emit(h,0xed000000,0x005003c0);emit(h,0xef200000,0);
 if(s->zoom){
  for(int ty=0;ty<i->rows;ty++)for(int tx=0;tx<i->columns;tx++)
   tile(h,s->pixels+(ty*i->columns+tx)*2048,tx*64-s->x,ty*64-s->y,64,64,1,64,64);
 }else{
  for(int ty=0;ty<4;ty++)for(int tx=0;tx<3;tx++)
   tile(h,s->overview+(ty*3+tx)*2048,75+tx*64,5+ty*64,64,64,1,tx==2?42:64,ty==3?21:64);
 }
 u8*legend=(u8*)i+i->legends;
 for(int tx=0;tx<5;tx++)tile(h,legend+tx*512,tx*64,224,64,16,1,64,16);
 int page=s->page+1,d0=page/100,d1=page/10%10,d2=page%10;
 u8*digits=(u8*)i+i->digits;
 tile(h,digits+d0*512,12,224,64,16,1,8,16);
 tile(h,digits+d1*512,20,224,64,16,1,8,16);
 tile(h,digits+d2*512,28,224,64,16,1,8,16);
 emit(h,0xe7000000,0);emit(h,0xdf000000,0);
}
