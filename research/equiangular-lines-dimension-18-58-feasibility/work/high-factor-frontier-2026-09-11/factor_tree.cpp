// Certified squarefree-real derivative tree. Integer arithmetic proves every
// exclusion. Long double proposes root brackets only; exact signs validate them.
#include <boost/multiprecision/cpp_int.hpp>
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <vector>
using boost::multiprecision::cpp_int;
using I=long long; using P=std::vector<I>;
static const I D=I(1)<<30;
struct IV{I a,b;};
int N; I tr,sq; std::ofstream out,defer; std::array<uint64_t,20> nodes{},reject{},uncertain{}; uint64_t leaves=0,fallbacks=0;
I choose(int n,int k){if(k<0||k>n)return 0;I x=1;for(int i=1;i<=k;i++)x=x*(n-i+1)/i;return x;}
int sign(const cpp_int&x){return x>0?1:(x<0?-1:0);}
cpp_int eval(const P&p,I a){cpp_int z=p[0],dp=1;for(size_t i=1;i<p.size();i++){dp*=D;z=z*a+p[i]*dp;}return z;}
long double evalf(const P&p,long double a){long double z=p[0];for(size_t i=1;i<p.size();i++)z=z*a+p[i];return z;}
I floorq(cpp_int a,const cpp_int&b){cpp_int q=a/b;if(a<0&&a%b!=0)--q;return q.convert_to<I>();}
std::pair<cpp_int,cpp_int> range(const P&p,IV iv){cpp_int lo=p[0],hi=p[0],dp=1;for(size_t i=1;i<p.size();i++){
 dp*=D;std::array<cpp_int,4> v{lo*iv.a,lo*iv.b,hi*iv.a,hi*iv.b};lo=*std::min_element(v.begin(),v.end())+p[i]*dp;hi=*std::max_element(v.begin(),v.end())+p[i]*dp;
 }return {lo,hi};}
P normalized(const P&a,int k){P u(k+1,0);for(size_t i=0;i<a.size();i++)u[i]=a[i]*choose(N-i,k-i);return u;}
using ZP=std::vector<cpp_int>;
cpp_int zgcd(cpp_int a,cpp_int b){if(a<0)a=-a;if(b<0)b=-b;while(b!=0){cpp_int r=a%b;a=b;b=r;}return a;}
void primitive(ZP &a){while(!a.empty()&&a.back()==0)a.pop_back();if(a.empty())return;cpp_int g=0;for(auto v:a)g=zgcd(g,v);if(a.back()<0)g=-g;for(auto &v:a)v/=g;}
bool repeated(const P&p){ZP a,b;for(auto it=p.rbegin();it!=p.rend();++it)a.push_back(*it);for(size_t i=1;i<a.size();i++)b.push_back(i*a[i]);primitive(a);primitive(b);
 while(!b.empty()){ZP r=a;while(r.size()>=b.size()){size_t shift=r.size()-b.size();cpp_int lc=r.back(),bc=b.back();for(auto &v:r)v*=bc;for(size_t i=0;i<b.size();i++)r[i+shift]-=lc*b[i];primitive(r);}a=b;b=r;}return a.size()>1;}
