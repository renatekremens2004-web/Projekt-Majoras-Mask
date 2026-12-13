/* PAL Rev1: the original ocarina display graphics, extended to a piano score.
 * Each texture head is one real MIDI attack. The five native button textures
 * are never used to quantize the piano: position/accidental come from MIDI,
 * and native R/Z/stick badges describe the exact chromatic fingering family.
 */
#include "score.h"
typedef unsigned int HScoreU32;
typedef struct { HScoreU32 a,b; } HScoreGfx;
typedef struct {
    HScoreGfx *begin,*head,*end;
    HScoreU32 prim,env,texture;
    int combine,type,overflow;
} HScoreCursor;
HEALING_SCORE_INLINE void hs_emit(HScoreCursor*h,HScoreU32 a,HScoreU32 b){
    if(h->head==h->end){h->overflow=1;return;}
    h->head->a=a;h->head->b=b;h->head++;
}
HEALING_SCORE_INLINE void hs_colors(HScoreCursor*h,HScoreU32 prim,HScoreU32 env){
    if(h->prim==prim&&h->env==env)return;
    hs_emit(h,0xe7000000,0);
    if(h->prim!=prim){hs_emit(h,0xfa000000,prim);h->prim=prim;}
    if(h->env!=env){hs_emit(h,0xfb000000,env);h->env=env;}
}
HEALING_SCORE_INLINE void hs_combine(HScoreCursor*h,int mode){
    if(h->combine==mode)return;
    hs_emit(h,0xe7000000,0);
    if(mode)hs_emit(h,0xfc6196c3,0xff2fffff); /* Native I4 font/clef. */
    else hs_emit(h,0xfc309661,0x552eff7f);    /* Native ocarina IA blend. */
    h->combine=mode;
}
HEALING_SCORE_INLINE void hs_load(HScoreCursor*h,const unsigned char*texture,int type){
    HScoreU32 addr=(HScoreU32)texture&0x1fffffffu;
    if(h->texture==addr&&h->type==type)return;
    hs_emit(h,0xe7000000,0);
    hs_emit(h,type==0||type==3?0xfd700000:0xfd900000,addr);
    hs_emit(h,type==0||type==3?0xf5700000:0xf5900000,0x07000000);
    hs_emit(h,0xe6000000,0);
    hs_emit(h,0xf3000000,type==0?0x0707f400:type==1?0x0703f800:type==2?0x0707f800:0x077ff100);
    hs_emit(h,0xe7000000,0);
    hs_emit(h,type==0?0xf5680400:type==3?0xf5601000:0xf5800200,0);
    hs_emit(h,0xf2000000,type==3?0x001fc0fc:type==2?0x0003c07c:0x0003c03c);
    h->texture=addr;h->type=type;
}
/* Coordinates are logical pixels in quarter units; texture S/T use1/32texel.
 * Only the native cinematic viewport32..207 is drawable, including badges.
 */
HEALING_SCORE_INLINE void hs_quad(HScoreCursor*h,int x,int y,int w,int height,
                                  int s,int t,int sourcew,int sourceh){
    int x0=x,y0=y,x1=x+w,y1=y+height;
    int dsdx=sourcew*4096/w,dtdy=sourceh*4096/height;
    if(x0<0)x0=0;if(y0<128)y0=128;
    if(x1>1280)x1=1280;if(y1>832)y1=832;
    if(x1<=x0||y1<=y0)return;
    s+=(x0-x)*dsdx/128;t+=(y0-y)*dtdy/128;
    hs_emit(h,0xe4000000|((HScoreU32)x1<<12)|y1,((HScoreU32)x0<<12)|y0);
    hs_emit(h,0xe1000000,((HScoreU32)(s&65535)<<16)|(t&65535));
    hs_emit(h,0xf1000000,((HScoreU32)dsdx<<16)|(dtdy&65535));
}
HEALING_SCORE_INLINE void hs_font(HScoreCursor*h,const unsigned char*ui,int c,
                                  int x,int y,int size){
    if(c<32||c>187||c==32)return;
    hs_combine(h,1);hs_load(h,ui+HEALING_UI_FONT+(c-32)*128,1);
    hs_quad(h,x,y,size,size,0,0,16,16);
}
HEALING_SCORE_INLINE int hs_title_char(int i){
    HScoreU32 word=i<4?0x53706965u:i<8?0x6c206d69u:i<12?0x72206e61u:0x63682100u;
    return(word>>((3-(i&3))*8))&255;
}
HEALING_SCORE_INLINE void hs_caption(HScoreCursor*h,const unsigned char*ui){
    int width=0;
    for(int i=0;i<15;i++)width+=ui[HEALING_UI_WIDTHS+hs_title_char(i)-32];
    int x=(1280-width)/2;
    for(int i=0;i<15;i++){
        int c=hs_title_char(i);
        hs_colors(h,0x000000e6,0x00000000);hs_font(h,ui,c,x+4,112*4+4,48);
        hs_colors(h,0xffffffff,0x00000000);hs_font(h,ui,c,x,112*4,48);
        x+=ui[HEALING_UI_WIDTHS+c-32];
    }
}
HEALING_SCORE_INLINE int hs_white(int pitch){
    int pc=pitch%12,d=pc<5?pc/2:(pc+1)/2;
    if(pc==1||pc==3||pc==6||pc==8||pc==10)d++;
    return(pitch/12)*7+d;
}
HEALING_SCORE_INLINE int hs_black(int pitch){int p=pitch%12;return p==1||p==3||p==6||p==8||p==10;}
HEALING_SCORE_INLINE int hs_y(int pitch,int hand){return hand?194-(hs_white(pitch)-25)*2:166-(hs_white(pitch)-37)*2;}
/* Exact native family: bits0..2 button; bits3..4 modifier(0none,1Z,2R,3stick-2).
 * Octave is carried by the unmodified absolute-pitch staff placement/clef.
 * Bb uses the equally exact C-left+Z fingering, so the score spells it flat.
 */
