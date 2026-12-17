/* One actor owns the cast, sound and the forced return. All clocks are PAL
 * game updates, never VI or video frames. The dialogue waits for the player. */
typedef struct { int z; u32 base,mat,dl,eye,mouth,duo,pad; } Figure;
typedef struct { u32 music,size,empty,hand,pool,spray,pad[2]; Figure cast[9]; } Cast;
typedef struct {
    u32 sequence[4]; u16 font,hp;
    int audio,stage,timer;
    float x,z,dx,dz;
} Ending;
#define ENDING(a) ((Ending*)((a)+0x1080))
#define CAST(b) ((Cast*)((u8*)(b)+384))
#define PHYS(addr) ((u32)(addr)&0x1fffffff)
#define IMPACT 48
#define SEQT ((u8*)(0x800a5fe0+0x132ef0+99*16))
#define FONT ((u8*)(0x800a5fe0+0x132cd0+99*2))
INLINE void seq(u32 c){FN(void(*)(u32),0x801a9868)(c);}
INLINE void sound(u8*a,int id){FN(void(*)(void*,int),0x800b8c4c)(a,id);}
INLINE void cacheclear(void){u8*t=(u8*)0x801fafd4;u32 start=AT(u32,t,4),end=start+AT(u32,t,12);if(AT(s16,t,0x1e)==99){AT(s16,t,0x1e)=-1;AT(u32,t,0x14)=AT(u32,t,8)=start;}if(AT(s16,t,0x2a)==99){AT(s16,t,0x2a)=-1;AT(u32,t,0x20)=end;}FN(void(*)(int,int),0x80190298)(99,0);}
INLINE void startmusic(Cast *i,Ending *s) {
    cacheclear();
    for(int j=0;j<4;j++)s->sequence[j]=AT(u32,SEQT,j*4);
    s->font=AT(u16,FONT,0);
    AT(u16,FONT,0)=0x177;
    AT(u32,SEQT,0)=i->music; AT(u32,SEQT,4)=i->size;
    AT(u32,SEQT,8)=0x02020000; AT(u32,SEQT,12)=0;
    s->audio=1; seq(0x100100ff); seq(99);
}
INLINE void musicend(Ending *s) {
    if(!s->audio)return;
    seq(0x100100ff);
    FN(void(*)(int),0x8018c354)(99);
    cacheclear();
    for(int j=0;j<4;j++)AT(u32,SEQT,j*4)=s->sequence[j];
    AT(u16,FONT,0)=s->font;
    s->audio=0;
}
INLINE void revive(Ending *s) {
    if(s->hp){ AT(u16,SAVE,0x36)=s->hp; s->hp=0; }
}
INLINE void encounter(u8 *a,u8 *p,u8 *link,Bank *bank) {
    Ending *s=ENDING(a);
    int t=++s->timer;
    if(LOOK(a)->tick==14)startmusic(CAST(bank),s);
    u8 *fairy=(u8*)AT(u8*,link,0xa80);
    if(!s->stage){
        float z=AT(float,link,0x2c);
        if(z>flt(2300) && z<flt(3610) && t<720)return;
        if(FN(int(*)(void*),0x801529dc)(p+0x4908) || AT(u8,p,0x18875))return;
        if(!FN(int(*)(void*,void*,int),0x800b6fd0)(p,a,7))return;
        sound(link,0x2925);
        if(AT(u8,SAVE,0x3f42)==2)
            FN(void(*)(void*,int,void*),0x80151df4)(p,0x2fa4,0);
        s->stage=1;s->timer=0;
    }else if(s->stage==1){
        if(t==65)sound(link,0x299a);
        if(fairy && AT(u16,fairy,0)==0x10) {
            AT(u32,link,0xa70)|=0x100000;
            AT(float,fairy,0x58)=AT(float,fairy,0x5c)=AT(float,fairy,0x60)=flt(8)/flt(1000);
            AT(u16,fairy,0x262)&=~8;
            AT(float,fairy,0x24)=AT(float,link,0x24)+flt(19)+flt(5)*drift(t*143);
            AT(float,fairy,0x28)=AT(float,link,0x28)+flt(50)+flt(5)*drift(t*126);
            AT(float,fairy,0x2c)=AT(float,link,0x2c)-flt(12);
        }
        if(t<12 || FN(int(*)(void*),0x801529dc)(p+0x4908))return;
        s->stage=2;s->timer=0;
        s->x=AT(float,link,0x24);s->z=AT(float,link,0x2c);
        u8 *camera=(u8*)AT(u8*,p,0x800+4*AT(u16,p,0x810));
        float dx=AT(float,camera,0x5c)-s->x,dz=AT(float,camera,0x64)-s->z;
        float len=rootf(dx*dx+dz*dz);
        s->dx=len>flt(1)?dx/len:flt(0);s->dz=len>flt(1)?dz/len:flt(1);
        sound(link,0x281b);
    }else if(s->stage==2){
        if(t==27)sound(link,0x28e2);
        if(t==IMPACT){
            musicend(s);
            sound(link,0x680b);sound(link,0x3879);sound(link,0x393b);
            s->hp=AT(u16,SAVE,0x36);
            AT(u16,SAVE,0x36)=0;
            AT(float,link,0x5c)=flt(0);
        }
        int elapsed=t-IMPACT;
        if(elapsed>=0 && elapsed<6){
            AT(u8,p,0x170e9)=elapsed<5;
            AT(u8,p,0x170ea)=235; AT(u8,p,0x170eb)=AT(u8,p,0x170ec)=0;
            AT(u8,p,0x170ed)=180-elapsed*36;
        }
        if(elapsed>=26){
            /* Restore on scene teardown, after the fade. */
            AT(u16,p,0x1887a)=0xd810;
            AT(u8,p,0x1887f)=2;AT(u8,p,0x18875)=20;
            s->stage=3;
        }
    }
}

