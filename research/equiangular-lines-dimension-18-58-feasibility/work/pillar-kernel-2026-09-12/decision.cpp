#include <algorithm>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <vector>
#include <stdexcept>
using namespace std;
using Bits=vector<uint64_t>;
int n,w,target;vector<Bits> adj;vector<int> path,sol;uint64_t nodes=0,limit=50000000;double secs=30;bool stopped=false,found=false;auto begin_time=chrono::steady_clock::now();
bool any(const Bits&p){for(auto x:p)if(x)return true;return false;}
int first(const Bits&p){for(int k=0;k<w;k++)if(p[k])return k*64+__builtin_ctzll(p[k]);return -1;}
void erase(Bits&p,int v){p[v>>6]&=~(uint64_t(1)<<(v&63));}
Bits meet(const Bits&a,const Bits&b){Bits c(w);for(int i=0;i<w;i++)c[i]=a[i]&b[i];return c;}
void color(Bits p,vector<int>&vs,vector<int>&bd){int c=0;while(any(p)){c++;Bits q=p;while(any(q)){int v=first(q);vs.push_back(v);bd.push_back(c);erase(p,v);erase(q,v);for(int i=0;i<w;i++)q[i]&=~adj[v][i];}}}
void expand(Bits p){
 if(found||stopped)return;if(int(path.size())>=target){found=true;sol=path;return;}
 if(!any(p))return;nodes++;
 if((nodes&1023)==0 && (nodes>limit||chrono::duration<double>(chrono::steady_clock::now()-begin_time).count()>secs)){stopped=true;return;}
 vector<int>vs,bd;color(p,vs,bd);
 for(int k=int(vs.size())-1;k>=0;k--){
  // Decision-only bound: no fictitious clique of size target-1 is claimed.
  if(int(path.size())+bd[k]<target)return;
  int v=vs[k];path.push_back(v);expand(meet(p,adj[v]));path.pop_back();if(found||stopped)return;erase(p,v);
 }
}
int main(int argc,char**argv){
 if(argc<3)return 2;ifstream f(argv[1]);int e;f>>n>>e;target=stoi(argv[2]);if(argc>3)secs=stod(argv[3]);if(argc>4)limit=stoull(argv[4]);w=(n+63)/64;adj.assign(n,Bits(w));
 for(int k=0;k<e;k++){int i,j;f>>i>>j;if(i<0||j<0||i>=n||j>=n||i==j)throw runtime_error("invalid edge");adj[i][j/64]|=1ULL<<(j%64);adj[j][i/64]|=1ULL<<(i%64);}
 Bits p(w,~uint64_t(0));if(n%64)p.back()=(uint64_t(1)<<(n%64))-1;expand(p);
 cout<<"{\"complete\":"<<(!stopped?"true":"false")<<",\"found_target\":"<<(found?"true":"false")<<",\"target\":"<<target<<",\"nodes\":"<<nodes<<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-begin_time).count()<<",\"clique\":[";for(size_t i=0;i<sol.size();i++){if(i)cout<<",";cout<<sol[i];}cout<<"]}\n";
}