HEALING_SCORE_INLINE unsigned int hs_fingering(int pitch){
    int p=pitch;while(p<60)p+=12;while(p>75)p-=12;
    int button=p<=63?0:p<=66?1:p<=69?2:p<=72?3:4;
    int mod=p==60||p==67?3:p==61||p==64||p==68||p==70||p==73?1:p==63||p==66||p==72||p==75?2:0;
    return button|(mod<<3);
}
HEALING_SCORE_INLINE int hs_visible(const HealingScoreEvent*e,int left,int right){
    return(int)e->start_ms<=right&&(int)e->start_ms+(int)e->duration_ms>=left;
}
HEALING_SCORE_INLINE unsigned int healing_score_visible_count(const HealingScoreEvent*events,
                                                             unsigned int count,unsigned int elapsed_ms){
    int left=(int)elapsed_ms-HEALING_SCORE_PAST_MS,right=left+HEALING_SCORE_WINDOW_MS;
    unsigned int n=0;for(unsigned int i=0;i<count;i++)if(hs_visible(events+i,left,right))n++;
    return n;
}
HEALING_SCORE_INLINE int hs_phase(const HealingScoreEvent*e,int now){
    return(int)e->start_ms>now?0:(int)e->start_ms+(int)e->duration_ms>now?2:1;
}
/* Greedy interval coloring of each simultaneous chord, in staff-height order.
 * Every head is eight pixels high; separate columns are nine pixels apart.
 * The supplied score needs at most three columns (at most eight attacks per
 * onset). All columns remain centered on the exact shared time anchor.
 */
