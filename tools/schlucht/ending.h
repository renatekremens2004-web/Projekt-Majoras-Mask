/* One actor owns the cast, sound and the forced return. All clocks are PAL
 * game updates, never VI or video frames. The dialogue waits for the player. */
typedef struct { int z; u32 base,mat,dl,eye,mouth,duo,pad; } Figure;
typedef struct { u32 music,size,empty,hand,pool,spray,indices,poses; Figure cast[9]; } Cast;
typedef struct {
    u32 sequence[4]; u16 font,hp;
    int audio,stage,timer;
    float x,z,dx,dz,playerX,playerZ;
} Ending;
#define ENDING(a) ((Ending*)((a)+0x1080))
#define CAST(b) ((Cast*)((u8*)(b)+384))
#define PHYS(addr) ((u32)(addr)&0x1fffffff)
#define HAND_POSE_TICKS 2
#define IMPACT 32
#define CHASE_SURGE 285
#define CHASE_LIMIT 430
#define EXPLORE_TICKS 170
#define SEQT ((u8*)(0x800a5fe0+0x132ef0+99*16))
#define FONT ((u8*)(0x800a5fe0+0x132cd0+99*2))
INLINE void seq(u32 c){FN(void(*)(u32),0x801a9868)(c);}
INLINE void sound(u8*a,int id){FN(void(*)(void*,int),0x800b8c4c)(a,id);}
INLINE void cacheclear(void){u8*t=(u8*)0x801fafd4;u32 start=AT(u32,t,4),end=start+AT(u32,t,12);if(AT(s16,t,0x1e)==99){AT(s16,t,0x1e)=-1;AT(u32,t,0x14)=AT(u32,t,8)=start;}if(AT(s16,t,0x2a)==99){AT(s16,t,0x2a)=-1;AT(u32,t,0x20)=end;}FN(void(*)(int,int),0x80190298)(99,0);}
INLINE void starttrack(Ending *s, u32 address, u32 size) {
    cacheclear();
    for(int j=0;j<4;j++)s->sequence[j]=AT(u32,SEQT,j*4);
    s->font=AT(u16,FONT,0);
    AT(u16,FONT,0)=0x177;
    AT(u32,SEQT,0)=address; AT(u32,SEQT,4)=size;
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
enum { WAIT_FOR_LOCK, RECOGNITION, EXPLORE, OFFER_WARNING, WARNING, HUNT, ATTACK, RETURN };
#define RECOGNITION_TEXT 0x2fa4
#define WARNING_TEXT 0x2fa5
#define TATL_TEXT(link) AT(s16,link,0xa84)
#define FOCUS_ACTOR(link) AT(u8*,link,0x730)

INLINE void encounter(u8 *a,u8 *p,u8 *link,Bank *bank) {
    Ending *s=ENDING(a);
    Cast *cast=CAST(bank);
    int t=++s->timer;
    if(LOOK(a)->tick==14)starttrack(s,cast->music,cast->size);
    int busy=FN(int(*)(void*),0x801529dc)(p+0x4908);
    u8 *fairy=(u8*)AT(u8*,link,0xa80);

    if(s->stage==WAIT_FOR_LOCK){
        if(FOCUS_ACTOR(link)!=a || busy || AT(u8,p,0x18875))return;
        AT(u32,a,4)&=~1u;
        AT(u32,link,0xa6c)|=0x40000000u;
        if(AT(u8,SAVE,0x3f42)==2)
            FN(void(*)(void*,int,void*),0x80151df4)(p,RECOGNITION_TEXT,0);
        s->stage=RECOGNITION;s->timer=0;
    }else if(s->stage==RECOGNITION){
        if(t<12 || busy)return;
        s->stage=EXPLORE;s->timer=0;
    }else if(s->stage==EXPLORE){
        if(t<EXPLORE_TICKS || busy || AT(u8,p,0x18875))return;
        sound(link,0x685d);
        s->stage=OFFER_WARNING;s->timer=0;
    }else if(s->stage==OFFER_WARNING){
        if(AT(u8,SAVE,0x3f42)==2){
            if(!fairy)return;
            if(AT(u8*,link,0xa88)!=fairy || AT(u16,fairy,0x116)!=WARNING_TEXT){
                TATL_TEXT(link)=WARNING_TEXT;
                return;
            }
        }
        s->stage=WARNING;s->timer=0;
    }else if(s->stage==WARNING){
        if(t<12 || busy || (AT(u32,link,0xa6c)&0x40))return;
        TATL_TEXT(link)=0;
        s->stage=HUNT;s->timer=0;
        s->playerX=AT(float,link,0x24);
        s->playerZ=AT(float,link,0x2c);
        u8 *camera=(u8*)AT(u8*,p,0x800+4*AT(u16,p,0x810));
        float dir=AT(float,camera,0x64)>s->playerZ ? flt(-1) : flt(1);
        // Keep the first sighting inside the canyon even near an end wall.
        if(s->playerZ+dir*flt(1040)>flt(3650) || s->playerZ+dir*flt(1040)<flt(-6250))dir=-dir;
        s->x=flt(0);s->z=s->playerZ+dir*flt(1040);
        s->dx=flt(0);s->dz=-dir;
    }else if(s->stage==HUNT){
        if(t==45)musicend(s);
        if(t==53)starttrack(s,cast->cast[0].pad,cast->cast[1].pad);
        float x=AT(float,link,0x24),z=AT(float,link,0x2c);
        float dx=x-s->x,dz=z-s->z,dist=rootf(dx*dx+dz*dz);
        float vx=x-s->playerX,vz=z-s->playerZ;
        s->playerX=x;s->playerZ=z;
        if(t<64)return;
        if(dist>flt(1)){
            s->dx=dx/dist;s->dz=dz/dist;
            float pace=flt(27+t/11)/flt(10);
            if(t>CHASE_SURGE){
                int remaining=CHASE_LIMIT-t;
                float surge=dist/flt(remaining>8?remaining:8)+rootf(vx*vx+vz*vz)+flt(1);
                if(pace<surge)pace=surge;
            }
            float stop=flt(t<225?180:60);
            if(pace>dist-stop)pace=dist-stop;
            if(pace>flt(0)){s->x+=s->dx*pace;s->z+=s->dz*pace;}
        }
        // Only take control on contact. Going back the way Link came,
        // standing still or changing direction all use the same pursuit.
        if(t<225 || dist>flt(78) || busy || AT(u8,p,0x18875))return;
        if(!FN(int(*)(void*,void*,int),0x800b6fd0)(p,a,7))return;
        s->stage=ATTACK;s->timer=0;
        s->playerX=s->x-x;s->playerZ=s->z-z;
        s->x=x;s->z=z;
    }else if(s->stage==ATTACK){
        if(t==1)musicend(s);
        if(t==5 && cast->cast[4].pad)starttrack(s,cast->cast[4].pad,cast->cast[5].pad);
        if(t==12)FN(void(*)(void*,int,int),0x800bc4f4)(p,4,5);
        if(t==IMPACT){
            FN(void(*)(void*,int,int),0x800bc4f4)(p,9,8);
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
        if(elapsed>=50){
            /* Restore on scene teardown, after the fade. */
            AT(u16,p,0x1887a)=0xd810;
            AT(u8,p,0x1887f)=2;AT(u8,p,0x18875)=20;
            s->stage=RETURN;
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

/* Expand just the current pose into the inactive F3DEX2 buffer. The triangle
 * list and vertex-cache map are shared across the entire animation. */
INLINE void glove(u8 *a,Cmd **h,Cast *c,Ending *s,int t,float x,float height,float z,int fist) {
    u8 *map=(u8*)c+c->indices;
    int count=AT(u16,map,0);
    int frame=fist?38:t/HAND_POSE_TICKS;
    int last=AT(u16,map,2);
    if(frame>last)return;
    int between=!fist && (t%HAND_POSE_TICKS)!=0 && frame<last;
    const s16 *pose=(const s16*)((u8*)c+c->poses)+frame*241*4;
    if(fist)pose=(const s16*)((u8*)c+c->cast[6].pad);
    u32 *vtx=(u32*)(a+0x1400+0x2000*LOOK(a)->page);
    for(int j=0;j<count;j++){
        const s16 *v=pose+map[4+j]*4;
        const s16 *next=v+241*4;
        s16 x=v[0],y=v[1],z=v[2];
        if(between){
            x=(x+next[0])/2;y=(y+next[1])/2;z=(z+next[2])/2;
        }
        u32 zc=(u16)v[3];
        u32 rgb=((zc&0x7c00)<<17)|((zc&0x3e0)<<14)|((zc&31)<<11);
        vtx[4*j]=(u32)(u16)x<<16|(u16)y;
        vtx[4*j+1]=(u32)(u16)z<<16;
        vtx[4*j+2]=0;
        u32 tint=((rgb>>1)&0x007f7f00);
        vtx[4*j+3]=(rgb&0xff000000)|tint|255;
    }
    put(h,0xdb060030,PHYS(vtx));
    float size=flt(1)/flt(16);
    effect(a,h,0,c->hand,x,height,z,s->dx,s->dz,size,size,flt(0),flt(1));
    put(h,0xdb060030,AT(u32,(u8*)0x801efa00,48));
}

INLINE void figures(u8 *a,u8 *p,Bank *bank,Cmd **h) {
    u8 *gfx=(u8*)AT(u8*,p,0);
    Cast *c=CAST(bank);
    u32 base=PHYS(c);
    Ending *s=ENDING(a);
    put(h,0xdb06002c,base);
    Figure *extra=(Figure*)((u8*)c+c->cast[2].pad);
    int extras=c->cast[3].pad;
    for(int j=0;j<9+extras;j++){
        Figure *f=j<9?c->cast+j:extra+(j-9);
        if(absf(LOOK(a)->z-flt(f->z))>flt(1380))continue;
        FN(void(*)(void*),0x8012c73c)(gfx);
        put(h,0xe7000000,0);
        put(h,0xfb000000,0x005500ff);
        put(h,0xfa000000,0xffffffff);
        put(h,0xda380002,base+f->mat);
        if(f->duo==3){
            put(h,0xdb06003c,base+f->base);
            put(h,0xdb060034,base+f->eye);
        }else if(f->duo){
            put(h,0xdb06002c,base+f->base);
            put(h,0xdb060030,base+f->eye);
        }else{
            put(h,0xdb060018,base+f->base);
            put(h,0xdb060020,base+f->eye);
            put(h,0xdb060024,base+f->mouth);
            put(h,0xdb060030,base+c->empty);
            put(h,0xdb060034,base+f->mat);
        }
        put(h,0xde000000,(f->duo==3?0x0f000000:0x0b000000)|f->dl);
        put(h,0xd8380002,64);
        if(f->duo==3)put(h,0xdb06003c,AT(u32,(u8*)0x801efa00,60));
        else if(f->duo)put(h,0xdb06002c,base);
    }
    for(int j=6;j<14;j++)if(j!=11 && j!=7 && j!=10)
        put(h,0xdb060000+j*4,AT(u32,(u8*)0x801efa00,j*4));
    if(s->stage==HUNT){
        if(s->timer>=64){
            int cycle=(s->timer/4)%24;
            int sway=cycle<=12?cycle:24-cycle;
            glove(a,h,c,s,54+sway,s->x,flt(38)+flt(15)*drift(s->timer*13),s->z,0);
        }
        return;
    }
    if(s->stage!=ATTACK && s->stage!=RETURN)return;
    int t=s->timer;
    float one=flt(1),zero=flt(0);
    float x=s->x,z=s->z;
    if(t>=IMPACT){
        int k=t-IMPACT;
        float radius=flt(k<10?40+7*k:110)/flt(1024);
        effect(a,h,1,c->pool,x,one,z,s->dx,s->dz,radius,one,zero,one);
        if(k<11){
            float spread=flt(37+k*10)/flt(1024);
            float rise=flt(55+16*k-2*k*k)/flt(1024);
            effect(a,h,2,c->spray,x,one,z,s->dx,s->dz,spread,rise,zero,one);
        }
    }
    // Take position above Link in world space, then hit straight down.
    // The camera is free to show the same contact from any direction.
    if(t<82){
        float approach=t<12?flt(12-t)/flt(12):zero;
        float height;
        if(t<12)height=flt(65)+flt(t*7);
        else if(t<22)height=flt(149);
        else if(t<IMPACT)height=flt(149)*(one-flt((t-22)*(t-22))/flt(100));
        else if(t<42)height=flt(t-IMPACT);
        else height=flt(10+(t-42)*(t-42)/3);
        glove(a,h,c,s,0,s->x+s->playerX*approach,height,s->z+s->playerZ*approach,1);
    }
}
