typedef unsigned int u32;
typedef unsigned char u8;
typedef signed short s16;
typedef struct { u32 word, pointer; } Gfx;
typedef struct { s16 x,y,z; u8 rest[10]; } Vertex;
#define AT(t,p,o) (*(volatile t*)((u8*)(p)+(o)))
#define FN(t,a) ((t)(a))
#define Translate FN(void(*)(float,float,float,int),0x8018132c)
#define RotateY FN(void(*)(int,int),0x80181a3c)
#define MatrixNew FN(void*(*)(void*),0x80182ad0)
#define Sin smooth_sine
static inline __attribute__((always_inline)) float smooth_sine(int angle) {
    int signedAngle=(s16)angle;
    float x=(float)signedAngle/32768;
    float value=4*x*(1-(x<0?-x:x));
    return value*(.775f+.225f*(value<0?-value:value));
}
static inline __attribute__((always_inline)) void emit(Gfx** p,u32 w,u32 a) {
    (*p)->word=w;(*p)->pointer=a;(*p)++;
}
void draw(u8* play,u8* actor,u8* mesh,const u32* info) {
    u8* gfx=(u8*)AT(u32,play,0);
    Gfx** head=(Gfx**)(gfx+0x2b0);
    u8** tail=(u8**)(gfx+0x2b4);
    unsigned frame=AT(u32,play,0x18840);
    unsigned pose=(frame/3)%66;
    const s16* current=(const s16*)(mesh+info[0]+pose*12);
    const s16* next=(const s16*)(mesh+info[0]+((pose+1)%66)*12);
    int fraction=frame%3;
    int angles[3];
    for(unsigned i=0;i<3;i++){
        int difference=(s16)(next[i]-current[i]);
        angles[i]=current[i]+difference*fraction/3;
    }
    float pitch=Sin(angles[0]/3),yaw=Sin(angles[1]/3);
    float sway=Sin(frame*550)*0.45f;
    Translate(AT(float,actor,0x24),AT(float,actor,0x28),AT(float,actor,0x2c),0);
    RotateY((s16)(AT(s16,actor,0xbe)+32768),1);
    ((void(*)(float,float,float,int))0x8018142c)(0.0625f,0.0625f,0.0625f,1);
    void* matrix=MatrixNew(gfx);
    if (!matrix) return;
    emit(head,0xda380003,(u32)matrix&0x1fffffff);
    emit(head,0xdb06002c,(u32)mesh&0x1fffffff);
    for(unsigned group=0;group<2;group++) {
        const Gfx* original=(const Gfx*)(mesh+info[group+1]);
        unsigned count=0,total=0;
        do{
            Gfx c=original[count++];
            if(c.word>>24==1)total+=(c.word>>12&255)*16;
            if(c.word>>24==0xdf)break;
        }while(count<800);
        unsigned size=(total+8*count+15)&~15;
        if(*tail-(u8*)*head<size+10000)return;
        *tail-=size;
        Vertex* v=(Vertex*)*tail;
        Gfx* display=(Gfx*)(*tail+total);
        for(unsigned i=0;i<count;i++){
            Gfx c=original[i];
            if(c.word>>24==1){
                const Vertex* src=(const Vertex*)(mesh+(c.pointer&0xffffff));
                unsigned n=c.word>>12&255;
                c.pointer=(u32)v&0x1fffffff;
                for(unsigned j=0;j<n;j++){
                    *v=src[j];
                    v->x*=16;v->y*=16;v->z*=16;
                    float height=v->y>448?v->y-448:0;
                    if(height>0){
                        float x=v->x,z=v->z;
                        v->x+=yaw*z;
                        v->z-=yaw*x;
                        v->z+=pitch*height*.35f;
                    }
                    if(v->y>192)v->x+=sway*(v->y-192)/40;
                    v++;
                }
            }
            display[i]=c;
        }
        emit(head,0xde000000,(u32)display&0x1fffffff);
    }
    emit(head,0xdb06002c,AT(u32,(u8*)0x801efa00,44));
    AT(float,actor,0x3c)=AT(float,actor,0x24);
    AT(float,actor,0x40)=AT(float,actor,0x28)+54;
    AT(float,actor,0x44)=AT(float,actor,0x2c);
}
