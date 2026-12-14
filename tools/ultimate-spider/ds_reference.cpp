#include "SDAT.h"
#include "Player.h"
#include <iostream>
#include <fstream>
#include <iterator>
#include <vector>
int auditTrack=-1;std::ofstream eventFile;
void auditEvent(const char* type,double t,int ch,int tr,int key,int amp){if(eventFile.is_open())eventFile<<type<<","<<t<<","<<ch<<","<<tr<<","<<key<<","<<amp<<"\n";}
void u32(std::ofstream&f,uint32_t v){f.write((char*)&v,4);}void u16(std::ofstream&f,uint16_t v){f.write((char*)&v,2);}
int main(int argc,char**argv){std::ifstream src(argv[1],std::ios::binary);std::vector<uint8_t>d((std::istreambuf_iterator<char>(src)),std::istreambuf_iterator<char>());PseudoFile pf;pf.data=&d;SDAT sdat(pf,atoi(argv[2]));const int sr=22050,n=sr*56;std::vector<uint8_t>pcm(n*4);eventFile.open(std::string(argv[3])+"/events.csv");eventFile<<"event,seconds,channel,track,key,ampl\n";
for(int tr=-1;tr<8;tr++){auditTrack=tr;Player p;p.sseqVol=Cnv_Scale(sdat.sseq->info.vol);p.sampleRate=sr;p.interpolation=INTERPOLATION_SINC;p.Setup(sdat.sseq.get());p.GenerateSamples(pcm,0,n);std::string fn=std::string(argv[3])+"/voice-"+std::to_string(tr)+".wav";std::ofstream f(fn,std::ios::binary);f.write("RIFF",4);u32(f,pcm.size()+36);f.write("WAVEfmt ",8);u32(f,16);u16(f,1);u16(f,2);u32(f,sr);u32(f,sr*4);u16(f,4);u16(f,16);f.write("data",4);u32(f,pcm.size());f.write((char*)pcm.data(),pcm.size());std::cerr<<fn<<"\n";}}
