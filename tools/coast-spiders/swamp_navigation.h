/* Offline floor-connected 40-unit grid. Shared data, no per-frame allocations. */
INLINE void swampMove(u8*a,u8*p,Models*i,int tick){
 u8*nav=(u8*)i+i->scripts[0];int n=AT(int,nav,0);if(n<1||n>255)return;u8*nodes=nav+4,*hops=nodes+n*6;u8*pl=AT(u8*,p,0x1ccc);
 float x=AT(float,a,0x24),y=AT(float,a,0x28),z=AT(float,a,0x2c),px=AT(float,pl,0x24),pz=AT(float,pl,0x2c);int here=0,target=0;float best=flt(9999999),pb=best;
 for(int j=0;j<n;j++){float dx=flt(AT(s16,nodes,j*6))-x,dz=flt(AT(s16,nodes,j*6+4))-z,d=dx*dx+dz*dz;if(d<best){best=d;here=j;}dx=flt(AT(s16,nodes,j*6))-px;dz=flt(AT(s16,nodes,j*6+4))-pz;d=dx*dx+dz*dz;if(d<pb){pb=d;target=j;}}
 float dx=px-x,dz=pz-z,d=dx*dx+dz*dz;int chasing=d<flt(600*600)&&absf(AT(float,pl,0x28)-y)<flt(55)&&pb<flt(85*85);
 if(!chasing){int goal=AT(int,a,0x1b8);if(goal<0||goal>=n||best<flt(200)&&goal==here){goal=(goal+n/2+7)%n;AT(int,a,0x1b8)=goal;}target=goal;}
 int next=AT(u8,hops,here*n+target);float tx=flt(AT(s16,nodes,next*6)),tz=flt(AT(s16,nodes,next*6+4));
 if(here==target&&chasing){tx=px;tz=pz;}
 dx=tx-x;dz=tz-z;d=dx*dx+dz*dz;float speed=tick%100<5?flt(0):flt(42)/flt(10);
 if(chasing&&here==target&&(px-x)*(px-x)+(pz-z)*(pz-z)<flt(52*52))speed=flt(0);
 if(d>flt(4)&&speed>flt(0)){float len=rootf(d);if(speed>len)speed=len;AT(float,a,0x24)=x+dx*speed/len;AT(float,a,0x2c)=z+dz*speed/len;s16 wanted=spiderYaw(dx,dz),old=AT(s16,a,0xbe),delta=wanted-old;if(delta>8192)delta=8192;if(delta<-8192)delta=-8192;AT(s16,a,0xbe)=old+delta;
 FN(void(*)(void*,void*,float,float,float,int),0x800b763c)(p,a,flt(25),flt(30),flt(55),5);
 if(AT(float,a,0x28)>y+flt(18)||AT(float,a,0x28)<y-flt(12)){AT(float,a,0x24)=x;AT(float,a,0x28)=y;AT(float,a,0x2c)=z;}
 }
 dx=AT(float,a,0x24)-x;dz=AT(float,a,0x2c)-z;AT(float,a,MOVE_SPEED)=rootf(dx*dx+dz*dz);
}
