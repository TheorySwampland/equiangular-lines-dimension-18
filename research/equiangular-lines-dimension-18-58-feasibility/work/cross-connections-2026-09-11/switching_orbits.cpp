// Complete normalized switching-permutation orbits at a fixed small order.
// No spectral candidate or deletion-deck input is used.
#include <bit>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <vector>
#include <string>
#include <algorithm>
int main(int argc,char**argv){
 if(argc!=3) {std::cerr<<"usage: switching_orbits ORDER PREFIX\n";return 2;}
 const int m=std::stoi(argv[1]); if(m<3||m>8) return 3;
 const int b=(m-1)*(m-2)/2; const uint32_t size=1u<<b;
 std::vector<std::pair<int,int>> e;for(int i=1;i<m;i++)for(int j=i+1;j<m;j++)e.push_back({i,j});
 auto bit=[&](int i,int j)->uint32_t{if(i==0||j==0||i==j)return 0;if(i>j)std::swap(i,j);for(int k=0;k<b;k++)if(e[k]==std::pair{i,j})return 1u<<k;throw std::runtime_error("edge");};
 std::vector<std::vector<uint32_t>> gen;
 for(int t=0;t<m-1;t++){std::vector<int> p(m);for(int i=0;i<m;i++)p[i]=i;std::swap(p[t],p[t+1]);std::vector<uint32_t> r;
  for(auto [i,j]:e)r.push_back(bit(p[i],p[j])^bit(p[0],p[i])^bit(p[0],p[j]));gen.push_back(r);}
 std::vector<int32_t> ids(size,-1);std::vector<uint32_t> reps,counts,q;q.reserve(size);
 for(uint32_t a=0;a<size;a++)if(ids[a]<0){int32_t id=reps.size();reps.push_back(a);q.clear();q.push_back(a);ids[a]=id;
  for(size_t z=0;z<q.size();z++){uint32_t x=q[z];for(const auto&r:gen){uint32_t y=0;for(int k=0;k<b;k++)y|=uint32_t(std::popcount(x&r[k])&1)<<k;if(ids[y]<0){ids[y]=id;q.push_back(y);}}}
  counts.push_back(q.size());}
 std::string base=argv[2];std::ofstream out(base+".json");out<<"{\"order\":"<<m<<",\"normalized_patterns\":"<<size<<",\"representatives\":[";
 for(size_t i=0;i<reps.size();i++){if(i)out<<',';out<<reps[i];}out<<"],\"orbit_sizes\":[";for(size_t i=0;i<counts.size();i++){if(i)out<<',';out<<counts[i];}out<<"]}\n";
 std::ofstream f(base+".i32",std::ios::binary);f.write(reinterpret_cast<const char*>(ids.data()),size*sizeof(int32_t));
 std::cout<<"order="<<m<<" classes="<<reps.size()<<" patterns="<<size<<"\n";
}
