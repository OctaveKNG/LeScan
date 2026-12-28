// Surface distance on triangulated solids, in mm. Binary bounding-volume trees.
// Independent narrow phase: vertex/face, edge/edge, and piercing tests.
#include <algorithm>
#include <vector>
#include <cmath>
using namespace std;
struct V{
 double a[3];
 double &operator[](int i){return a[i];}
 V operator+(V v){return {a[0]+v[0],a[1]+v[1],a[2]+v[2]};}
 V operator-(V v){return {a[0]-v[0],a[1]-v[1],a[2]-v[2]};}
 V operator*(double s){return {a[0]*s,a[1]*s,a[2]*s};}
 double dot(V v){return a[0]*v[0]+a[1]*v[1]+a[2]*v[2];}
 V cross(V b){return {a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]};}
 double sq(){return dot(*this);}
};
struct Tri{V p[3];};
struct Box{
 V lo={1e10,1e10,1e10},hi={-1e10,-1e10,-1e10};
 void add(V p){for(int i=0;i<3;i++){lo[i]=min(lo[i],p[i]); hi[i]=max(hi[i],p[i]);}}
 double sep(Box &b){double s=0;for(int i=0;i<3;i++){double x=max(0.,max(lo[i]-b.hi[i],b.lo[i]-hi[i]));s+=x*x;}return s;}
};
struct Node:Box{
 int l,r;
 Node *a=nullptr,*b=nullptr;
 Node(Tri*t,int i,int j):l(i),r(j){
  for(int m=i;m<j;m++)for(auto p:t[m].p)add(p);
  if(j-i>4){
   V size=hi-lo;int k=max_element(size.a,size.a+3)-size.a;
   int h=(i+j)/2;
   auto key=[&](Tri&v){return v.p[0][k]+v.p[1][k]+v.p[2][k];};
   nth_element(t+i,t+h,t+j,[&](Tri x,Tri y){return key(x)<key(y);});
   a=new Node(t,i,h);b=new Node(t,h,j);
  }
 }
 ~Node(){delete a;delete b;}
};
struct Tree{
 vector<Tri> v;
 Node root;
 Tree(Tri*t,int n):v(t,t+n),root(v.data(),0,n){}
};
double clamp1(double x){return min(1.,max(x,0.));}
double edge(V a,V b,V c,V d){
 V u=b-a,v=d-c,w=a-c;
 double A=u.sq(),B=u.dot(v),C=v.sq(),D=u.dot(w),E=v.dot(w),det=u.cross(v).sq();
 double s=det>1e-28?clamp1((B*E-C*D)/det):0;
 double t=C>0?(s*B+E)/C:0;
 if(t<=0||t>=1){t=clamp1(t);s=A>0?clamp1((B*t-D)/A):0;}
 return (w+u*s-v*t).sq();
}
double face(V *p,V *q,double best){
 V n=(p[1]-p[0]).cross(p[2]-p[0]);double s=n.sq();
 if(s<1e-26)return best;
 V m[3];double a[3];
 for(int i=0;i<3;i++){m[i]=n.cross(p[(i+1)%3]-p[i]);a[i]=(q[i]-p[0]).dot(n);}
 auto inside=[&](V x){return (x-p[0]).dot(m[0])>=0&&(x-p[1]).dot(m[1])>=0&&(x-p[2]).dot(m[2])>=0;};
 for(int i=0;i<3;i++){
  int j=(i+1)%3;
  if(a[i]*a[j]<0&&inside(q[i]+(q[j]-q[i])*(a[i]/(a[i]-a[j]))))return 0;
  if(a[i]*a[i]<best*s&&inside(q[i]))best=a[i]*a[i]/s;
 }
 return best;
}
struct Query{
 double best; Tri *aa,*bb; V *out;
 void go(Node &x,Node &y){
  if(best<1e-18||x.sep(y)>=best-1.e-14)return;
  if(x.a && (!y.a||x.r-x.l>=y.r-y.l)){
   Node *l=x.a,*r=x.b;if(l->sep(y)>r->sep(y))swap(l,r);go(*l,y);go(*r,y);
  }else if(y.a){
   Node *l=y.a,*r=y.b;if(l->sep(x)>r->sep(x))swap(l,r);go(x,*l);go(x,*r);
  }else for(int i=x.l;i<x.r;i++)for(int j=y.l;j<y.r;j++){
   V *p=aa[i].p,*q=bb[j].p;
   double d=face(p,q,face(q,p,best));
   if(d>0)for(int a=0;a<3;a++)for(int b=0;b<3;b++)
    d=min(d,edge(p[a],p[(a+1)%3],q[b],q[(b+1)%3]));
   if(d<best){best=d;for(int k=0;k<3;k++){out[k]=p[k];out[k+3]=q[k];}}
   if(best<1e-18)return;
  }
 }
};
extern "C" Tree* build(Tri*t,int n){return new Tree(t,n);}
extern "C" void drop(Tree*t){delete t;}
extern "C" double dist(Tree*x,Tree*y,double cap,V*out){
 Query q{cap*cap,x->v.data(),y->v.data(),out};q.go(x->root,y->root);return sqrt(q.best);
}
// conservative count of triangles not separated from an optical frustum
int candidates(Node&x,Tri*t,V*planes,V&o){
 for(int i=0;i<6;i++){
  V p=planes[i],s;
  for(int j=0;j<3;j++)s[j]=p[j]>0?x.hi[j]:x.lo[j];
  if((s-o).dot(p)+(i==5?500.:0.)<0)return 0;
 }
 if(x.a)return candidates(*x.a,t,planes,o)+candidates(*x.b,t,planes,o);
 int n=0;
 for(int k=x.l;k<x.r;k++){
  bool ok=true;
  for(int i=0;i<6;i++){
   V p=planes[i];bool overlap=false;
   for(auto h:t[k].p)if((h-o).dot(p)+(i==5?500.:0.)>=0)overlap=true;
   if(!overlap){ok=false;break;}
  }
  if(ok)n++;
 }
 return n;
}
extern "C" int visible(Tree*x,V*planes,V*o){return candidates(x->root,x->v.data(),planes,*o);}
// Clip triangles against the viewing pyramid and keep nearest axial depth (mm).
double clip(Node&x,Tri*t,V*planes,V&o,double best){
 for(int i=0;i<6;i++){
  V p=planes[i],s;
  for(int j=0;j<3;j++)s[j]=p[j]>0?x.hi[j]:x.lo[j];
  if((s-o).dot(p)+(i==5?best:0.)<0)return best;
 }
 if(x.a)return clip(*x.a,t,planes,o,clip(*x.b,t,planes,o,best));
 for(int k=x.l;k<x.r;k++){
  V buf[2][16];V *a=buf[0],*b=buf[1];
  for(int j=0;j<3;j++)a[j]=t[k].p[j]-o;
  int n=3;
  for(int i=0;i<5&&n;i++){
   V p=planes[i];int m=0;
   for(int j=0;j<n;j++){
    V s=a[j],e=a[(j+1)%n];double ds=s.dot(p),de=e.dot(p);
    if(ds>=0)b[m++]=s;
    if((ds>=0)!=(de>=0))b[m++]=s+(e-s)*(ds/(ds-de));
   }
   swap(a,b);n=m;
  }
  for(int j=0;j<n;j++)best=min(best,a[j].dot(planes[0]));
 }
 return best;
}
extern "C" double depth(Tree*x,V*planes,V*o){return clip(x->root,x->v.data(),planes,*o,500.);}
bool intersect(Node&n,Tri*t,V p,V dir){
 double lo=0,hi=1;
 for(int k=0;k<3;k++){
  if(fabs(dir[k])<1e-12){if(p[k]<n.lo[k]||p[k]>n.hi[k])return false;continue;}
  double a=(n.lo[k]-p[k])/dir[k],b=(n.hi[k]-p[k])/dir[k];
  lo=max(lo,min(a,b));hi=min(hi,max(a,b));if(hi<lo)return false;
 }
 if(n.a)return intersect(*n.a,t,p,dir)||intersect(*n.b,t,p,dir);
 for(int j=n.l;j<n.r;j++){
  V *v=t[j].p;
  V a=v[1]-v[0],b=v[2]-v[0],h=dir.cross(b);double det=a.dot(h);
  if(fabs(det)<1e-12)continue;
  V s=p-v[0];double u=s.dot(h)/det;if(u<0||u>1)continue;
  V m=s.cross(a);double y=dir.dot(m)/det;if(y<0||u+y>1)continue;
  double d=b.dot(m)/det;if(d>=0&&d<=1)return true;
 }
 return false;
}
extern "C" int raytest(Tree*x,V*start,V*ends,int n){
 for(int i=0;i<n;i++)if(intersect(x->root,x->v.data(),*start,ends[i]-*start))return 1;
 return 0;
}