void emit(std::ofstream&f,const P&p){f<<'[';for(size_t i=0;i<p.size();i++){if(i)f<<',';f<<p[i];}f<<"]\n";}
IV isolate(const P&p,I a,I b){
 int sa=sign(eval(p,a)),sb=sign(eval(p,b));if(sa==0)return{a,a};if(sb==0)return{b,b};if(sa==sb)throw std::runtime_error("invalid bracket");
 long double lo=(long double)a/D,hi=(long double)b/D;
 for(int k=0;k<70;k++){auto mid=(lo+hi)/2;auto v=evalf(p,mid);if((v>0?1:(v<0?-1:0))==sa)lo=mid;else hi=mid;}
 I c=std::llround((lo+hi)*D/2);
 for(I r:{I(2),I(32),I(512),I(8192)}){I x=std::max(a,c-r),y=std::min(b,c+r);int sx=sign(eval(p,x)),sy=sign(eval(p,y));
   if(sx==0)return{x,x};if(sy==0)return{y,y};if(sx*sy<0)return{x,y};}
 // Integer bisection is an unconditional fallback, not a rejection.
 ++fallbacks;while(b-a>1){I c=a+(b-a)/2;int sc=sign(eval(p,c));if(sc==0)return{c,c};if(sc==sa)a=c;else b=c;}return{a,b};
}
void dfs(P &pre,const std::vector<IV>& roots){
 int j=pre.size()-1;nodes[j]++;
 if(j==N){emit(out,pre);leaves++;return;}
 int k=j+1;P U=normalized(pre,k);cpp_int den=1;for(int power=0;power<k;power++)den*=D;
 std::vector<std::pair<cpp_int,cpp_int>> bounds;I L=LLONG_MIN/2,R=LLONG_MAX/2;
 for(int i=0;i<j;i++) {auto z=range(U,roots[i]);bounds.push_back(z);int want=((k-(i+1))%2==0)?1:-1;
 if(want==1)L=std::max(L,-floorq(z.second,den));else R=std::min(R,floorq(-z.first,den));}
 for(I c=L;c<=R;c++){
  P cur=U;cur.back()=c; bool no=false,unknown=false;
  for(int i=0;i<j;i++){auto lo=bounds[i].first+c*den,hi=bounds[i].second+c*den;int want=((k-(i+1))%2==0)?1:-1;
    if((want==1&&hi<=0)||(want==-1&&lo>=0)){no=true;break;}
    if((want==1&&lo<=0)||(want==-1&&hi>=0))unknown=true;
  }
  if(no){reject[k]++;continue;}
  pre.push_back(c);
  if(unknown){if(repeated(cur)){reject[k]++;}else{uncertain[k]++;emit(defer,pre);}pre.pop_back();continue;}
  // A degree-N completion has square trace <=21, so its roots and all
  // derivative roots are strictly in (-5,5). Endpoint signs are necessary.
  if(sign(eval(cur,-5*D))!=(k%2?-1:1)||sign(eval(cur,5*D))!=1){reject[k]++;pre.pop_back();continue;}
  std::vector<IV> rr;
  for(int i=0;i<k;i++){I a=(i==0?-5*D:roots[i-1].b),b=(i==j?5*D:roots[i].a);rr.push_back(isolate(cur,a,b));}
  for(int i=1;i<k;i++)if(rr[i-1].b>=rr[i].a)throw std::runtime_error("overlapping root brackets");
  dfs(pre,rr);pre.pop_back();
 }
}
int main(int argc,char**argv){if(argc!=5)throw std::runtime_error("degree trace squaretrace basename");N=std::stoi(argv[1]);tr=std::stoll(argv[2]);sq=std::stoll(argv[3]);
 if(N<3||N>11||sq>21||(tr*tr-sq)%2)throw std::runtime_error("parameters");
 std::string base=argv[4];out.open(base+"-leaves.jsonl");defer.open(base+"-deferred.jsonl");
 P pre{1,-tr,(tr*tr-sq)/2};P q=normalized(pre,2);long double disc=(long double)q[1]*q[1]-4.L*q[0]*q[2];
 if(disc<=0)throw std::runtime_error("bad initial derivative");long double v1=(-q[1]-std::sqrt(disc))/(2*q[0]),v2=(-q[1]+std::sqrt(disc))/(2*q[0]);
 I mid=std::llround((v1+v2)/2*D);auto a=isolate(q,-5*D,mid),b=isolate(q,mid,5*D);std::vector<IV> rr{a,b};dfs(pre,rr);
 std::ofstream stat(base+"-tree.json");stat<<"{\"degree\":"<<N<<",\"trace\":"<<tr<<",\"square_trace\":"<<sq<<",\"leaves\":"<<leaves<<",\"bisection_fallbacks\":"<<fallbacks<<",\"nodes\":[";
 for(int i=0;i<=N;i++){if(i)stat<<',';stat<<nodes[i];}stat<<"],\"rejected\":[";for(int i=0;i<=N;i++){if(i)stat<<',';stat<<reject[i];}stat<<"],\"deferred\":[";for(int i=0;i<=N;i++){if(i)stat<<',';stat<<uncertain[i];}stat<<"]}\n";
 std::cout<<"finished "<<base<<" leaves "<<leaves<<"\n";
}
