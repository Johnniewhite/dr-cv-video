/* Lens and light for the DR CV film.
   stdin: raw rgb24 frames; the first number of each params line says how many sub-frames make that output frame. stdout: raw rgb24.
   Params file: one line per output frame:
   n | c0 gx gy | lx ly lrx lry L amb | halation vignette grain
   c0/gx/gy give the circle of confusion of the (planar) scene at each pixel. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <omp.h>
typedef struct{int w,h;float*d;}Im;
static Im mk(int w,int h){Im i={w,h,malloc(sizeof(float)*3*w*h)};return i;}
static void half(const Im*a,Im*b){
#pragma omp parallel for
 for(int y=0;y<b->h;y++)for(int x=0;x<b->w;x++)for(int c=0;c<3;c++){
  int X=2*x,Y=2*y,X1=X+1<a->w?X+1:X,Y1=Y+1<a->h?Y+1:Y;
  b->d[3*(y*b->w+x)+c]=.25f*(a->d[3*(Y*a->w+X)+c]+a->d[3*(Y*a->w+X1)+c]+a->d[3*(Y1*a->w+X)+c]+a->d[3*(Y1*a->w+X1)+c]);}}
static inline void samp(const Im*a,float x,float y,float*o){
 x=x<0?0:x>a->w-1.001f?a->w-1.001f:x;y=y<0?0:y>a->h-1.001f?a->h-1.001f:y;
 int X=(int)x,Y=(int)y;float u=x-X,v=y-Y;const float*p=a->d+3*(Y*a->w+X),*q=p+3*a->w;
 float A=(1-u)*(1-v),B=u*(1-v),C=(1-u)*v,D=u*v;
 for(int c=0;c<3;c++)o[c]=A*p[c]+B*p[3+c]+C*q[c]+D*q[3+c];}
static void box(Im*a,int r){Im t=mk(a->w,a->h);
#pragma omp parallel for
 for(int y=0;y<a->h;y++)for(int c=0;c<3;c++){float s=0;for(int k=-r;k<=r;k++){int X=k<0?0:k>=a->w?a->w-1:k;s+=a->d[3*(y*a->w+X)+c];}
  for(int x=0;x<a->w;x++){t.d[3*(y*a->w+x)+c]=s/(2*r+1);int i=x+r+1,j=x-r;i=i>=a->w?a->w-1:i;j=j<0?0:j;s+=a->d[3*(y*a->w+i)+c]-a->d[3*(y*a->w+j)+c];}}
#pragma omp parallel for
 for(int x=0;x<a->w;x++)for(int c=0;c<3;c++){float s=0;for(int k=-r;k<=r;k++){int Y=k<0?0:k>=a->h?a->h-1:k;s+=t.d[3*(Y*a->w+x)+c];}
  for(int y=0;y<a->h;y++){a->d[3*(y*a->w+x)+c]=s/(2*r+1);int i=y+r+1,j=y-r;i=i>=a->h?a->h-1:i;j=j<0?0:j;s+=t.d[3*(i*a->w+x)+c]-t.d[3*(j*a->w+x)+c];}}
 free(t.d);}
static inline unsigned hsh(unsigned x){x^=x>>16;x*=0x7feb352dU;x^=x>>15;x*=0x846ca68bU;x^=x>>16;return x;}
int main(int n,char**v){
 int W=atoi(v[1]),H=atoi(v[2]),S=atoi(v[3]),f0=atoi(v[5]);FILE*P=fopen(v[4],"r");
 size_t N=(size_t)W*H*3;unsigned char*in=malloc(N),*out=malloc(N);
 float lut[256];for(int i=0;i<256;i++){float s=i/255.f;lut[i]=s<=.04045f?s/12.92f:powf((s+.055f)/1.055f,2.4f);}
 Im a=mk(W,H),b=mk(W/2,H/2),d=mk(W/4,H/4),e=mk(W/8,H/8),o=mk(W,H);
 #define T 56
 float px[T],py[T];for(int i=0;i<T;i++){float r=sqrtf((i+.5f)/T),t=i*2.39996323f;px[i]=r*cosf(t);py[i]=r*sinf(t);}
 char L[1024];for(int f=f0;;f++){
  memset(a.d,0,N*sizeof(float));int ok=1;
  int M0=1;for(int s=0;s<M0;s++){if(fread(in,1,N,stdin)!=N){ok=0;break;}
   if(!s){if(!fgets(L,1024,P)){ok=0;break;}M0=atoi(L);}
#pragma omp parallel for
   for(size_t i=0;i<N;i++)a.d[i]+=lut[in[i]]/M0;}
  if(!ok)break;
  float c0,gx,gy,lx,ly,rx,ry,La,am,ha,vg,gr;
  sscanf(L,"%*d %f %f %f %f %f %f %f %f %f %f %f %f",&c0,&gx,&gy,&lx,&ly,&rx,&ry,&La,&am,&ha,&vg,&gr);
  if(La>0){
#pragma omp parallel for
   for(int y=0;y<H;y++)for(int x=0;x<W;x++){float dx=(x-lx)/rx,dy=(y-ly)/ry,q=expf(-(dx*dx+dy*dy));float*p=a.d+3*(y*W+x);
    float kr=q+am*.30f,kg=q+am*.40f,kb=q+am*1.05f;p[0]*=1+La*(kr-1);p[1]*=1+La*(kg-1);p[2]*=1+La*(kb-1);}}
  half(&a,&b);half(&b,&d);
#pragma omp parallel for schedule(dynamic,8)
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){float*q=o.d+3*(y*W+x);
   float r=fabsf(c0+gx*(x-W*.5f)+gy*(y-H*.5f));r=r>32?32:r;r=r>1.6f?r-1.6f:0;
   if(r<.45f){memcpy(q,a.d+3*(y*W+x),12);continue;}
   float A[3]={0,0,0},t[3];int M=r<3?20:r<8?36:T;float sc=sqrtf((float)T/M);
   /* choose prefiltered level so taps overlap */
   const Im*m=r<5?&a:r<14?&b:&d;float k=m==&a?1:m==&b?.5f:.25f;
   for(int i=0;i<M;i++){samp(m,(x+.5f+px[i]*sc*r)*k-.5f,(y+.5f+py[i]*sc*r)*k-.5f,t);A[0]+=t[0];A[1]+=t[1];A[2]+=t[2];}
   float mx=r<1.45f?(r-.45f):1;for(int c=0;c<3;c++)q[c]=A[c]/M*mx+(1-mx)*a.d[3*(y*W+x)+c];}
  half(&o,&b);half(&b,&d);half(&d,&e);box(&e,W/110);box(&e,W/90);
#pragma omp parallel for
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){float g[3];samp(&e,(x+.5f)/8-.5f,(y+.5f)/8-.5f,g);float*q=o.d+3*(y*W+x);
   float nx=(x-W*.5f)/(W*.5f),ny=(y-H*.5f)/(H*.5f),vi=1-vg*(nx*nx+ny*ny)*.5f;
   unsigned h=hsh((unsigned)(y*W+x)*2654435761U^hsh(f*7919+13));
   float z=((h&0xffff)+(h>>16))/65535.f-1.f;
   for(int c=0;c<3;c++){float V=(q[c]*(1-.5f*ha)+ha*g[c]*(c==0?.7f:c==1?.8f:1.7f))*vi;V=V<0?0:V>1?1:V;float s=V<=.0031308f?12.92f*V:1.055f*powf(V,1/2.4f)-.055f;
    s=s*255+z*gr*(1.15f-.6f*s);out[3*(y*W+x)+c]=s<0?0:s>255?255:(unsigned char)(s+.5f);}}
  fwrite(out,1,N,stdout);}
 return 0;}