INLINE void effect(u8 *a,Cmd **h,int slot,u32 dl,float x,float y,float z,float dx,float dz,float sx,float sy,float sn,float cs) {
    s16 *m=(s16*)(a+0x1200+64*(slot+3*LOOK(a)->page));
    for(int k=0;k<16;k++)((u32*)m)[k]=0;
    set(m,0,dz*sx); set(m,2,-dx*sx);
    set(m,4,sn*sy*dx); set(m,5,cs*sy); set(m,6,sn*sy*dz);
    set(m,8,cs*sx*dx); set(m,9,-sn*sx); set(m,10,cs*sx*dz);
    set(m,12,x);set(m,13,y);set(m,14,z);m[15]=1;
    put(h,0xda380002,PHYS(m));
    put(h,0xde000000,0x0b000000|dl);
    put(h,0xd8380002,64);
}

INLINE void figures(u8 *a,u8 *p,Bank *bank,Cmd **h) {
    u8 *gfx=(u8*)AT(u8*,p,0);
    Cast *c=CAST(bank);
    u32 base=PHYS(c);
    Ending *s=ENDING(a);
    put(h,0xdb06002c,base);
    for(int j=0;j<9;j++){
        Figure *f=c->cast+j;
        if(absf(LOOK(a)->z-flt(f->z))>flt(1380))continue;
        FN(void(*)(void*),0x8012c73c)(gfx);
        put(h,0xe7000000,0);
        put(h,0xfb000000,0x005500ff);
        put(h,0xfa000000,0xffffffff);
        put(h,0xda380002,base+f->mat);
        if(f->duo){
            put(h,0xdb06002c,base+f->base);
            put(h,0xdb060030,base+f->eye);
        }else{
            put(h,0xdb060018,base+f->base);
            put(h,0xdb060020,base+f->eye);
            put(h,0xdb060024,base+f->mouth);
            put(h,0xdb060030,base+c->empty);
            put(h,0xdb060034,base+f->mat);
        }
        put(h,0xde000000,0x0b000000|f->dl);
        put(h,0xd8380002,64);
        if(f->duo)put(h,0xdb06002c,base);
    }
    for(int j=6;j<14;j++)if(j!=11 && j!=7 && j!=10)
        put(h,0xdb060000+j*4,AT(u32,(u8*)0x801efa00,j*4));
    if(s->stage<2)return;
    int t=s->timer;
    float one=flt(1),zero=flt(0);
    float hscale=flt(103)/flt(1024);
    float q=t<35?flt(35-t)/flt(35):zero;
    float d=flt(820)*q*q+flt(46)*(t<41?one:t<IMPACT?flt(IMPACT-t)/flt(7):zero);
    float x=s->x-d*s->dx+q*flt(145)*s->dz;
    float z=s->z-d*s->dz-q*flt(145)*s->dx;
    float drop= t<41?zero:t<IMPACT?flt(t-41)/flt(7):one;
    float y=flt(89)+flt(72)*q+flt(25)*((t<35)?zero:t<41?flt(t-35)/flt(6):one)-flt(85)*drop*drop;
    float sn=flt(58)*(one-drop)/flt(100);
    float cs=rootf(one-sn*sn);
    if(t>=IMPACT){
        int k=t-IMPACT;
        float radius=flt(k<10?40+7*k:110)/flt(1024);
        effect(a,h,1,c->pool,x,one,z,s->dx,s->dz,radius,one,zero,one);
        if(k<11){
            float spread=flt(37+k*10)/flt(1024);
            float rise=flt(55+16*k-2*k*k)/flt(1024);
            effect(a,h,2,c->spray,x,one,z,s->dx,s->dz,spread,rise,zero,one);
        }
        if(k>9)y+=flt((k-9)*(k-9));
        if(k>24)return;
    }
    // Come in obliquely so the cuff and thumb separate from the fingers.
    float turn=(flt(76)+q*flt(17)-drop*flt(24))/flt(100);
    float forward=rootf(one-turn*turn);
    effect(a,h,0,c->hand,x,y,z,s->dx*forward-s->dz*turn,s->dz*forward+s->dx*turn,
           hscale,hscale,sn,cs);
}
