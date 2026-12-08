#include <stddef.h>
extern void* eglGetDisplay(void*);
extern unsigned eglInitialize(void*,int*,int*);
extern unsigned eglBindAPI(unsigned);
extern unsigned eglChooseConfig(void*,const int*,void**,int,int*);
extern void* eglCreatePbufferSurface(void*,void*,const int*);
extern void* eglCreateContext(void*,void*,void*,const int*);
extern unsigned eglMakeCurrent(void*,void*,void*,void*);
extern void* eglGetProcAddress(const char*);
extern unsigned eglGetError(void);
extern void glReadPixels(int,int,int,int,unsigned,unsigned,void*);
extern void glBindFramebuffer(unsigned,unsigned);
extern void glPixelStorei(unsigned,int);
extern void glFinish(void);
extern const unsigned char* glGetString(unsigned);
static struct retro_hw_render_callback hardware;
static uintptr_t framebuffer(void){return 0;}
static retro_proc_address_t glproc(const char* name){return (retro_proc_address_t)eglGetProcAddress(name);}
static void start_graphics(void){
 typedef void*(*GetDisplay)(unsigned,void*,const int*);
 GetDisplay get_display=(GetDisplay)eglGetProcAddress("eglGetPlatformDisplayEXT");
 void* display=get_display(0x31dd,0,NULL);
 int major,minor,count;
 if(!eglInitialize(display,&major,&minor)){fprintf(stderr,"EGL init %x\n",eglGetError());exit(11);}
 eglBindAPI(0x30a2);
 int config_attrs[]={0x3033,1,0x3040,8,0x3024,8,0x3023,8,0x3022,8,0x3021,8,0x3025,24,0x3026,8,0x3038};
 void* config;
 if(!eglChooseConfig(display,config_attrs,&config,1,&count)||!count)exit(12);
 int surface_attrs[]={0x3057,1280,0x3056,960,0x3038};
 void* surface=eglCreatePbufferSurface(display,config,surface_attrs);
 int context_attrs[]={0x3098,3,0x30fb,3,0x30fd,2,0x3038};
 void* context=eglCreateContext(display,config,0,context_attrs);
 if(!surface||!context||!eglMakeCurrent(display,surface,surface,context)){fprintf(stderr,"EGL context %x\n",eglGetError());exit(13);}
 fprintf(stderr,"GL renderer %s, version %s\n",glGetString(0x1f01),glGetString(0x1f02));
}
static unsigned char rgba[1280*960*4];
