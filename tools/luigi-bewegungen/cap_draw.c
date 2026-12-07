typedef unsigned int u32;
typedef unsigned char u8;
typedef struct { u32 word,pointer; } Gfx;
#define AT(t,p,o) (*(volatile t*)((u8*)(p)+(o)))
static inline __attribute__((always_inline)) void emit(Gfx** p,u32 w,u32 a) {
    (*p)->word=w;(*p)->pointer=a;(*p)++;
}
void draw(u8* play,int limb,u8* mesh,const u32* info) {
    if(limb!=16)return;
    u8* gfx=(u8*)AT(u32,play,0);
    Gfx** head=(Gfx**)(gfx+0x2b0);
    void* matrix=((void*(*)(void*))0x80182ad0)(gfx);
    if(!matrix)return;
    emit(head,0xda380003,(u32)matrix&0x1fffffff);
    emit(head,0xdb06002c,(u32)mesh&0x1fffffff);
    emit(head,0xde000000,0x0b000000|info[0]);
    emit(head,0xdb06002c,AT(u32,(u8*)0x801efa00,44));
    ((void(*)(void*))0x8012c73c)(gfx);
}