HEALING_SCORE_INLINE int hs_x(const HealingScoreEvent*events,unsigned int count,unsigned int i,int left){
    const HealingScoreEvent*e=events+i;
    unsigned int first=i,last=i+1;
    while(first&&events[first-1].start_ms==e->start_ms)first--;
    while(last<count&&events[last].start_ms==e->start_ms)last++;
    int lastY[8],columns=0,column=0,previousY=-1000,previousIndex=-1;
    for(unsigned int n=first;n<last;n++){
        int chosen=-1,y=1000;
        for(unsigned int j=first;j<last;j++){
            int jy=hs_y(events[j].pitch,events[j].hand!=0);
            if(jy<previousY||(jy==previousY&&(int)j<=previousIndex))continue;
            if(jy<y||(jy==y&&(int)j<chosen)){chosen=(int)j;y=jy;}
        }
        if(chosen<0)break;
        int c=0;while(c<columns&&y-lastY[c]<8)c++;
        /* More than eight simultaneous close notes are not in this score;
         * malformed input cannot write past the bounded scratch array.
         */
        if(c==columns&&columns<8)columns++;
        if(c<8)lastY[c]=y;
        if((unsigned int)chosen==i)column=c;
        previousY=y;previousIndex=chosen;
    }
    int x=66*4+((int)e->start_ms-left)*210*4/HEALING_SCORE_WINDOW_MS;
    if(x<66*4)x=66*4;
    return x+column*36-(columns-1)*18;
}
HEALING_SCORE_INLINE void hs_native_color(HScoreCursor*h,int button,int phase){
    if(!phase)hs_colors(h,0x96969696,0x0a0a0a00);
    else if(button==0)hs_colors(h,phase==2?0x64c8ffff:0x5096ffff,phase==2?0x3232ff00:0x0a0a0a00);
    else hs_colors(h,phase==2?0xffffb4ff:0xffff32ff,phase==2?0x6e6e3200:0x0a0a0a00);
}
HEALING_SCORE_INLINE void hs_line(HScoreCursor*h,int x,int y,int width){
    /* The original red-glowing staff pixels, never a replacement fill line. */
    hs_quad(h,x*4,(y-1)*4,width*4,8,40*32,29*32+16,88,4);
}
HEALING_SCORE_INLINE unsigned int healing_score_draw(
    void*play,const HealingScoreEvent*events,unsigned int count,unsigned int elapsed_ms,
    void*work,unsigned int capacity,const unsigned char*ui,unsigned int*headsRenderedOut){
    if(headsRenderedOut)*headsRenderedOut=0;
    if(!play||!work||!events||!ui||capacity<256)return 0;
    HScoreCursor h;h.begin=h.head=(HScoreGfx*)work;h.end=h.begin+capacity;
    h.prim=h.env=h.texture=0xffffffffu;h.combine=h.type=-1;h.overflow=0;
    int now=elapsed_ms==0xffffffffu?-1:(int)elapsed_ms,left=now-HEALING_SCORE_PAST_MS,right=left+HEALING_SCORE_WINDOW_MS;
    unsigned int first=0,last;
    while(first<count&&(int)events[first].start_ms+(int)events[first].duration_ms<left)first++;
    last=first;while(last<count&&(int)events[last].start_ms<=right)last++;
    hs_emit(&h,0xe7000000,0);hs_emit(&h,0xed000000,0x005003c0);
    hs_emit(&h,0xef002cf0,0x00504241); /* Native translucent ocarina render state. */
    hs_emit(&h,0xde000000,0x801c2300); /* Setup39 before texture rectangles. */
    hs_combine(&h,0);hs_colors(&h,0x000000b4,0x000000ff);
    hs_load(&h,ui+HEALING_UI_TEXTBOX,3);
    hs_quad(&h,26*4,108*4,272*4,100*4,0,0,128,64);
    hs_caption(&h,ui);
    hs_combine(&h,0);hs_colors(&h,0xff0000b4,0x000000ff);
    hs_load(&h,ui+HEALING_UI_STAFF,3);
    for(int j=0;j<5;j++){hs_line(&h,54,150+j*4,238);hs_line(&h,54,178+j*4,238);}
    /* Exact-pitch ledger lines use the same original native glowing pixels. */
    for(unsigned int i=first;i<last;i++){
        const HealingScoreEvent*e=events+i;if(!hs_visible(e,left,right))continue;
        int x=hs_x(events,count,i,left)/4,y=hs_y(e->pitch,e->hand!=0);
        int top=e->hand?178:150,bottom=e->hand?194:166;
        if(y<top)for(int line=top-4;line>=y-1;line-=4)hs_line(&h,x-5,line,10);
        if(y>bottom)for(int line=bottom+4;line<=y+1;line+=4)hs_line(&h,x-5,line,10);
    }
    hs_combine(&h,1);hs_colors(&h,0xff6400ff,0x00000000);
    hs_load(&h,ui+HEALING_UI_CLEF,2);hs_quad(&h,36*4,147*4,48,96,0,0,16,32);
    hs_load(&h,ui+HEALING_UI_BASS_CLEF,2);hs_quad(&h,36*4,170*4,48,96,0,0,16,32);
    unsigned int heads=0;
    /* Group by native button texture, then native grey/played/flashing state.
     * This keeps all simultaneous heads while avoiding a texture load pernote.
     */
    hs_combine(&h,0);
    for(int button=0;button<5;button++){
        hs_load(&h,ui+HEALING_UI_ICONS+button*256,0);
        for(int phase=0;phase<3;phase++){
            hs_native_color(&h,button,phase);
            for(unsigned int i=first;i<last;i++){
                const HealingScoreEvent*e=events+i;
                if(!hs_visible(e,left,right)||(int)(hs_fingering(e->pitch)&7)!=button||hs_phase(e,now)!=phase)continue;
                int x=hs_x(events,count,i,left),y=hs_y(e->pitch,e->hand!=0)*4;
                hs_quad(&h,x-16,y-16,32,32,0,0,16,16);heads++;
            }
        }
    }
    /* Original font accidentals and exact native R/Z/control-stick badges. */
    hs_combine(&h,1);
    for(int kind=0;kind<5;kind++){
        int glyph=kind==0?'b':kind==1?0xb5:kind==2?0xb4:kind==3?0xbb:0xb7;
        hs_load(&h,ui+HEALING_UI_FONT+(glyph-32)*128,1);
        for(int phase=0;phase<3;phase++){
            hs_colors(&h,phase==0?0x96969696:0xffffd4ff,0x0a0a0a00);
            for(unsigned int i=first;i<last;i++){
                const HealingScoreEvent*e=events+i;if(!hs_visible(e,left,right)||hs_phase(e,now)!=phase)continue;
                int mod=hs_fingering(e->pitch)>>3;
                if(kind==0?!hs_black(e->pitch):kind<3?mod!=kind:mod!=3)continue;
                int x=hs_x(events,count,i,left),y=hs_y(e->pitch,e->hand!=0)*4;
                if(!kind)hs_quad(&h,x-48,y-20,32,32,0,0,16,16);
                else hs_quad(&h,x+(kind==4?28:12),y+4,20,20,0,0,16,16);
            }
        }
    }
    hs_emit(&h,0xe7000000,0);hs_emit(&h,0xde000000,0x801c2300);hs_emit(&h,0xdf000000,0);
    if(h.overflow)return 0;
    unsigned char*gfx=*(unsigned char**)play;HScoreGfx**overlay=(HScoreGfx**)(gfx+0x2a0);
    (*overlay)->a=0xde000000;(*overlay)->b=(HScoreU32)work&0x1fffffffu;++*overlay;
    if(headsRenderedOut)*headsRenderedOut=heads;
    return(unsigned int)(h.head-h.begin);
}
