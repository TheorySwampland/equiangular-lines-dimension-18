// Exact target-clique decision with optional 58/18 C12 spectral-energy cuts.
// Search skeleton adapted from ../pillar-kernel-2026-09-12/decision.cpp.
// Integer bounds only; a budget stop is OPEN, never an exclusion.
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <vector>
using namespace std;
using Bits=vector<uint64_t>;using Wide=__int128_t;
int n,w,target;vector<Bits> adj;vector<int> path,sol;vector<int64_t> wt,energy;
int64_t den,eden,base_w,base_e;bool cuts=true;
uint64_t nodes=0,limit=5000000,cut_one=0,cut_plane=0,cut_rank=0;
double secs=10;bool stopped=false,found=false;
auto begin_time=chrono::steady_clock::now();
bool any(const Bits&p){for(auto x:p)if(x)return true;return false;}
int first(const Bits&p){for(int k=0;k<w;k++)if(p[k])return k*64+__builtin_ctzll(p[k]);return -1;}
void erase(Bits&p,int v){p[v>>6]&=~(uint64_t(1)<<(v&63));}
Bits meet(const Bits&a,const Bits&b){Bits c(w);for(int i=0;i<w;i++)c[i]=a[i]&b[i];return c;}
void color(Bits p,vector<int>&vs,vector<int>&bd,vector<int64_t>&mw,vector<int64_t>&me){
 int c=0;while(any(p)){c++;Bits q=p;int64_t a=0,b=0;
  while(any(q)){int v=first(q);vs.push_back(v);bd.push_back(c);a=max(a,wt[v]);b=max(b,energy[v]);erase(p,v);erase(q,v);for(int i=0;i<w;i++)q[i]&=~adj[v][i];}
  mw.push_back(a);me.push_back(b);
 }
}
int64_t upper(vector<int64_t> a,int need){sort(a.begin(),a.end(),greater<int64_t>());int64_t s=0;for(int i=0;i<min(need,int(a.size()));i++)s+=a[i];return s;}
bool misses(int64_t a,int64_t b,int64_t c,int64_t lo,int64_t hi,int64_t D){
 auto val=[&](int64_t x){return Wide(a)*x*x+Wide(b)*x*D+Wide(c)*D*D;};
 return (Wide(2)*a*hi< -Wide(b)*D && val(hi)>0)||(Wide(2)*a*lo> -Wide(b)*D && val(lo)>0);
}
void expand(Bits p,int64_t sw,int64_t se,int zero){
 if(found||stopped)return;
 if(int(path.size())>=target){found=true;sol=path;return;}
 if(!any(p))return;nodes++;
 if((nodes&1023)==0&&(nodes>limit||chrono::duration<double>(chrono::steady_clock::now()-begin_time).count()>secs)){stopped=true;return;}
 vector<int>vs,bd;vector<int64_t>mw,me;color(p,vs,bd,mw,me);
 const int need=target-int(path.size());if(bd.empty()||bd.back()<need)return;
 if(cuts){
  const int k=19+zero;
  if(k>51){cut_rank++;return;}
  if(misses(432-7*k,-240*(58-k),1344*(58-k),sw,sw+upper(mw,need),den)){cut_one++;return;}
  if(misses(306,-19200,264960,se,se+upper(me,need),eden)){cut_plane++;return;}
 }
 for(int k=int(vs.size())-1;k>=0;k--){
  if(int(path.size())+bd[k]<target)return;
  int v=vs[k];path.push_back(v);expand(meet(p,adj[v]),sw+wt[v],se+energy[v],zero+(wt[v]==0));path.pop_back();
  if(found||stopped)return;erase(p,v);
 }
}
int main(int argc,char**argv){
 if(argc<3)return 2;ifstream f(argv[1]);int e;
 if(!(f>>n>>e)||n<0||n>10000||e<0)throw runtime_error("invalid header");
 target=stoi(argv[2]);if(target<1)throw runtime_error("invalid target");
 if(argc>3)secs=stod(argv[3]);if(argc>4)limit=stoull(argv[4]);if(argc>5)cuts=stoi(argv[5])!=0;
 if(cuts && target!=38)throw runtime_error("spectral cuts require the 58-line C12 pivot instance");
 w=(n+63)/64;adj.assign(n,Bits(w));
 for(int k=0;k<e;k++){int i,j;if(!(f>>i>>j)||i<0||j<0||i>=n||j>=n||i==j)throw runtime_error("invalid edge");adj[i][j/64]|=1ULL<<(j%64);adj[j][i/64]|=1ULL<<(i%64);}
 if(!(f>>den>>eden>>base_w>>base_e)||den<=0||eden<=0||den>100000000||eden>100000000||base_w<0||base_e<0)throw runtime_error("invalid energy header");
 wt.resize(n);energy.resize(n);
 for(int i=0;i<n;i++)if(!(f>>wt[i]>>energy[i])||wt[i]<0||wt[i]>5*den||energy[i]<0||energy[i]>5*eden)throw runtime_error("invalid weight");
 Bits p(w,~uint64_t(0));if(n%64)p.back()=(uint64_t(1)<<(n%64))-1;
 expand(p,base_w,base_e,0);
 cout<<"{\"complete\":"<<(!stopped?"true":"false")<<",\"found_target\":"<<(found?"true":"false")<<",\"target\":"<<target<<",\"nodes\":"<<nodes<<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-begin_time).count()<<",\"cut_one\":"<<cut_one<<",\"cut_plane\":"<<cut_plane<<",\"cut_rank\":"<<cut_rank<<",\"clique\":[";
 for(size_t i=0;i<sol.size();i++){if(i)cout<<",";cout<<sol[i];}cout<<"]}\n";
}
