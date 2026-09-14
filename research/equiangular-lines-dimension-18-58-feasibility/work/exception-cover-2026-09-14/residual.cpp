// Exact exception-coprime residual cover; derived from the frozen general engine.
// Optional resultant cuts are sound ONLY with the validated exception library.
// The normalization / dyadic-bracket algorithm adapts factor_tree.cpp at
// Git blob 1a0bca8f2d63427df3909594a7b3f29837dd69cb. That factor-only
// implementation rejects repeated roots; this implementation handles them.
// Floating arithmetic proposes brackets; only integer certificates decide.
#include <boost/multiprecision/cpp_int.hpp>
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <limits>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>
#include <set>
#include <map>
#include <cstdlib>
using boost::multiprecision::cpp_int;
using Z=cpp_int; using I=int64_t; using P=std::vector<I>; using ZP=std::vector<Z>;
constexpr I DEN=I(1)<<30;
struct IV { I a,b; };
I root_num=5,root_den=1,root_endpoint=5*DEN;
std::set<P> requested_cuts,emitted_cuts;
bool use_newton=true;
bool canonical_reflection=false;
int reflection_sign(const P& a){for(size_t i=1;i<a.size();i+=2)if(a[i])return a[i]>0?1:-1;return 0;}
std::vector<ZP> forbidden;
bool have_grid=false;
std::map<I,std::map<I,std::set<I>>> value_grid;
uint64_t grid_coefficients_removed=0,grid_calls=0;
struct EnergyTest{P square;int mode;};
std::vector<EnergyTest> energy_tests;
uint64_t coprime_rejections=0,energy_rejections=0,energy_coefficients_removed=0;
int N; I trace,square_trace; uint64_t budget,steps=0,nodes=0,leaves=0,forced=0,rejects=0,deferred=0,pending=0,gcd_calls=0,sturm_calls=0,bisections=0;
double seconds_limit; bool stopped=false; std::ofstream fout,fpend;
std::array<uint64_t,19> bydepth{};
auto started=std::chrono::steady_clock::now();
double elapsed(){return std::chrono::duration<double>(std::chrono::steady_clock::now()-started).count();}
I checked(const Z& x){if(x<std::numeric_limits<I>::min()||x>std::numeric_limits<I>::max())throw std::overflow_error("int64 coefficient guard");return x.convert_to<I>();}
I choose(int n,int k){if(k<0||k>n)return 0;I a=1;for(int i=1;i<=k;i++)a=a*(n-i+1)/i;return a;}
int sign(const Z& x){return x==0?0:(x>0?1:-1);}
Z zgcd(Z a,Z b){if(a<0)a=-a;if(b<0)b=-b;while(b!=0){Z c=a%b;a=b;b=c;}return a;}
void trim(ZP& a){while(!a.empty()&&a.back()==0)a.pop_back();}
void primitive(ZP& a,bool positive=true){trim(a);if(a.empty())return;Z g=0;for(const Z& x:a)g=zgcd(g,x);if(positive&&a.back()<0)g=-g;for(Z& x:a)x/=g;}
ZP zp(const P& a){return ZP(a.rbegin(),a.rend());}
ZP derivative(const ZP& a){ZP b;for(size_t i=1;i<a.size();i++)b.push_back(i*a[i]);return b;}
// For Sturm, positive=false retains the remainder's sign. Each step scales
// the rational remainder by a POSITIVE number, including when lc(b)<0.
ZP prem(ZP a,const ZP& b,bool positive=true){
 if(b.empty())throw std::runtime_error("zero divisor");
 while(a.size()>=b.size()&&!a.empty()){
  size_t shift=a.size()-b.size();Z lc=a.back(),bc=b.back();int s=sign(bc);if(s<0)bc=-bc;
  for(Z& x:a)x*=bc;
  for(size_t j=0;j<b.size();j++)a[shift+j]-=s*lc*b[j];
  primitive(a,positive);
 }
 return a;
}
ZP pgcd(ZP a,ZP b){primitive(a);primitive(b);while(!b.empty()){ZP r=prem(a,b);a=std::move(b);b=std::move(r);}primitive(a);return a;}
bool contains_forbidden(const ZP& a){
 for(const auto& f:forbidden)if(a.size()>=f.size()&&prem(a,f).empty())return true;
 return false;
}
// Exact quotient over Q, returned primitive with positive leading coefficient.
ZP pquot(ZP a,ZP b){
 primitive(a);primitive(b);if(b.empty()||a.size()<b.size())throw std::runtime_error("bad exact division");
 ZP q(a.size()-b.size()+1);Z bc=b.back();
 while(a.size()>=b.size()&&!a.empty()){
  size_t shift=a.size()-b.size();Z lc=a.back();
  for(Z& x:q)x*=bc;
  for(Z& x:a)x*=bc;
  q[shift]+=lc;
  for(size_t j=0;j<b.size();j++)a[shift+j]-=lc*b[j];
  trim(a);
 }
 if(!a.empty())throw std::runtime_error("nonexact division");
 primitive(q);return q;
}
ZP pmul(const ZP& a,const ZP& b){if(a.empty()||b.empty())return{};ZP c(a.size()+b.size()-1);for(size_t i=0;i<a.size();i++)for(size_t j=0;j<b.size();j++)c[i+j]+=a[i]*b[j];trim(c);return c;}
Z eval_integer(const ZP& a,I x){Z y=0;for(auto it=a.rbegin();it!=a.rend();++it)y=y*x+*it;return y;}
Z eval_rational(const ZP& a,I num,I den){Z y=a.back(),power=1;for(int i=int(a.size())-2;i>=0;i--){power*=den;y=y*num+a[i]*power;}return y;}
int variations(const std::vector<ZP>& seq,I x,I den=1){int last=0,v=0;for(const auto& a:seq){int s=sign(eval_rational(a,x,den));if(s){v+=(last&&s!=last);last=s;}}return v;}
bool all_real(const ZP& original){
 ++sturm_calls;ZP a=original;primitive(a);if(a.empty())return false;if(a.size()==1)return true;
 ZP g=pgcd(a,derivative(a));if(g.size()>1)a=pquot(a,g);
 // Every valid full polynomial, and every derivative of it, lies in (-5,5).
 if(eval_rational(a,-root_num,root_den)==0||eval_rational(a,root_num,root_den)==0)return false;
 std::vector<ZP> st{a,derivative(a)};primitive(st.back(),false);
 while(!st.back().empty()){
  ZP r=prem(st[st.size()-2],st.back(),false);
  for(Z& x:r)x=-x;
  primitive(r,false);if(r.empty())break;st.push_back(std::move(r));
 }
 return variations(st,-root_num,root_den)-variations(st,root_num,root_den)==int(a.size())-1;
}
Z eval(const P& a,I x){Z y=a[0],d=1;for(size_t j=1;j<a.size();j++){d*=DEN;y=y*x+a[j]*d;}return y;}
I floorq(const Z& a,const Z& b){Z q=a/b;if(a<0&&a%b!=0)--q;return checked(q);}
std::pair<Z,Z> range(const P& a,IV iv){Z lo=a[0],hi=a[0],d=1;for(size_t j=1;j<a.size();j++){
 d*=DEN;std::array<Z,4> v{lo*iv.a,lo*iv.b,hi*iv.a,hi*iv.b};
 lo=*std::min_element(v.begin(),v.end())+a[j]*d;hi=*std::max_element(v.begin(),v.end())+a[j]*d;
 }return{lo,hi};}
