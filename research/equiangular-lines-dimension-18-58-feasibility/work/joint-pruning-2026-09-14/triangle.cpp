// Exact clique decision with same-pillar negative-triangle exclusions.
// Adapted coloring skeleton from pinned pillar-kernel/decision.cpp.
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <vector>
#include <stdexcept>
using namespace std;using Bits=vector<uint64_t>;
int n,w,target;vector<Bits> adj,neg;vector<int> grp,path,sol;bool cuts=true,found=false,stopped=false;
uint64_t nodes=0,limit=300000,removed=0;double secs=10;auto started=chrono::steady_clock::now();
bool any(const Bits&p){for(auto x:p)if(x)return true;return false;}
int first(const Bits&p){for(int i=0;i<w;i++)if(p[i])return 64*i+__builtin_ctzll(p[i]);return -1;}
void erase(Bits&p,int v){p[v/64]&=~(uint64_t(1)<<(v%64));}
Bits meet(const Bits&a,const Bits&b){Bits c(w);for(int i=0;i<w;i++)c[i]=a[i]&b[i];return c;}
void color(Bits p,vector<int>&vs,vector<int>&bd){int c=0;while(any(p)){c++;Bits q=p;while(any(q)){int v=first(q);vs.push_back(v);bd.push_back(c);erase(p,v);erase(q,v);for(int i=0;i<w;i++)q[i]&=~adj[v][i];}}}
void expand(Bits p){
 if(found||stopped)return;
 if(int(path.size())>=target){found=true;sol=path;return;}
 if(!any(p))return;
 if(nodes>=limit || (nodes%1024==0 && chrono::duration<double>(chrono::steady_clock::now()-started).count()>secs)){stopped=true;return;}
 nodes++;vector<int>vs,bd;color(p,vs,bd);
 for(int k=int(vs.size())-1;k>=0;k--){
  if(int(path.size())+bd[k]<target)return;
  int v=vs[k];Bits q=meet(p,adj[v]);
  if(cuts)for(int u:path)if((neg[v][u/64]>>(u%64))&1){
   for(int i=0;i<w;i++){uint64_t rem=q[i]&neg[u][i]&neg[v][i];removed+=__builtin_popcountll(rem);q[i]&=~rem;}
  }
  path.push_back(v);expand(q);path.pop_back();if(found||stopped)return;erase(p,v);
 }
}
int main(int argc,char**argv){
 if(argc<3)return 2;ifstream f(argv[1]);int e;if(!(f>>n>>e)||n<0||n>10000||e<0)throw runtime_error("header");
 target=stoi(argv[2]);if(target<1)throw runtime_error("target");if(argc>3)limit=stoull(argv[3]);if(argc>4)secs=stod(argv[4]);if(argc>5)cuts=stoi(argv[5]);w=(n+63)/64;
 grp.resize(n);for(auto&x:grp)if(!(f>>x))throw runtime_error("group");adj.assign(n,Bits(w));neg=adj;
 for(int k=0;k<e;k++){int i,j,s;if(!(f>>i>>j>>s)||i<0||j<0||i>=n||j>=n||i==j||abs(s)!=1)throw runtime_error("edge");adj[i][j/64]|=1ULL<<(j%64);adj[j][i/64]|=1ULL<<(i%64);
  if(s==-1&&grp[i]==grp[j]&&grp[i]>=0){neg[i][j/64]|=1ULL<<(j%64);neg[j][i/64]|=1ULL<<(i%64);}
 }
 Bits p(w,~uint64_t(0));if(n%64)p.back()=(uint64_t(1)<<(n%64))-1;expand(p);
 cout<<"{\"complete\":"<<(!stopped?"true":"false")<<",\"found_target\":"<<(found?"true":"false")<<",\"nodes\":"<<nodes<<",\"removed\":"<<removed<<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-started).count()<<",\"clique\":[";
 for(int i=0;i<int(sol.size());i++){if(i)cout<<",";cout<<sol[i];}cout<<"]}\n";
}
