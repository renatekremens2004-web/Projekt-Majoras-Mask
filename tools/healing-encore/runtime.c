/* PAL Rev1: one deliberately excessive encore inside the native teaching scene. */
#define Info DoctorInfo
#include "../doctor/runtime.h"
#undef Info
#include "score.c"

typedef struct {u32 a,b;} EncoreGfx;
typedef struct {
    u32 self,state,originalInit,originalDestroy,originalUpdate,originalDraw;
    u32 drawWrapper,events,eventCount,musicOffset,musicBytes,durationMs,animInfo,ui,tatlText,sellerText;
} EncoreInfo;
typedef struct {
    u32 owner,phase,triggerCounter,musicCounter,elapsedMs;
    u32 savedIndex,msgLength,sequence[4],musicChanged;
    u32 camera,activeFrames,drawFrames,maxCommands,buffer,doneAt,triggerFrame,nativeResume;
    u16 cameraSetting,cameraBg,cameraFlags,cameraMode;
    float fov,oldAt[3],oldEye[3],oldNext[3];
    u32 scoreErrors,strippedInputFrames,seqStarted,tailCounter,savedBgm,savedBgmEnabled,lastHeads,maxHeads;
} EncoreHeader;
typedef struct {
    EncoreHeader h;
    u8 reserved[256-sizeof(EncoreHeader)];
    EncoreGfx work[2][2048];
} EncoreState;
_Static_assert(sizeof(EncoreState)==33024,"fixed score workspace");
#define SEQT ((u8*)(0x800a5fe0+0x132ef0+0x63*16))
INLINE u8* encore_base(EncoreInfo*i){return (u8*)i-i->self;}
INLINE EncoreState* encore_state(EncoreInfo*i){return (EncoreState*)(encore_base(i)+i->state);}
INLINE u32 encore_counter(void){u32 n;__asm__ volatile("mfc0 %0,$9":"=r"(n));return n;}
INLINE u32 encore_ms(u32 start){return (encore_counter()-start)/46875u;}
INLINE void encore_seq(u32 cmd){FN(void(*)(u32),0x801a9868)(cmd);}
INLINE void encore_instrument_off(void){FN(void(*)(int),0x8019d1b0)(0);}
INLINE void encore_cache_clear(void){
    /* Only the two temporary sequence entries can contain our temporary load. */
    u8*t=(u8*)0x801fafd4;u32 start=AT(u32,t,4),end=start+AT(u32,t,12);
    if(AT(s16,t,0x1e)==0x63){AT(s16,t,0x1e)=-1;AT(u32,t,0x14)=start;AT(u32,t,8)=start;}
    if(AT(s16,t,0x2a)==0x63){AT(s16,t,0x2a)=-1;AT(u32,t,0x20)=end;}
    FN(void(*)(int,int),0x80190298)(0x63,0);
}
INLINE void encore_sequence_restore(EncoreHeader*s){
    if(!s->musicChanged)return;
    encore_seq(0x100100ff);
    FN(void(*)(int),0x8018c354)(0x63);
    encore_cache_clear();
    for(int j=0;j<4;j++)AT(u32,SEQT,j*4)=s->sequence[j];
    if(s->savedBgmEnabled)encore_seq(s->savedBgm);
    s->musicChanged=0;
}
INLINE void encore_camera_restore(u8*p,EncoreHeader*s){
    if(!s->camera)return;
    u8*c=(u8*)s->camera;
    AT(s16,c,0x142)=s->cameraSetting;AT(s16,c,0x148)=s->cameraBg;
    AT(u16,c,0x14c)=s->cameraFlags;AT(s16,c,0x144)=s->cameraMode;
    AT(float,c,0xfc)=s->fov;
    for(int j=0;j<3;j++){
        AT(float,c,0x50+4*j)=s->oldAt[j];AT(float,c,0x5c+4*j)=s->oldEye[j];
        AT(float,c,0x74+4*j)=s->oldNext[j];
    }
    s->camera=0;
}
INLINE void encore_camera(u8*p,EncoreHeader*s,u32 elapsed){
    u8*c=(u8*)s->camera;if(!c)return;
    if(elapsed<300)return;
    float blend=elapsed>=660?flt(1):flt(elapsed-300)/flt(360);
    blend=blend*blend*(flt(3)-flt(2)*blend);
    float at[3]={flt(18),flt(-4),flt(-164)};
    float eye[3]={flt(-72),flt(30),flt(-216)};
    if(s->phase==2){
        /* Gentle motion keeps the original keyboard framing; no extra cuts. */
        u32 t=s->elapsedMs;int wave=(int)((t/100)%160);
        if(wave>80)wave=160-wave;
        eye[0]+=flt(wave-40)/flt(10);
        eye[1]+=flt(wave-40)/flt(40);
    }
    AT(s16,c,0x142)=10;AT(s16,c,0x148)=-1;AT(u16,c,0x14c)|=1025;
    AT(u16,c,0x14a)&=~1u;
    for(int j=0;j<3;j++){
        AT(float,c,0x50+4*j)=s->oldAt[j]+(at[j]-s->oldAt[j])*blend;
        float value=s->oldEye[j]+(eye[j]-s->oldEye[j])*blend;
        AT(float,c,0x5c+4*j)=AT(float,c,0x74+4*j)=value;
    }
    AT(float,c,0xfc)=s->fov+(flt(50)-s->fov)*blend;
}
INLINE void encore_begin(u8*a,u8*p,EncoreInfo*i,EncoreHeader*s){
    s->phase=1;s->triggerCounter=encore_counter();s->elapsedMs=0;
    s->triggerFrame=AT(u16,p,0x1f34);s->savedIndex=AT(u32,SAVE,8);
    s->msgLength=AT(u32,p,0x1681c);AT(u32,SAVE,8)=0;
    s->savedBgm=AT(u8,(u8*)0x801fc910,4);s->savedBgmEnabled=(AT(u8,(u8*)0x801fc910,0)&0x80)!=0;
    u16 cameraId=AT(u16,p,0x810);u8*c=AT(u8*,p,0x800+4*cameraId);s->camera=(u32)c;
    s->cameraSetting=AT(s16,c,0x142);s->cameraBg=AT(s16,c,0x148);
    s->cameraFlags=AT(u16,c,0x14c);s->cameraMode=AT(s16,c,0x144);s->fov=AT(float,c,0xfc);
    for(int j=0;j<3;j++){
        s->oldAt[j]=AT(float,c,0x50+j*4);s->oldEye[j]=AT(float,c,0x5c+j*4);
        s->oldNext[j]=AT(float,c,0x74+j*4);
    }
    encore_instrument_off();AT(u16,p,0x16936)=1;
    AT(u8,p,0x1682e)=0;AT(u32,p,0x1681c)=0;
    FN(void(*)(void*,void*,int),0x800bd9e0)(a+0x190,encore_base(i)+i->animInfo,9);
    AT(u8,a,0x1ec)=9;AT(u8,a,0x1f0)=0;
}
INLINE void encore_music_begin(EncoreInfo*i,EncoreHeader*s){
    encore_cache_clear();
    for(int j=0;j<4;j++)s->sequence[j]=AT(u32,SEQT,j*4);
    AT(u32,SEQT,0)=i->musicOffset;AT(u32,SEQT,4)=i->musicBytes;
    AT(u32,SEQT,8)=0x02020000;AT(u32,SEQT,12)=0;s->musicChanged=1;
    encore_seq(0x100100ff);encore_seq(0x63);
    s->musicCounter=encore_counter();s->seqStarted=0;s->tailCounter=0;s->phase=2;
}
INLINE void encore_finish(u8*a,u8*p,EncoreInfo*i,EncoreHeader*s){
    encore_sequence_restore(s);encore_camera_restore(p,s);
    AT(u32,SAVE,8)=s->savedIndex;AT(u32,p,0x1681c)=s->msgLength;
    AT(float,a,0x1ac)=flt(1);
    /* The difficult score is offered first; no song is awarded here. */
    s->tailCounter=encore_counter();s->phase=3;
    AT(u32,SAVE,8)=0;AT(u32,p,0x1681c)=0;AT(u8,p,0x1682e)=0;

}
void encore_init(u8*a,u8*p,EncoreInfo*i){
    FN(void(*)(void*,void*),encore_base(i)+i->originalInit)(a,p);
    if(AT(u16,p,0xa4)==0x63&&(AT(u16,a,0x1c)&3)==0){
        EncoreHeader*s=&encore_state(i)->h;
        if(!s->owner){u32*n=(u32*)s;for(u32 j=0;j<sizeof(*s)/4;j++)n[j]=0;s->owner=(u32)a;}
    }
}
void encore_destroy(u8*a,u8*p,EncoreInfo*i){
    EncoreHeader*s=&encore_state(i)->h;
    if(s->owner==(u32)a){
        if(s->phase==1||s->phase==2){
            encore_sequence_restore(s);encore_camera_restore(p,s);
            AT(u32,SAVE,8)=s->savedIndex;AT(u32,p,0x1681c)=s->msgLength;
        }
        s->owner=0;
    }
    FN(void(*)(void*,void*),encore_base(i)+i->originalDestroy)(a,p);
}
void encore_update(u8*a,u8*p,EncoreInfo*i){
    EncoreState*state=encore_state(i);EncoreHeader*s=&state->h;
    if(s->owner==(u32)a&&(s->phase==3||s->phase>=5)){
        AT(u32,SAVE,8)=0;
        u32 wait=encore_ms(s->tailCounter);
        if(s->phase==3){
            AT(u32,p,0x1681c)=0;AT(u8,p,0x1682e)=0;
            if(wait>700&&((AT(u16,p,0x20)&15)||wait>1400)){
                FN(void(*)(void*,int,void*),0x80151df4)(p,0x1b89,0);
                FN(void(*)(void*,int),0x800b8c4c)(a,0x4827);
                s->phase=5;s->tailCounter=encore_counter();
            }
        }else if(s->phase==5&&wait<=1500){
            /* Hold the native failure display after its textbox has decoded. */
            if(AT(u8,p,0x1682e)>=6){
                AT(u8,p,0x1682e)=0x1e;AT(u8,p,0x1692f)=2;
            }
        }else if(s->phase==5&&wait>1500){
            FN(void(*)(void*,int,void*),0x80151df4)(p,i->tatlText,0);
            s->phase=6;
        }else if(s->phase==6||s->phase==7){
            int state=FN(int(*)(void*),0x801529dc)(p+0x4908);
            if(state==5&&(AT(u16,p,0x20)&0x8000)){
                if(s->phase==6){
                    FN(void(*)(void*,int,void*),0x80151df4)(p,i->sellerText,a);
                    s->camera=(u32)AT(u8*,p,0x800+4*AT(u16,p,0x810));
                    encore_camera(p,s,660);
                    FN(void(*)(void*,void*,int),0x800bd9e0)(a+0x190,encore_base(i)+i->animInfo,8);
                    AT(u8,a,0x1ec)=8;s->phase=7;
                }else{
                    encore_camera_restore(p,s);AT(u32,SAVE,8)=s->savedIndex;
                    FN(void(*)(void*,int),0x80152978)(p,0x19);
                    s->nativeResume=1;s->phase=4;
                }
            }
        }
        if(s->phase==7)FN(int(*)(void*),0x80137070)(a+0x190);
        AT(u32,a,0x13c)=(u32)(encore_base(i)+i->drawWrapper);
        return;
    }
    if(s->owner!=(u32)a||s->phase==0||s->phase==4){
        FN(void(*)(void*,void*),encore_base(i)+i->originalUpdate)(a,p);
        if(s->owner==(u32)a&&s->phase==0&&AT(u16,p,0xa4)==0x63&&
           !(AT(u32,SAVE,0xbc)&0x2000)&&AT(u16,p,0x16938)==0x19&&AT(u8,p,0x1682e)==0x0c){
            encore_begin(a,p,i,s);
        }else return;
    }
    if(s->phase!=1&&s->phase!=2)return;
    s->activeFrames++;u32 total=encore_ms(s->triggerCounter);
    /* Native cutscene RUN state blocks player movement; only its timeline is paused. */
    AT(u32,SAVE,8)=0;AT(u8,p,0x1682e)=0;AT(u32,p,0x1681c)=0;AT(u16,p,0x16936)=1;
    u16 held=AT(u16,p,0x14),pressed=AT(u16,p,0x20);
    if((held|pressed)&0x800f)s->strippedInputFrames++;
    AT(u16,p,0x14)=held&~0x800fu;AT(u16,p,0x20)=pressed&~0x800fu;AT(u16,p,0x1c)&=~0x800fu;
    encore_instrument_off();
    if(s->phase==1&&total>=660){
        FN(void(*)(void*,int),0x800b8c4c)(a,0x697d);encore_music_begin(i,s);
    }
    if(s->phase==2){
        u8*sp=(u8*)0x801fc910;u32 delay=AT(u16,sp,0x10);
        if((AT(u8,sp,0)&0x80)&&AT(u8,sp,4)==0x63&&delay&&delay<=5760){
            s->seqStarted=1;s->elapsedMs=((5760-delay)*625+28)/56;
        }else if(s->seqStarted){
            s->elapsedMs=i->durationMs;if(!s->tailCounter)s->tailCounter=encore_counter();
            if(encore_ms(s->tailCounter)>=1200){encore_finish(a,p,i,s);return;}
        }
        /* A failed audio load must not permanently trap a saved game. Tests
           require seqStarted and the complete native note/timing stream. */
        if(!s->seqStarted&&encore_ms(s->musicCounter)>5000){s->scoreErrors++;encore_finish(a,p,i,s);return;}
    }
    encore_camera(p,s,total);
    AT(float,a,0x1ac)=s->phase==2?flt(1)+flt(7)*flt(s->elapsedMs)/flt(i->durationMs):flt(1);
    FN(int(*)(void*),0x80137070)(a+0x190);
    /* The native update normally rewrites the CHOOSE actor's draw callback. */
    AT(u32,a,0x13c)=(u32)(encore_base(i)+i->drawWrapper);
}
void encore_draw(u8*a,u8*p,EncoreInfo*i){
    u8*b=encore_base(i);EncoreState*state=encore_state(i);EncoreHeader*s=&state->h;
    int active=s->owner==(u32)a&&(s->phase==1||s->phase==2);
    u32 eyes=AT(u32,b,0x1d58),mouth=AT(u32,b,0x1d64);
    if(active&&s->phase==2){AT(u32,b,0x1d58)=AT(u32,b,0x1d60);AT(u32,b,0x1d64)=AT(u32,b,0x1d68);}
    FN(void(*)(void*,void*),b+i->originalDraw)(a,p);
    AT(u32,b,0x1d58)=eyes;AT(u32,b,0x1d64)=mouth;
    if((active&&s->phase==2)||(s->owner==(u32)a&&s->phase==3)){
        s->buffer^=1;unsigned n=healing_score_draw(p,(HealingScoreEvent*)(b+i->events),i->eventCount,
                                               s->phase==3?0xffffffffu:s->elapsedMs,state->work[s->buffer],2048,b+i->ui,&s->lastHeads);
        if(s->lastHeads>s->maxHeads)s->maxHeads=s->lastHeads;
        s->drawFrames++;if(n>s->maxCommands)s->maxCommands=n;if(!n)s->scoreErrors++;
    }
}