P normalized(const P& pre,int k){P a(k+1);for(size_t j=0;j<pre.size();j++)a[j]=checked(Z(pre[j])*choose(N-j,k-j));return a;}
IV isolate(const P& a,I lo,I hi){
 int sl=sign(eval(a,lo)),sh=sign(eval(a,hi));if(!sl)return{lo,lo};if(!sh)return{hi,hi};
 if(sl==sh)throw std::runtime_error("uncertified root bracket");
 long double l=(long double)lo/DEN,h=(long double)hi/DEN,x=(l+h)/2;
 for(int j=0;j<24;j++){
  long double v=a[0],dv=0;
  for(size_t t=1;t<a.size();t++){dv=dv*x+v;v=v*x+a[t];}
  if((v>0?1:(v<0?-1:0))==sl)l=x;else h=x;
  long double next=dv!=0?x-v/dv:(l+h)/2;
  if(std::isfinite(next)&&std::abs(next-x)<1e-13L){x=next;break;}
  if(!std::isfinite(next)||next<=l||next>=h)next=(l+h)/2;
  x=next;
 }
 I c=std::llround(x*DEN);
 for(I r:{I(2),I(32),I(512),I(8192)}){
  I a0=std::max(lo,c-r),b0=std::min(hi,c+r);if(a0>b0)continue;
  int sa=sign(eval(a,a0)),sb=sign(eval(a,b0));if(!sa)return{a0,a0};if(!sb)return{b0,b0};if(sa*sb<0)return{a0,b0};
 }
 ++bisections;
 while(hi-lo>1){I m=lo+(hi-lo)/2;int sm=sign(eval(a,m));if(!sm)return{m,m};if(sm==sl)lo=m;else hi=m;}
 return{lo,hi};
}
void emit_array(std::ostream& f,const P& a){f<<'[';for(size_t j=0;j<a.size();j++){if(j)f<<',';f<<a[j];}f<<']';}
void emit_open(const P& p,const char* reason);
void emit_leaf(const P& a,bool force){
 if(canonical_reflection&&reflection_sign(a)>0)return;
 if(contains_forbidden(zp(a))){++coprime_rejections;return;}
 for(size_t j=3;j<=a.size();j++){P p(a.begin(),a.begin()+j);if(requested_cuts.count(p)){if(emitted_cuts.insert(p).second)emit_open(p,"prescribed_cut");return;}}
emit_array(fout,a);fout<<'\n';++leaves;if(force)++forced;}
void emit_open(const P& p,const char* reason){fpend<<"{\"prefix\":";emit_array(fpend,p);fpend<<",\"reason\":\""<<reason<<"\"}\n";if(std::string(reason)=="budget")++pending;else ++deferred;}
// Rolle: multiplicity m>=2 in the normalized j-th derivative forces
// multiplicity N-j+m in a full real-rooted completion. Its remaining quotient
// is uniquely determined by the known prefix; every candidate is checked.
bool force_repeated(const P& pre,const P& cur){
 ++gcd_calls;ZP f=zp(cur);primitive(f);ZP c=pgcd(f,derivative(f));if(c.size()<=1)return false;
 if(contains_forbidden(c)){++coprime_rejections;return true;}
 const int j=int(pre.size())-1;ZP w=pquot(f,c),Dpoly{1};int m=1;
 while(w.size()>1){
  ZP y=pgcd(w,c),r=pquot(w,y);
  if(m>=2&&r.size()>1){
   if(r.back()!=1){++rejects;return true;}
   int power=N-j+m;
   if(int(Dpoly.size()-1)+int(r.size()-1)*power>N){++rejects;return true;}
   for(int z=0;z<power;z++)Dpoly=pmul(Dpoly,r);
  }
  w=y;c=pquot(c,y);++m;
 }
 if(Dpoly.size()==1)throw std::runtime_error("missing repeated factor");
 int k=N-int(Dpoly.size())+1;if(k<0||k>j-2)throw std::runtime_error("bad forced quotient degree");
 ZP qdesc(k+1);qdesc[0]=1;
 for(int t=1;t<=k;t++){
  Z v=pre[t];for(int u=1;u<=std::min(t,int(Dpoly.size())-1);u++)v-=Dpoly[Dpoly.size()-1-u]*qdesc[t-u];qdesc[t]=v;
 }
 ZP quotient(qdesc.rbegin(),qdesc.rend()),poly=pmul(Dpoly,quotient);P candidate;
 for(auto it=poly.rbegin();it!=poly.rend();++it)candidate.push_back(checked(*it));
 if(candidate.size()!=size_t(N+1)||!std::equal(pre.begin(),pre.end(),candidate.begin())||!all_real(poly)){++rejects;return true;}
 emit_leaf(candidate,true);return true;
}
void uncertain(const P& p,const P& cur){
 if(force_repeated(p,cur))return;
 if(!all_real(zp(cur))){++rejects;return;}
 if(p.size()==size_t(N+1))emit_leaf(p,false);else emit_open(p,"exact_isolation");
}
bool limited(){if(stopped)return true;if(steps>=budget||elapsed()>=seconds_limit){stopped=true;return true;}return false;}
// Exact Newton-prefix bounds and singular-Hankel completion.
// Requires the checked arithmetic and polynomial routines of the frozen engine.
#include <boost/rational.hpp>
using RZ=boost::rational<Z>;
using MatrixZ=std::vector<std::vector<Z>>;
uint64_t moment_calls=0,moment_reject_H=0,moment_reject_upper=0,moment_reject_lower=0,moment_flat=0,moment_forced_leaves=0,moment_coefficients_removed=0;
std::vector<Z> newton_sums(const P& prefix){
 int d=int(prefix.size())-1;std::vector<Z> p(d+1);p[0]=N;
 for(int k=1;k<=d;k++){p[k]=-Z(k)*prefix[k];for(int i=1;i<k;i++)p[k]-=Z(prefix[i])*p[k-i];}
 return p;
}
bool energy_prefix_reject(const P& pre){
 if(energy_tests.empty())return false;
 auto s=newton_sums(pre);
 for(const auto& test:energy_tests){
  int d=test.square.size()-1;if(d>=int(s.size()))continue;
  Z E=0;for(int i=0;i<=d;i++)E+=Z(test.square[i])*s[d-i];
  Z lower=test.mode==2?(7*N/4+1):(test.mode==1?(16*N/11+1):N);
  if(E<lower){++energy_rejections;return true;}
 }
 return false;
}
bool energy_bounds(const P& pre,I& L,I& R){
 int k=pre.size();if(k%2||energy_tests.empty())return true;
 P p=pre;p.push_back(0);auto s=newton_sums(p);
 for(const auto& test:energy_tests){
  int d=test.square.size()-1;if(d!=k)continue;
  Z E=0;for(int i=0;i<=d;i++)E+=Z(test.square[i])*s[d-i];
  Z lower=test.mode==2?(7*N/4+1):(test.mode==1?(16*N/11+1):N);
  I old=R;R=std::min(R,floorq(E-lower,Z(k)));energy_coefficients_removed+=old-R;
  if(L>R){++energy_rejections;return false;}
 }
 return true;
}
// Only the final diagonal contains the variable: constant+slope*c.
// All pivots before it are constant. A zero pivot with a nonzero row rules
// out PSD for EVERY c. A zero row is retained rather than divided by zero.
bool affine_psd_bound(MatrixZ a,Z slope,I& L,I& R){
 int n=a.size();Z prev=1;
 for(int k=0;k<n-1;k++){
  Z pivot=a[k][k];if(pivot<0)return false;
  if(pivot==0){for(int j=k+1;j<n;j++)if(a[k][j]!=0)return false;continue;}
  for(int i=k+1;i<n;i++)for(int j=i;j<n;j++){
   Z num=pivot*a[i][j]-a[i][k]*a[k][j];
   if(num%prev!=0)throw std::runtime_error("nonexact affine Bareiss division");
   a[j][i]=a[i][j]=num/prev;
  }
  Z num=pivot*slope;if(num%prev!=0)throw std::runtime_error("nonexact affine slope");
  slope=num/prev;prev=pivot;
 }
 Z constant=a.back().back();
 if(slope>0)L=std::max(L,-floorq(constant,slope));
 else if(slope<0)R=std::min(R,floorq(constant,-slope));
 else if(constant<0)return false;
 return L<=R;
}
bool newton_bounds(const P& prefix,I& L,I& R){
 ++moment_calls;int k=prefix.size();P zero=prefix;zero.push_back(0);auto p=newton_sums(zero);
 if(k%2==0){
  int m=k/2;MatrixZ H(m+1,std::vector<Z>(m+1));
  for(int i=0;i<=m;i++)for(int j=0;j<=m;j++)H[i][j]=p[i+j];
  if(!affine_psd_bound(H,-k,L,R)){++moment_reject_H;return false;}
 }else{
  int m=(k-1)/2;MatrixZ U(m+1,std::vector<Z>(m+1)),D=U;
  for(int i=0;i<=m;i++)for(int j=0;j<=m;j++){
   U[i][j]=root_num*p[i+j]-root_den*p[i+j+1];D[i][j]=root_num*p[i+j]+root_den*p[i+j+1];
  }
  if(!affine_psd_bound(U,Z(k)*root_den,L,R)){++moment_reject_upper;return false;}
  if(!affine_psd_bound(D,-Z(k)*root_den,L,R)){++moment_reject_lower;return false;}
 }
 return true;
}
// 0 positive definite; 1 PSD singular; -1 not PSD.
int psd_status(MatrixZ a){
 int n=a.size();Z prev=1;bool singular=false;
 for(int k=0;k<n;k++){
  Z pivot=a[k][k];if(pivot<0)return -1;
  if(pivot==0){for(int j=k+1;j<n;j++)if(a[k][j]!=0)return -1;singular=true;continue;}
  for(int i=k+1;i<n;i++)for(int j=i;j<n;j++){
   Z num=pivot*a[i][j]-a[i][k]*a[k][j];
   if(num%prev!=0)throw std::runtime_error("nonexact constant Bareiss division");
   a[j][i]=a[i][j]=num/prev;
  }
  prev=pivot;
 }
 return singular?1:0;
}
// For a true Newton matrix, a null polynomial q satisfies sum q(r_i)^2=0.
// Thus q annihilates every root; its recurrence determines all remaining
// power sums, including multiplicities, and hence the unique possible P.
bool flat_complete(const P& pre,const MatrixZ& H){
 ++moment_flat;int n=H.size();std::vector<std::vector<RZ>> a(n,std::vector<RZ>(n));
 for(int i=0;i<n;i++)for(int j=0;j<n;j++)a[i][j]=RZ(H[i][j]);
 int rank=-1;
 for(int k=0;k<n;k++){
  if(a[k][k]==RZ(0)){rank=k;break;}
  if(a[k][k]<RZ(0))throw std::runtime_error("invalid PSD input to flat completion");
  for(int i=k+1;i<n;i++)for(int j=i;j<n;j++)a[j][i]=a[i][j]=a[i][j]-a[i][k]*a[k][j]/a[k][k];
 }
 if(rank<1)throw std::runtime_error("missing Hankel kernel");
 std::vector<RZ> q(rank+1);q[rank]=RZ(1);
 for(int i=rank-1;i>=0;i--){RZ b(0);for(int j=i+1;j<=rank;j++)b+=a[i][j]*q[j];q[i]=-b/a[i][i];}
 auto sums=newton_sums(pre);std::vector<RZ> p;for(auto x:sums)p.emplace_back(x);
 for(int k=rank;k<=N;k++){
  RZ b(0);for(int i=0;i<rank;i++)b-=q[i]*p[k-rank+i];
  if(k<int(p.size())){if(p[k]!=b){++rejects;return true;}}
  else p.push_back(b);
  if(b.denominator()!=1){++rejects;return true;}
 }
 P candidate{1};
 for(int k=1;k<=N;k++){
  RZ b=p[k];for(int i=1;i<k;i++)b+=RZ(candidate[i])*p[k-i];b/=RZ(-k);
  if(b.denominator()!=1){++rejects;return true;}
  candidate.push_back(checked(b.numerator()));
 }
 if(!std::equal(pre.begin(),pre.end(),candidate.begin())||!all_real(zp(candidate))){++rejects;return true;}
 emit_leaf(candidate,true);++moment_forced_leaves;return true;
}
bool handle_hankel(const P& pre,bool imported=false){
 int d=int(pre.size())-1;if(d<2||(!imported&&d%2))return false;
 auto p=newton_sums(pre);int m=d/2;MatrixZ H(m+1,std::vector<Z>(m+1));
 for(int i=0;i<=m;i++)for(int j=0;j<=m;j++)H[i][j]=p[i+j];
 int status=psd_status(H);
 if(status<0){++moment_reject_H;++rejects;return true;}
 if(status==1)return flat_complete(pre,H);
 return false;
}

