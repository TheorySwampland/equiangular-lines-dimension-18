// Independent finite audit: Hermite/Newton PSD instead of derivative-root
// isolation. Integer long division instead of the generator's pseudo-GCD.
#include <boost/multiprecision/cpp_int.hpp>
#include <iostream>
#include <fstream>
#include <sstream>
#include <vector>
#include <string>
#include <stdexcept>
#include <cstdint>
using Z=boost::multiprecision::cpp_int;using P=std::vector<Z>;using M=std::vector<P>;
P moments(const P&a){int n=a.size()-1;P s(2*n+1);s[0]=n;for(int k=1;k<=2*n;k++){if(k<=n)s[k]=-k*a[k];for(int i=1;i<=n&&i<k;i++)s[k]-=a[i]*s[k-i];}return s;}
bool divisible(const P&a,const P&b){if(b.size()>a.size())return false;P r=a;for(int i=0;i<=int(a.size()-b.size());i++){Z c=r[i];for(size_t j=0;j<b.size();j++)r[i+j]-=c*b[j];}for(auto x:r)if(x!=0)return false;return true;}
int psd_rank(M a){int r=0;Z prev=1;for(size_t k=0;k<a.size();k++){
 Z pivot=a[k][k];if(pivot<0)return -1;if(pivot==0){for(size_t j=k+1;j<a.size();j++)if(a[k][j]!=0)return -1;continue;}r++;
 for(size_t i=k+1;i<a.size();i++)for(size_t j=i;j<a.size();j++){
  Z v=pivot*a[i][j]-a[i][k]*a[k][j];if(v%prev!=0)throw std::runtime_error("nonexact audit Bareiss");a[j][i]=a[i][j]=v/prev;
 }prev=pivot;
 }return r;}
int main(int argc,char**argv){try{
 if(argc!=3)throw std::runtime_error("coprime-factors input-polynomials");std::vector<P> factors;std::string line;std::ifstream fs(argv[1]),inp(argv[2]);
 while(std::getline(fs,line)){std::istringstream in(line);Z x;P a;while(in>>x)a.push_back(x);if(!a.empty())factors.push_back(a);}
 uint64_t count=0,nontrivial=0,repeated=0;while(std::getline(inp,line)){
  std::istringstream in(line);int n,t,q;Z v;if(!(in>>n>>t>>q))throw std::runtime_error("header");P a;while(in>>v)a.push_back(v);
  if(!in.eof()||n<0||a.size()!=size_t(n+1)||a[0]!=1)throw std::runtime_error("polynomial format");
  auto s=moments(a);if((n==0&&(t!=0||q!=0))||(n>0&&(s[1]!=t||s[2]!=q)))throw std::runtime_error("trace");
  for(const auto& f:factors)if(divisible(a,f))throw std::runtime_error("forbidden factor");
  if(n){M H(n,P(n));for(int i=0;i<n;i++)for(int j=0;j<n;j++)H[i][j]=s[i+j];int r=psd_rank(H);if(r<0)throw std::runtime_error("Hermite not PSD");if(r<n)repeated++;nontrivial++;}
  count++;
 }
 if(!inp.eof())throw std::runtime_error("input read");std::cout<<"{\"checked\":"<<count<<",\"nonconstant\":"<<nontrivial<<",\"with_repeated_roots\":"<<repeated<<",\"passed\":true}\n";return 0;
 }catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 2;}}
