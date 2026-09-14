// Search for certified induced labelled motifs. Matching is not proof by itself;
// catalogue.py checks an explicit signed Gram transporter for every reported ID.
#include <array>
#include <cstdint>
#include <fstream>
#include <functional>
#include <iostream>
#include <iterator>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
bool read64(istream& f,uint64_t& x){int c=f.get();if(c==EOF)return false;x=uint8_t(c);for(int k=1;k<8;k++){c=f.get();if(c==EOF)throw runtime_error("truncated integer");x|=uint64_t(uint8_t(c))<<(8*k);}return true;}
int main(int argc,char**argv){
 if(argc!=2)return 2;string dir=argv[1];vector<vector<uint8_t>>tab(8);vector<unordered_map<uint64_t,uint8_t>>sparse(8);vector<vector<vector<int>>>subs(8);int edge[10][10],k=0;
 for(int i=0;i<10;i++)for(int j=i+1;j<10;j++)edge[i][j]=edge[j][i]=k++;
 for(int n:{4,5,6,7}){
  ifstream f(dir+"/lookup-"+to_string(n)+".bin",ios::binary);if(!f)throw runtime_error("missing lookup");
  if(n<=5){tab[n]=vector<uint8_t>(istreambuf_iterator<char>(f),{});size_t expected=1ULL<<(n*(n-1)/2);for(int i=0;i<n;i++)expected*=6;if(tab[n].size()!=expected)throw runtime_error("wrong lookup size");}
  else{uint64_t code;while(read64(f,code)){int v=f.get();if(v<1||v>6||sparse[n].count(code))throw runtime_error("invalid sparse lookup");sparse[n][code]=v;}}
  vector<int>p;function<void(int)>rec=[&](int st){if(int(p.size())==n){subs[n].push_back(p);return;}for(int j=st;j<10;j++){p.push_back(j);rec(j+1);p.pop_back();}};rec(0);
 }
 ifstream f(dir+"/input.bin",ios::binary);ofstream out(dir+"/matches.txt");if(!f||!out)throw runtime_error("missing input/output");
 uint64_t mask;size_t id=0,count=0;
 while(read64(f,mask)){
  if(mask>>45)throw runtime_error("wrong graph mask");array<int,10>L;for(auto &x:L){x=f.get();if(x<0||x>5)throw runtime_error("invalid label");}int rank=f.get();if(rank<6||rank>10)throw runtime_error("invalid rank");
  bool hit=false;
  for(int n:{4,5,6,7}){uint64_t fac=1ULL<<(n*(n-1)/2);for(auto &p:subs[n]){
    uint64_t lab=0,m=1,b=0;int bit=0;for(int a:p){lab+=m*L[a];m*=6;}
    for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){b|=((mask>>edge[p[i]][p[j]])&1)<<bit;bit++;}
    uint64_t key=lab*fac+b;int which=0;if(n<=5)which=tab[n].at(key);else{auto it=sparse[n].find(key);if(it!=sparse[n].end())which=it->second;}
    if(which){out<<id<<' '<<which-1;for(int a:p)out<<' '<<a;out<<'\n';count++;hit=true;break;}
   }if(hit)break;
  }id++;
 }
 if(id!=449216)throw runtime_error("wrong input coverage count");cout<<"cores "<<id<<" matches "<<count<<'\n';
}
