#include "SDAT.h"
#include "Player.h"
#include <iostream>
#include <fstream>
#include <iterator>
#include <vector>
#include <map>
int auditTrack=-1;std::ofstream eventFile;
void auditEvent(const char* type,double t,int ch,int tr,int key,int amp){if(eventFile.is_open())eventFile<<type<<","<<t<<","<<ch<<","<<tr<<","<<key<<","<<amp<<"\n";}
void u32(std::ofstream&f,uint32_t v){f.write((char*)&v,4);}void u16(std::ofstream&f,uint16_t v){f.write((char*)&v,2);}
uint32_t read32(std::ifstream&f){uint32_t n=0;f.read((char*)&n,4);return n;}
int main(int argc,char**argv){
 std::ifstream src(argv[1],std::ios::binary);std::vector<uint8_t>d((std::istreambuf_iterator<char>(src)),std::istreambuf_iterator<char>());PseudoFile pf;pf.data=&d;SDAT sdat(pf,10);SWAR mm;
 std::ifstream bank(argv[2],std::ios::binary);uint32_t waves=read32(bank);
 for(uint32_t i=0;i<waves;i++){SWAV &w=mm.swavs[i];w.waveType=1;w.loop=read32(bank);w.time=read32(bank);w.loopOffset=read32(bank);uint32_t end=read32(bank),n=read32(bank);w.nonLoopLength=end-w.loopOffset;w.data.resize(n);bank.read((char*)w.data.data(),n*2);w.dataptr=w.data.data();}
 uint32_t programs=read32(bank);
 for(uint32_t i=0;i<programs;i++){uint32_t program=read32(bank);auto old=sdat.sbnk->instruments[program];auto &ins=sdat.sbnk->instruments[program];ins.record=16;ins.ranges.clear();
  for(int key=0;key<128;key++){uint32_t wave=read32(bank),root=read32(bank);const SBNKInstrumentRange *source=&old.ranges[0];for(auto &r:old.ranges)if(key>=r.lowNote&&key<=r.highNote){source=&r;break;}auto r=*source;r.lowNote=r.highNote=key;r.record=1;r.swav=wave;r.swar=0;r.noteNumber=root;ins.ranges.push_back(r);}
 }
 if(!bank.good())return 2;sdat.sbnk->waveArc[0]=&mm;
 const int sr=22050,n=sr*(argc>4?atoi(argv[4]):112);std::vector<uint8_t>pcm(n*4);eventFile.open(std::string(argv[3])+"/events.csv");eventFile<<"event,seconds,channel,track,key,ampl\n";
 for(int tr=argc>5?atoi(argv[5]):-1;tr<=(argc>5?atoi(argv[5]):7);tr++){auditTrack=tr;Player p;p.sseqVol=Cnv_Scale(sdat.sseq->info.vol);p.sampleRate=sr;p.interpolation=INTERPOLATION_SINC;p.Setup(sdat.sseq.get());p.GenerateSamples(pcm,0,n);std::string fn=std::string(argv[3])+"/voice-"+std::to_string(tr)+".wav";std::ofstream f(fn,std::ios::binary);f.write("RIFF",4);u32(f,pcm.size()+36);f.write("WAVEfmt ",8);u32(f,16);u16(f,1);u16(f,2);u32(f,sr);u32(f,sr*4);u16(f,4);u16(f,16);f.write("data",4);u32(f,pcm.size());f.write((char*)pcm.data(),pcm.size());std::cerr<<fn<<"\n";}
}