std::vector<I> grid_values(const P& pre,I L,I R){
 ++grid_calls;Z even=0,odd=0;
 for(size_t i=0;i<pre.size();i++)if((N-int(i))%2)odd+=pre[i];else even+=pre[i];
 I e=checked(even),o=checked(odd);int rem=N-int(pre.size())+1;std::vector<I> out;
 if(rem==3){for(const auto& kv:value_grid){I c=checked(Z(kv.first)-e);if(c>=L&&c<=R)out.push_back(c);}}
 else{
  auto row=value_grid.find(e);if(row==value_grid.end())return out;
  if(rem==2){for(const auto& kv:row->second){I c=checked(Z(kv.first)-o);if(c>=L&&c<=R)out.push_back(c);}}
  else if(rem==1){auto cell=row->second.find(o);if(cell!=row->second.end())for(I c:cell->second)if(c>=L&&c<=R)out.push_back(c);}
  else throw std::runtime_error("wrong grid terminal depth");
 }
 return out;
}
void dfs(P& pre,const std::vector<IV>& roots);
void visit(P& pre,const P& U,const std::vector<IV>& roots,const std::vector<std::pair<Z,Z>>& bounds,const Z& den,I c){
 P proposed=pre;proposed.push_back(c);if(requested_cuts.count(proposed)){if(emitted_cuts.insert(proposed).second)emit_open(proposed,"prescribed_cut");return;}
 ++steps;const int k=int(U.size())-1;P cur=U;cur.back()=c;
 bool bad=false,unknown=false;
 for(size_t i=0;i<bounds.size();i++){
  Z lo=bounds[i].first+Z(c)*den,hi=bounds[i].second+Z(c)*den;bool positive=(k-int(i)-1)%2==0;
  if((positive&&hi<0)||(!positive&&lo>0)){bad=true;break;}
  if((positive&&lo<=0)||(!positive&&hi>=0))unknown=true;
 }
 if(bad){++rejects;return;}
 pre.push_back(c);
 if(energy_prefix_reject(pre)){pre.pop_back();return;}
 if(use_newton && handle_hankel(pre)){pre.pop_back();return;}
 if(unknown){uncertain(pre,cur);pre.pop_back();return;}
 if(sign(eval(cur,-root_endpoint))!=(k%2?-1:1)||sign(eval(cur,root_endpoint))!=1){++rejects;pre.pop_back();return;}
 std::vector<IV> rr;
 for(int i=0;i<k;i++){
  I l=i==0?-root_endpoint:roots[i-1].b,h=i==k-1?root_endpoint:roots[i].a;
  if(l>=h){emit_open(pre,"bracket_resolution");pre.pop_back();return;}
  rr.push_back(isolate(cur,l,h));
 }
 for(int i=1;i<k;i++)if(rr[i-1].b>=rr[i].a){emit_open(pre,"bracket_resolution");pre.pop_back();return;}
 dfs(pre,rr);pre.pop_back();
}
void dfs(P& pre,const std::vector<IV>& roots){
 if(canonical_reflection&&reflection_sign(pre)>0)return;
 if(requested_cuts.count(pre)){if(emitted_cuts.insert(pre).second)emit_open(pre,"prescribed_cut");return;}
 if(limited()){emit_open(pre,"budget");return;}
 int j=int(pre.size())-1;++steps;++nodes;++bydepth[j];
 if(j==N){emit_leaf(pre,false);return;}
 int k=j+1;P U=normalized(pre,k);Z den=1;for(int i=0;i<k;i++)den*=DEN;
 I L=std::numeric_limits<I>::min()/2,R=std::numeric_limits<I>::max()/2;
 std::vector<std::pair<Z,Z>> bounds;
 for(int i=0;i<j;i++){
  auto v=range(U,roots[i]);bounds.push_back(v);bool positive=(k-i-1)%2==0;
  if(positive)L=std::max(L,-floorq(v.second,den));else R=std::min(R,floorq(-v.first,den));
 }
 if(R<L){++rejects;return;}
 if(use_newton){
 I oldL=L,oldR=R;
 if(!newton_bounds(pre,L,R)){++rejects;moment_coefficients_removed+=oldR-oldL+1;return;}
 moment_coefficients_removed+=(L-oldL)+(oldR-R);
 }
 if(!energy_bounds(pre,L,R)){++rejects;return;}
 if(canonical_reflection&&k%2&&reflection_sign(pre)==0)R=std::min(R,I(0));
 if(R<L){++rejects;return;}
 if(Z(R)-L>10000000)throw std::runtime_error("range resource guard, no proof");
 if(have_grid && N-j<=3){
  auto vals=grid_values(pre,L,R);grid_coefficients_removed+=R-L+1-vals.size();
  for(I c:vals){
   if(limited()){P p=pre;p.push_back(c);emit_open(p,"budget");continue;}
   visit(pre,U,roots,bounds,den,c);
  }
  return;
 }
 for(I c=L;c<=R;c++){
  if(limited()){P p=pre;p.push_back(c);emit_open(p,"budget");continue;}
  visit(pre,U,roots,bounds,den,c);
 }
}
void run_prefix(const P& input){
 if(canonical_reflection&&reflection_sign(input)>0)return;
 if(requested_cuts.count(input)){if(emitted_cuts.insert(input).second)emit_open(input,"prescribed_cut");return;}
 if(input.size()<3||input.size()>size_t(N+1)||input[0]!=1||input[1]!=-trace||input[2]!=(trace*trace-square_trace)/2)throw std::runtime_error("prefix outside domain");
 if(limited()){emit_open(input,"budget");return;}
 if(energy_prefix_reject(input))return;
 if(use_newton && handle_hankel(input,true))return;
 P pre(input.begin(),input.begin()+3),a=normalized(pre,2);
 Z discr=Z(a[1])*a[1]-4*Z(a[0])*a[2];
 if(discr<=0){
  if(discr<0||trace%N){++rejects;return;}
  I x=trace/N;ZP f{1},one{-x,1};for(int k=0;k<N;k++)f=pmul(f,one);P ans;
  for(auto it=f.rbegin();it!=f.rend();++it)ans.push_back(checked(*it));
  if(std::equal(input.begin(),input.end(),ans.begin())&&all_real(f))emit_leaf(ans,true);else ++rejects;
  return;
 }
 long double middle=-(long double)a[1]/(2*a[0]);I mid=std::llround(middle*DEN);
 if(sign(eval(a,-root_endpoint))!=1||sign(eval(a,root_endpoint))!=1||sign(eval(a,mid))>=0){emit_open(input,"initial_isolation");return;}
 std::vector<IV> roots{isolate(a,-root_endpoint,mid),isolate(a,mid,root_endpoint)};
 for(size_t d=3;d<input.size();d++){
  int k=d;P U=normalized(pre,k);I c=input[d];P cur=U;cur.back()=c;Z den=1;for(int i=0;i<k;i++)den*=DEN;
  bool bad=false,unknown=false;
  for(int i=0;i<k-1;i++){
   auto v=range(U,roots[i]);Z lo=v.first+Z(c)*den,hi=v.second+Z(c)*den;bool positive=(k-i-1)%2==0;
   if((positive&&hi<0)||(!positive&&lo>0)){bad=true;break;}
   if((positive&&lo<=0)||(!positive&&hi>=0))unknown=true;
  }
  if(bad){++rejects;return;}
  pre.push_back(c);
  if(unknown){
   // Preserve longer prefixes when an ancestor is forced; never emit a leaf
   // outside the requested slice. The exact reference handles such slices.
   if(d+1<input.size())emit_open(input,"forced_ancestor");else uncertain(pre,cur);
   return;
  }
  if(sign(eval(cur,-root_endpoint))!=(k%2?-1:1)||sign(eval(cur,root_endpoint))!=1){++rejects;return;}
  std::vector<IV> rr;
  for(int i=0;i<k;i++){
   I lo=i==0?-root_endpoint:roots[i-1].b,hi=i==k-1?root_endpoint:roots[i].a;
   if(lo>=hi){emit_open(input,"bracket_resolution");return;}
   rr.push_back(isolate(cur,lo,hi));
  }
  for(int i=1;i<k;i++)if(rr[i-1].b>=rr[i].a){emit_open(input,"bracket_resolution");return;}
  roots=std::move(rr);
 }
 dfs(pre,roots);
}
int main(int argc,char** argv){try{
 if(std::getenv("NO_NEWTON"))use_newton=false;
 if(const char* bound=std::getenv("ROOT_BOUND")){std::istringstream in(bound);std::string extra;
  if(!(in>>root_num>>root_den)||in>>extra||root_den<=0||root_den>DEN||root_num<=0||root_num>5*root_den||DEN%root_den)throw std::runtime_error("invalid rational root bound");
  root_endpoint=root_num*(DEN/root_den);
 }
 if(const char* path=std::getenv("SPECTRAL_CUTS")){std::ifstream f(path);if(!f)throw std::runtime_error("missing requested cut file");std::string line;while(std::getline(f,line)){std::istringstream in(line);I x;P p;while(in>>x)p.push_back(x);if(!p.empty())requested_cuts.insert(p);}}

 if(const char* path=std::getenv("COPRIME_FACTORS")){
  std::ifstream f(path);if(!f)throw std::runtime_error("missing coprime file");std::string line;
  while(std::getline(f,line)){std::istringstream in(line);I x;P p;while(in>>x)p.push_back(x);
   if(!in.eof()||p.size()<2||p[0]!=1)throw std::runtime_error("bad coprime factor");forbidden.push_back(zp(p));}
 }
 if(const char* path=std::getenv("RESULTANT_TESTS")){
  if(forbidden.empty())throw std::runtime_error("resultant tests need coprime restrictions");
  std::ifstream f(path);if(!f)throw std::runtime_error("missing resultant test file");std::string line;
  while(std::getline(f,line)){std::istringstream in(line);I x,mode;P p;if(!(in>>mode)||(mode<0||mode>2))throw std::runtime_error("bad mode");while(in>>x)p.push_back(x);
   if(!in.eof()||p.size()<2||p[0]!=1)throw std::runtime_error("bad energy polynomial");
   ZP sq=pmul(zp(p),zp(p));P sd;for(auto it=sq.rbegin();it!=sq.rend();++it)sd.push_back(checked(*it));energy_tests.push_back({sd,int(mode)});}
 }
 if(argc!=7&&argc!=8)throw std::runtime_error("usage: spectral_tree n trace squaretrace output_base steps seconds [prefixes.txt]");
 N=std::stoi(argv[1]);trace=std::stoll(argv[2]);square_trace=std::stoll(argv[3]);std::string base=argv[4];budget=std::stoull(argv[5]);seconds_limit=std::stod(argv[6]);
 if(std::getenv("CANONICAL_REFLECTION")){if(trace!=0)throw std::runtime_error("reflection requires trace zero");canonical_reflection=true;}
 if(const char* path=std::getenv("EVALUATION_GRID")){
  if(forbidden.empty())throw std::runtime_error("evaluation bounds need coprime restrictions");
  std::ifstream f(path);I n,q,u,v,w;if(!(f>>n>>q)||n!=N||q!=square_trace)throw std::runtime_error("grid domain mismatch");
  while(f>>u>>v>>w){if(!u||!v||!w||std::abs(u)>1000000000||std::abs(v)>1000000000||std::abs(w)>1000000000||(v-w)%2)throw std::runtime_error("bad grid tuple");value_grid[(v+w)/2-u][(v-w)/2].insert(u);}
  if(!f.eof())throw std::runtime_error("bad grid input");have_grid=true;
 }
 if(N<2||N>18||square_trace<0||square_trace>21||std::abs(trace)>25||(trace*trace-square_trace)%2||seconds_limit<0)throw std::runtime_error("invalid domain");
 fout.open(base+"-leaves.jsonl");fpend.open(base+"-open.jsonl");if(!fout||!fpend)throw std::runtime_error("cannot open outputs");
 if(argc==8){std::ifstream f(argv[7]);if(!f)throw std::runtime_error("cannot open prefixes");std::string line;
  while(std::getline(f,line)){std::istringstream s(line);P p;I x;while(s>>x)p.push_back(x);if(!s.eof())throw std::runtime_error("malformed prefix");if(!p.empty())run_prefix(p);}
 }else run_prefix(P{1,-trace,(trace*trace-square_trace)/2});
 if(!fout||!fpend)throw std::runtime_error("output write failed");fout.close();fpend.close();
 std::ostringstream os;os<<"{\"degree\":"<<N<<",\"trace\":"<<trace<<",\"square_trace\":"<<square_trace<<",\"work_steps\":"<<steps<<",\"visited_simple_nodes\":"<<nodes<<",\"leaves\":"<<leaves<<",\"forced_leaves\":"<<forced<<",\"rejections\":"<<rejects<<",\"exact_deferred\":"<<deferred<<",\"budget_pending\":"<<pending<<",\"gcd_calls\":"<<gcd_calls<<",\"sturm_calls\":"<<sturm_calls<<",\"bisection_fallbacks\":"<<bisections<<",\"seconds\":"<<elapsed()<<",\"complete\":"<<(deferred+pending==0?"true":"false")<<",\"nodes_by_depth\":[";
 for(int i=0;i<=N;i++){if(i)os<<',';os<<bydepth[i];}os<<"]}";
 os.seekp(-1, std::ios_base::end); os<<",\"moment_calls\":"<<moment_calls<<",\"moment_reject_H\":"<<moment_reject_H<<",\"moment_reject_upper\":"<<moment_reject_upper<<",\"moment_reject_lower\":"<<moment_reject_lower<<",\"moment_flat\":"<<moment_flat<<",\"moment_forced_leaves\":"<<moment_forced_leaves<<",\"moment_coefficients_removed\":"<<moment_coefficients_removed<<"}";
 os.seekp(-1,std::ios_base::end);os<<",\"coprime_rejections\":"<<coprime_rejections<<",\"energy_rejections\":"<<energy_rejections<<",\"energy_coefficients_removed\":"<<energy_coefficients_removed<<"}";
os.seekp(-1,std::ios_base::end);os<<",\"grid_calls\":"<<grid_calls<<",\"grid_coefficients_removed\":"<<grid_coefficients_removed<<"}";
 os.seekp(-1,std::ios_base::end);os<<",\"root_bound\":["<<root_num<<","<<root_den<<"]}";
 os.seekp(-1,std::ios_base::end);os<<",\"canonical_reflection\":"<<(canonical_reflection?"true":"false")<<"}";
 std::ofstream stat(base+"-stats.json");stat<<os.str()<<'\n';if(!stat)throw std::runtime_error("stats write failed");std::cout<<os.str()<<'\n';return 0;
 }catch(const std::exception& e){std::cerr<<"FAILED, no completeness claim: "<<e.what()<<'\n';return 2;}}
