/* One scene, one shot: thousands of CVs. Every frame is a pure function of time.
   Each frame averages many full renders, each with its own moment, lens point, light point and sky
   direction, so motion blur, focus, soft shadows and contact shading all come out of the same loop.
   usage: storm texdir W H fps samples first last step  > rgb24 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
typedef float f; typedef struct{f x,y,z;}V; typedef struct{f w,x,y,z;}Q;
#define PI 3.14159265f
static inline V v(f x,f y,f z){return(V){x,y,z};}
static inline V add(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);} static inline V sub(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);}
static inline V mul(V a,f s){return v(a.x*s,a.y*s,a.z*s);} static inline f dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline V cross(V a,V b){return v(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static inline V norm(V a){return mul(a,1/sqrtf(dot(a,a)+1e-20f));} static inline V mix(V a,V b,f t){return add(mul(a,1-t),mul(b,t));}
static inline f cl(f x){return x<0?0:x>1?1:x;} static inline f lerp(f a,f b,f t){return a+(b-a)*t;}
static inline f ss(f x){x=cl(x);return x*x*(3-2*x);} static inline f s5(f x){x=cl(x);return x*x*x*(x*(x*6-15)+10);}
static inline f eo(f x){x=1-cl(x);return 1-x*x*x;} static inline f step2(f a,f b,f x){return ss((x-a)/(b-a));}
static Q qm(Q a,Q b){return(Q){a.w*b.w-a.x*b.x-a.y*b.y-a.z*b.z,a.w*b.x+a.x*b.w+a.y*b.z-a.z*b.y,a.w*b.y-a.x*b.z+a.y*b.w+a.z*b.x,a.w*b.z+a.x*b.y-a.y*b.x+a.z*b.w};}
static Q qa(V a,f t){f s=sinf(t*.5f);return(Q){cosf(t*.5f),a.x*s,a.y*s,a.z*s};}
static Q qn(Q a,Q b,f t){f d=a.w*b.w+a.x*b.x+a.y*b.y+a.z*b.z,k=d<0?-t:t,m=1-t;Q q={a.w*m+b.w*k,a.x*m+b.x*k,a.y*m+b.y*k,a.z*m+b.z*k};f n=1/sqrtf(q.w*q.w+q.x*q.x+q.y*q.y+q.z*q.z+1e-12f);return(Q){q.w*n,q.x*n,q.y*n,q.z*n};}

static int W,H; static f A; static int PV;
/* ---------- textures ---------- */
typedef struct{int w,h;uint8_t*p;}Im; typedef struct{int n;Im l[13];}Tx;
static uint8_t*rd(const char*d,const char*n,size_t sz){char b[600];snprintf(b,600,"%s/%s",d,n);FILE*o=fopen(b,"rb");if(!o){perror(b);exit(1);}uint8_t*p=malloc(sz);if(fread(p,1,sz,o)!=sz){fprintf(stderr,"short %s\n",b);exit(1);}fclose(o);return p;}
static void half(Im*a,Im*b,int c,int y0,int y1){for(int y=y0;y<y1&&y<b->h;y++)for(int x=0;x<b->w;x++)for(int k=0;k<c;k++){int X=2*x,Y=2*y,X1=X+1<a->w?X+1:X,Y1=Y+1<a->h?Y+1:Y;b->p[(y*b->w+x)*c+k]=(a->p[(Y*a->w+X)*c+k]+a->p[(Y*a->w+X1)*c+k]+a->p[(Y1*a->w+X)*c+k]+a->p[(Y1*a->w+X1)*c+k]+2)>>2;}}
static Tx mk(uint8_t*p,int w,int h,int c){Tx t;t.n=1;t.l[0]=(Im){w,h,p};while(t.n<13&&w>3&&h>3){w/=2;h/=2;t.l[t.n]=(Im){w,h,malloc(w*h*c)};half(&t.l[t.n-1],&t.l[t.n],c,0,h);t.n++;}return t;}
static f LIN[256];
static inline void tex3(const Tx*t,f u,f w,int l,f*o){if(l>=t->n)l=t->n-1;const Im*m=&t->l[l];f x=u*m->w-.5f,y=w*m->h-.5f;x=x<0?0:x>m->w-1.001f?m->w-1.001f:x;y=y<0?0:y>m->h-1.001f?m->h-1.001f:y;int X=x,Y=y;f a=x-X,b=y-Y;const uint8_t*p=m->p+(Y*m->w+X)*3,*q=p+m->w*3;for(int k=0;k<3;k++)o[k]=(LIN[p[k]]*(1-a)+LIN[p[k+3]]*a)*(1-b)+(LIN[q[k]]*(1-a)+LIN[q[k+3]]*a)*b;}
static inline f tex1(const Tx*t,f u,f w,int l){if(u<0||w<0||u>=1||w>=1)return 0;if(l>=t->n)l=t->n-1;if(l<0)l=0;const Im*m=&t->l[l];f x=u*m->w-.5f,y=w*m->h-.5f;x=x<0?0:x>m->w-1.001f?m->w-1.001f:x;y=y<0?0:y>m->h-1.001f?m->h-1.001f:y;int X=x,Y=y;f a=x-X,b=y-Y;const uint8_t*p=m->p+Y*m->w+X,*q=p+m->w;return 1-((p[0]*(1-a)+p[1]*a)*(1-b)+(q[0]*(1-a)+q[1]*a)*b)/255;}
#define NCV 24
static f RC[NCV+1][8]; static Tx FIB; static Tx CV[NCV],HERO,T1,T2,T3,T4; static const char*DIR_; static int rwNow=-1;
static void heroAt(int i){if(i<0)return;if(i>143)i=143;if(i==rwNow)return;rwNow=i;char n[32];snprintf(n,32,"rw%03d.raw",i);uint8_t*p=rd(DIR_,n,2760*1380*3);for(int y=0;y<1380;y++)memcpy(HERO.l[0].p+((y+840)*3000+120)*3,p+y*2760*3,2760*3);free(p);int a=838,b=2222;for(int l=1;l<HERO.n;l++){a/=2;b=b/2+1;half(&HERO.l[l-1],&HERO.l[l],3,a>0?a-1:0,b+1);}}
/* ---------- sheets ---------- */
#define SH 1.414f
#define EXTRA 13500
typedef struct{V p,X,Y,Z;f s,c1,c2,c3;f paint1,paint2,tint;V back,front,mul;f hl,paint3;}Sheet;
typedef struct{V home;f hx,r1,r2,r3,r4,r5,r6;V ax;int kind,iris,core,cv;f lx,ly;f ex,ez,ir,ia;}Seed;
static int N,NC,NF; static int WC,WR; static f WCW,WX,WZ;
#define MOTES 2600
static V TONE(const Seed*s){return s->r6<.60f?v(1,1,1):s->r6<.84f?v(1.f,.975f,.87f):s->r6<.95f?v(.90f,.94f,1.f):v(.93f,.87f,.71f);}
static int cl_i(int a,int b){return a<b?a:b;}
 static Seed*D; static Sheet*P;
static uint32_t rs=12345; static f rnd(void){rs^=rs<<13;rs^=rs>>17;rs^=rs<<5;return(rs>>8)/16777216.f;}
static const V COB={.0105f,.022f,.95f},LIME={.66f,1.f,.042f},INK={.0032f,.005f,.028f};
static const V EC={0,20,45}; /* centre of the eye, and later of the wordmark */
#define CX 1.12f
#define CY 1.55f
static f lid(f x,int up){f q=1-(x*x)/(62.f*62.f);if(q<0)q=0;return up?31*powf(q,.85f):25*powf(q,1.05f);}
typedef struct{f d,x,y;}Cell; static int cc(const void*a,const void*b){f d=((Cell*)a)->d-((Cell*)b)->d;return d<0?-1:d>0;}
static void seed(void){
  char b[600];snprintf(b,600,"%s/points.raw",DIR_);FILE*o=fopen(b,"rb");fseek(o,0,SEEK_END);NC=ftell(o)/12;rewind(o);f*pt=malloc(NC*12);if(fread(pt,12,NC,o)!=(size_t)NC)exit(1);fclose(o);
  NF=NC+EXTRA;N=NF+MOTES;D=calloc(N,sizeof*D);P=calloc(N,sizeof*P);int gx=PV?151:215,gy=2*(NF/gx/2+2)+1,m=0;Cell*c=malloc(sizeof(Cell)*(gx+2)*(gy+2));
  for(int j=-gy/2;j<=gy/2;j++)for(int i=-gx/2;i<=gx/2;i++){f x=i*CX,y=j*CY;c[m++]=(Cell){hypotf(x/(gx*CX),(y-10*(j!=0||i!=0))/(gy*CY))*(i||j?1:0),x,y};}
  qsort(c,m,sizeof*c,cc);for(int i=NC-1;i>1;i--){int j=1+(int)(rnd()*(i-1));Cell t=c[i];c[i]=c[j];c[j]=t;}
  for(int i=0;i<N;i++){Seed*s=&D[i];s->core=i<NC;s->home=i<NF?v(c[i].x,c[i].y,0):v(0,0,0);s->r1=rnd();s->r2=rnd();s->r3=rnd();s->r4=rnd();s->r5=rnd();s->r6=rnd();s->ax=norm(v(rnd()-.5f,rnd()-.5f,rnd()-.5f));
    if(s->core){s->lx=pt[i*3];s->ly=pt[i*3+1];s->kind=pt[i*3+2];}
    s->iris=s->core&&rnd()<.50f;{int gi=(int)lroundf(s->home.x/CX),gj=(int)lroundf(s->home.y/CY);s->cv=(((gi*5+gj*11)%NCV)+NCV)%NCV;if((abs(gi)>6||abs(gj)>4)&&rnd()<.4f)s->cv=(int)(rnd()*NCV)%NCV;}
    if(s->iris){s->ir=sqrtf(rnd());s->ia=rnd()*2*PI;}
    else for(;;){f x=(rnd()*2-1)*62,z=rnd()*56-25;if(z<lid(x,1)&&z>-lid(x,0)){s->ex=x;s->ez=z;break;}}}
  D[0].kind=0;D[0].iris=0;f RW=PV?168:192,RH=PV?288:114;WCW=sqrtf(RW*RH/EXTRA/1.384f);WC=(int)ceilf(RW/WCW);WR=EXTRA/WC;WX=WC*WCW;WZ=WR*WCW*1.384f;}
/* beats, in seconds */
#define T_F1 3.2f
#define T_F2 5.75f
#define T_LIFT 7.75f
#define T_OPEN 10.0f
#define T_LOCK 10.75f
#define T_WRITE 12.0f
#define T_BURST 14.75f
#define T_LOGO 16.0f
static f gaze(f t){return -15*(1-s5((t-T_LOCK+.12f)/.24f));}
static Q qFace; /* sheet normal toward -y, top toward +z */
static void pose(f t){
  f open=.018f+.982f*(s5((t-T_OPEN)/.42f)-.05f*sinf(cl((t-T_OPEN-.3f)/.5f)*PI)),gx=gaze(t),gz=2.5f*(gx/15);
  f pup=lerp(.50f,.40f,s5((t-T_LOCK)/.3f))+.05f*s5((t-11.2f)/.9f),RI=25.5f;
  for(int i=0;i<NF;i++){Seed*s=&D[i];Sheet*q=&P[i];f hd=hypotf(s->home.x,s->home.y);
    /* field, with two stadium flips */
    f d1=T_F1+hd*.0052f+s->r1*.07f,d2=T_F2+(s->home.x/(PV?95:150)+.5f)*.5f+s->r2*.07f;f f1=s5((t-d1)/.42f),f2=s5((t-d2)/.42f),fl=f1+f2;
    V p=s->home;p.x+=(s->r3-.5f)*.07f;p.y+=(s->r4-.5f)*.07f;p.z=.02f+s->r5*.05f+(s->r5>.95f&&i?.07f:0)+.75f*(sinf(f1*PI)+sinf(f2*PI));
    Q qf=qm(qa(v(0,0,1),i?(s->r2-.5f)*(s->r5>.95f?.42f:.09f):0),qa(v(0,1,0),PI*fl));f sc=1,cu=(.02f+.05f*s->r1)*(i?1:.35f)+.22f*(sinf(f1*PI)+sinf(f2*PI));
    {f wv=0;const f T0_[2]={4.15f,6.55f};for(int k=0;k<2;k++){f u=t-T0_[k];if(u>0&&u<2.2f){f e=(hd-u*68)/6.5f;wv+=expf(-e*e)*(1-u/2.2f);}}if(wv>.003f&&i){qf=qm(qf,qa(v(1,0,0),.25f*wv));p.z+=.6f*wv;}if(i&&t<3.6f)cu+=.075f*fmaxf(0,sinf(s->home.x*.8f-t*4.2f+s->home.y*.45f+s->r2));}
    f lift=T_LIFT-.15f+hd*.0065f+s->r3*.30f,w1=i?s5((t-lift)/.95f):0;V flu=v(0,0,0);
    q->paint1=0;q->paint2=0;q->paint3=0;q->tint=0;q->back=mul(COB,.90f+.20f*s->r4);q->front=v(1,1,1);q->mul=i?TONE(s):v(1,1,1);q->hl=i?cl((t-1.35f-.27f*log2f(1+hd*.6f)-.12f*s->r1)/.36f):t<T_WRITE-.0001f?cl((t-.42f)/.55f):0;
    if(f1>.02f)q->paint1=1-w1;if(f1>.98f&&i)q->paint2=1-ss(w1*1.4f);
    if(t>T_LIFT-.05f){
      /* the storm */
      f hh=powf(s->r2,.9f),fr=(5.5f+34*powf(hh,1.7f)+16*powf(1-hh,6))*(.82f+.36f*s->r4*s->r4)+(s->r5>.86f?14*s->r3:0),r=lerp(hd*.62f,fr,s5((t-lift)/1.15f)),sp=(t-T_LIFT)*(1.7f+16.f/(fr+4)),a=atan2f(s->home.y,s->home.x)+sp,h=.5f+78*hh*ss((t-lift+.1f)/1.3f)+2*sinf(t*2+s->r1*6.3f);{f bn=sinf(h*.07f+t*1.3f);r+=0;h+=bn;}
      V vo=v(r*cosf(a)+5*sinf(h*.05f+t*1.6f),r*sinf(a),h);p=mix(p,vo,w1);
      Q tum=qm(qa(s->ax,s->r1*6.3f+(t-T_LIFT)*(2.5f+4*s->r2)),qa(v(0,0,1),a));qf=qn(qf,tum,w1);cu=lerp(cu,.10f+.26f*s->r3+.08f*sinf(t*9+s->r4*6.3f),w1);
      /* the eye */
      f w2=s->core?s5((t-8.95f-.35f*s->r1)/.85f):0;
      if(!s->core){f g=s5((t-9.0f-.38f*s->r1)/.88f);if(g>0){q->hl*=1-g;
        f d=33*powf(s->r3,.85f),x0=(s->r2*2-1)*62,sd=s->r4<.56f?1:-1,x,z,dir;if(s->r5<.86f){f lz=lid(x0,sd>0)*open;x=x0*(1+d/52);z=sd*(lz+d*.92f+.3f);f sl=(lid(x0+1,sd>0)-lid(x0-1,sd>0))*.5f*open;dir=atan2f(sd,-sl*sd*sd);}
        else{f u=s->r2<.5f?-1:1,e=55*s->r1;x=u*(62.5f+e);z=(s->r3*2-1)*e*.75f;d=e*.6f;dir=u>0?0:PI;}
        f rim=expf(-d*d/3.2f),cr=expf(-(d-8.5f)*(d-8.5f)/5);V e=add(EC,v(x,-6.5f*expf(-d*d/70)+.16f*d+2.2f*cr-1.1f*s->r1,z));
        f tl=.30f+.35f*s->r4+(sd>0&&d<1.3f?.75f:0)-.35f*cr;Q qe=qm(qm(qa(v(0,1,0),-(dir-PI/2)),qFace),qm(qa(v(0,1,0),PI+(s->r1-.5f)*.7f),qa(v(1,0,0),tl)));
        p=mix(p,e,g);p.y-=sinf(g*PI)*22*(s->r6-.2f);qf=qn(qf,qe,g);cu=lerp(cu,.10f+.08f*s->r5,g);sc=lerp(sc,1.42f,g);
        V sk=mix(v(.010f,.017f,.105f),v(.018f,.045f,.50f),cl(rim*.9f+.10f*(s->r6>.9f)));sk=mul(sk,(.65f+.75f*s->r5)*(.30f+.70f*expf(-d/17))*(1-.55f*cr));q->back=mix(q->back,sk,g);}
      if(t>T_BURST-.05f){int n=i-NC;f wx=((n%WC)+.5f-WC*.5f)*WCW,wz=(WR*.5f-(n/WC)-.5f)*WCW*1.384f;f w3=s5((t-T_BURST-.02f-.22f*s->r2)/(.86f+.1f*s->r1));f dd=hypotf(wx,wz*1.15f),tt=t-T_LOGO,ee=(dd-tt*82)/7.5f,wv=tt>0?expf(-ee*ee)*expf(-tt*1.1f):0;
        f e4=(dd-(tt-.12f)*52)/6,w4=tt>.12f?.45f*expf(-e4*e4)*expf(-tt*1.3f):0;wv+=w4;V l=v(wx,EC.y+4.4f+.22f*s->r3-1.5f*wv,EC.z-5.5f+wz);f z3=PV?-33:-25,h3=PV?11.2f:9.2f,z4=PV?-51:-38,h4=PV?13.3f:9.8f,rz=l.z-EC.z;f a=0;
        f in3=fabsf(rz-z3)<h3*.5f+.6f&&fabsf(wx)<(PV?58:48),in4=fabsf(rz-z4)<h4*.42f&&fabsf(wx)<(PV?24:18);f T3_=16.42f+(wx/100+.5f)*.30f+.07f*s->r1,T4_=16.95f+(wx/60+.5f)*.16f+.06f*s->r1;if(in3)a=s5((t-T3_)/.42f);else if(in4)a=s5((t-T4_)/.42f);q->paint3=a>.5f?1:0;
        Q ql=qm(qm(qa(v(0,1,0),2*PI*a),qFace),qm(qa(v(0,1,0),PI+(s->r1-.5f)*.07f),qa(v(1,0,0),(s->r2-.5f)*.07f+.55f*wv*(wz>0?1:-1))));l.y-=1.3f*sinf(PI*a);
        p=add(mix(p,l,w3),mul(v((s->r1-.5f)*60+wx*.2f,-30*s->r4,(s->r5-.5f)*50),sinf(w3*PI)*.7f));qf=qn(qf,ql,w3);sc=lerp(sc,WCW*1.02f,w3);cu=lerp(cu,.015f+.025f*s->r5,w3)+.25f*sinf(w3*PI);q->back=mix(q->back,mul(COB,.87f+.24f*s->r4),w3);q->hl=0;}}
      if(w2>0){V e;Q qe;f ec;f dy=0;
        if(s->iris){f ia=s->ia+.10f*(t-T_OPEN)*(1.5f-s->ir),rr=RI*(pup+(1-pup)*s->ir);f x=gx+rr*cosf(ia),z=gz+rr*sinf(ia);f u=lid(x,1),l=-lid(x,0);z=z>u?u:z<l?l:z;dy=-7*(1-(rr/RI)*(rr/RI)*.55f)-1.2f*s->r3;
          e=v(x,dy,z*open);f tl=.35f+.3f*s->r4;qe=qm(qm(qa(v(0,1,0),-(ia-PI/2)),qFace),qm(qa(v(0,1,0),PI+(s->r1-.5f)*.5f),qa(v(1,0,0),tl)));ec=.10f;
          f k=cl((s->ir-.02f)/.26f+(s->r5-.5f)*.35f);q->back=mix(mix(LIME,COB,ss(k)),mul(COB,.22f),step2(.74f,1.f,s->ir+(s->r2-.5f)*.12f));f fb=powf(.5f+.5f*sinf(s->ia*37+3*sinf(s->ia*11)),1.2f),f2=powf(.5f+.5f*sinf(s->ia*19+2*sinf(s->ia*7)+s->ir*3),4);q->back=mul(q->back,.42f+.85f*fb);q->back=mix(q->back,v(.07f,.23f,1.f),.55f*f2*(1-s->ir));q->back=mul(q->back,.8f+.4f*s->r4);
          {f cx=x-gx*.35f+8.5f,cz=z-9.5f,rx=cx*.97f+cz*.24f,rz=cz*.97f-cx*.24f,wq=ss((6.2f-fabsf(rx))/1.2f)*ss((5.4f-fabsf(rz))/1.2f)*(1-.8f*ss((.95f-fabsf(rx))/.5f));q->back=mix(q->back,v(.72f,.84f,1.f),.82f*wq);}}
        else{f x=s->ex,z=s->ez,ddx=x-gx,ddz=z-gz,rr=hypotf(ddx,ddz)+1e-3f;if(rr<RI){f n=RI*(.62f+.38f*rr/RI);x=gx+ddx/rr*n;z=gz+ddz/rr*n;f u=lid(x,1),l=-lid(x,0);z=z>u?u:z<l?l:z;}
          dy=3.5f*(x*x)/(62*62.f)*3-2.f*s->r3+1.5f;e=v(x,dy,z*open);qe=qm(qFace,qm(qa(v(0,0,1),(s->r1-.5f)*.9f),qm(qa(v(1,0,0),.10f+(s->r2-.5f)*.55f),qa(v(0,1,0),(s->r4-.5f)*.55f))));ec=.05f+.08f*s->r5;}
        e=add(EC,e);p=mix(p,e,w2);p.y-=sinf(w2*PI)*18*(s->r5-.3f);qf=qn(qf,qe,w2);cu=lerp(cu,ec,w2);sc=lerp(sc,s->iris?.90f:1.34f,w2);if(i)q->hl*=1-w2;if(!s->iris&&i){f x=s->ex,z=s->ez,ul=lid(x,1)-z,ll=z+lid(x,0);f sh=1-.42f*ss((fabsf(x)-26)/34);sh*=.50f+.50f*ss(ul/7.5f);sh*=.78f+.22f*ss(ll/5);V m=mul(mix(v(.74f,.83f,1.08f),v(1,1,1),sh),sh);q->mul=mix(q->mul,m,w2);q->front=m;q->tint=.38f*w2;}}
      /* the wordmark */
      if(t>T_BURST-.05f&&s->core){f far=s->iris?s->ir*.12f:.12f+.0025f*fabsf(s->ex);f w3=s5((t-T_BURST-far-.16f*s->r2)/(.80f+.08f*s->r1));
        if(w3>0){f k=.33f,x=(s->lx-197.5f)*k,z=-(s->ly+37)*k,gl=(s->kind==1?1.5f:1.f)*k*2.2f;if(s->kind){f g=-s5((t-17.05f)/.2f)+2*s5((t-17.8f)/.22f)-s5((t-18.55f)/.25f);x+=gl*g;}
          V l=add(EC,v(x,-1.5f*s->r3-(s->kind?.8f:0),z));V bu=v((s->r1-.5f)*70+x*.25f,-34*s->r4,(s->r5-.5f)*60);f wob=sinf(w3*PI);p=add(mix(p,l,w3),mul(bu,wob*.8f));
          Q ql=qm(qFace,qm(qa(v(0,0,1),(s->r1-.5f)*.9f),qm(qa(v(1,0,0),(s->r2-.5f)*.30f),qa(v(0,1,0),(s->r4-.5f)*.30f))));Q mid=qm(qa(s->ax,(t-T_BURST)*(6+5*s->r2)),qf);qf=qn(qn(qf,mid,cl(wob*2)*(1-w3)),ql,w3);
          cu=lerp(cu,.05f,w3)+.2f*wob;sc=lerp(sc,.44f,w3);q->tint=s->kind?ss(w3*1.6f-.3f):0;q->mul=mix(q->mul,mul(mix(TONE(s),v(1,1,1),.6f),.97f+.12f*s->r5),w3);if(!s->kind){q->tint=lerp(q->tint,.80f,w3);q->front=mix(q->front,v(1,1,1),w3);}if(s->kind)q->front=LIME;}}
    }
    if(!i&&t>6.35f){ /* the one page */
      f u=s5((t-6.35f)/1.0f),u2=s5((t-8.0f)/1.1f),g=s5((t-9.15f)/.85f);V a=v(0,0,.02f+u*11+u2*18+.2f*sinf(t*2)*u);V b=add(EC,v(0,-22,0));a.y-=11*u*(1-u2);a.x+=5.5f*u*(1-u2);p=mix(a,b,g);
      Q q0=qa(v(0,0,1),0),q1=qm(qa(v(0,0,1),-.10f+.05f*sinf(t*.9f)),qm(qa(v(1,0,0),.10f*sinf(t*.7f+1)),qFace));Q qs=qm(q0,qa(v(0,1,0),2*PI));qf=qn(qs,q1,s5((t-7.6f)/1.3f));sc=lerp(lerp(1,5.2f,u),7,s5((t-8.3f)/1.6f));cu=lerp(.03f,.05f,u);q->paint1=0;q->paint2=0;
      f w3=s5((t-T_BURST)/1.0f);if(w3>0){f k=.33f;V l=add(EC,v((s->lx-197.5f)*k,-.6f,-(s->ly+37)*k));p=mix(p,l,w3);qf=qn(qf,qFace,w3);sc=lerp(7,.44f,eo(w3*1.2f));}}
    f xx=qf.x*qf.x,yy=qf.y*qf.y,zz=qf.z*qf.z;q->X=v(1-2*(yy+zz),2*(qf.x*qf.y+qf.w*qf.z),2*(qf.x*qf.z-qf.w*qf.y));q->Y=v(2*(qf.x*qf.y-qf.w*qf.z),1-2*(xx+zz),2*(qf.y*qf.z+qf.w*qf.x));q->Z=cross(q->X,q->Y);
    q->p=p;q->s=sc;q->c1=cu;q->c2=cu*.5f*(s->r5-.3f);q->c3=cu*(s->r6-.5f);}
  /* dust in the light, scraps in the storm, a last few falling past the name */
  for(int i=NF;i<N;i++){Seed*s=&D[i];Sheet*q=&P[i];int k=i-NF;f sc=0;V p=v(0,0,0);q->paint1=q->paint2=q->paint3=q->hl=q->tint=0;q->mul=v(1,1,1);q->front=v(1,1,1);q->back=s->r6<.6f?v(.9f,.9f,.92f):s->r6<.78f?LIME:COB;
    if(t<2.7f){if(k%5==0){f b=PV?1.7f:1;p=v((s->r1-.5f)*1.7f*b+.05f*sinf(t*.8f+s->r2*6),.25f+(s->r2-.5f)*1.5f*b+.04f*t,.03f+.36f*s->r3*b+.03f*sinf(t*.6f+s->r4*6));sc=(.0011f+.0042f*s->r4*s->r4*s->r4)*b*(1-ss((t-1.5f)/.9f));q->back=v(1,1,1);}}
    else if(t>7.6f&&t<9.8f){f hh=s->r2,rr=(9+46*hh*hh)*(.7f+.9f*s->r4),a=s->r1*6.283f+(t-7.75f)*(2.4f+18/(rr+4));p=v(rr*cosf(a),rr*sinf(a),1+82*hh*ss((t-7.75f-.3f*s->r3)/1.1f));sc=(.16f+.42f*s->r3)*ss((t-7.8f)/.4f)*(1-ss((t-9.35f)/.4f));}
    else if(t>=9.8f&&t<15.35f){f w=ss((t-9.8f)/.6f)*(1-ss((t-14.95f)/.4f));if(k%3){p=add(EC,v((s->r1-.5f)*130+2*sinf(t*.5f+s->r2*6),-9-20*s->r4,(s->r2-.5f)*(PV?100:66)+1.6f*sinf(t*.4f+s->r3*6)-.8f*t));sc=(.05f+.20f*s->r3*s->r3)*w*(1-ss((t-11.25f)/.3f));}else{p=v(-1+(s->r1-.5f)*15+.3f*sinf(t*.7f+s->r2*6),-2+(s->r4-.45f)*4.5f,46.5f+(s->r2-.5f)*(PV?18:9)-.12f*(t-12));sc=(.008f+.030f*s->r3*s->r3)*w*ss((t-11.7f)/.5f);}q->back=k%3==0||s->r6<.72f?v(1,1,1):s->r6<.87f?LIME:v(.03f,.08f,1);}
    else if(t>=15.35f&&k<120){f H_=PV?300:130,z=fmodf(s->r2*H_+(t-15.35f)*(9+9*s->r3),H_);p=add(EC,v((s->r1-.5f)*(PV?165:175)+3*sinf(t*1.3f+s->r4*6),-3-42*s->r4,H_*.5f-8-z));sc=(.35f+.55f*s->r3)*ss((t-15.9f)/.3f);/* never over the words */sc*=1-ss(((PV?74:62)-fabsf(p.x-EC.x))/7)*ss((-13-(p.z-EC.z))/4);}
    q->front=q->back;q->tint=1;
    Q a=qm(qa(s->ax,s->r1*6.3f+t*(1.2f+2.6f*s->r2)),qa(v(1,0,0),s->r5*6));f xx=a.x*a.x,yy=a.y*a.y,zz=a.z*a.z;q->X=v(1-2*(yy+zz),2*(a.x*a.y+a.w*a.z),2*(a.x*a.z-a.w*a.y));q->Y=v(2*(a.x*a.y-a.w*a.z),1-2*(xx+zz),2*(a.y*a.z+a.w*a.x));q->Z=cross(q->X,q->Y);q->p=p;q->s=sc;q->c1=.18f;q->c2=0;q->c3=.1f;}
}
static inline f zof(const Sheet*s,f x,f y){return s->c1*4*x*x+s->c2*2*y*y+s->c3*2*x*y;}
static inline V at(const Sheet*s,f x,f y){f z=zof(s,x,y);return add(s->p,mul(add(add(mul(s->X,x),mul(s->Y,y)),mul(s->Z,z)),s->s));}
static inline V nrm(const Sheet*s,f x,f y){f a=s->c1*8*x+s->c3*2*y,b=s->c2*4*y+s->c3*2*x;return norm(sub(s->Z,add(mul(s->X,a),mul(s->Y,b))));}
/* ---------- camera ---------- */
typedef struct{f t,x,y,z,d,yaw,pit,rol,ap;}Key;
static const Key KH[]={ {0,-.075f,.325f,0,.71f,14,46,-6,.022f},{1.05f,-.075f,.315f,0,.74f,8,54,-3,.024f},{2.2f,0,.3f,0,7.5f,2,64,0,.016f},{3.7f,0,4,0,158,0,64,0,.004f},{5.7f,0,3,0,150,0,65,0,.004f},{7.1f,0,10,0,128,0,60,0,.004f},
 {8.05f,0,0,9,62,-16,24,3,.008f},{8.95f,0,0,33,104,-20,3,3,.007f},{9.95f,0,20,46,122,0,0,0,.006f},{11.2f,0,20,46,107,0,0,0,.006f},{12.0f,-.95f,-2,46.7f,8.3f,-24,-7,-3,.017f},{14.6f,-.75f,-2,46.9f,7.0f,-13,-4,-1,.017f},{T_LOGO,0,20,39.5f,154,0,0,0,.002f},{19.1f,0,20,39.5f,146,0,0,0,.002f}};
static const Key KV[]={ {0,-.075f,.31f,0,1.98f,10,56,-5,.020f},{1.05f,-.085f,.30f,0,2.12f,6,60,-3,.018f},{2.2f,0,.3f,0,16,2,64,0,.014f},{3.7f,0,4,0,250,0,66,0,.003f},{5.7f,0,3,0,240,0,67,0,.003f},{7.1f,0,15,0,205,0,62,0,.003f},
 {8.05f,0,0,9,110,-16,24,3,.007f},{8.95f,0,0,37,165,-20,3,3,.006f},{9.95f,0,20,46,184,0,0,0,.005f},{11.2f,0,20,46,162,0,0,0,.005f},{12.0f,-.10f,-2,46.0f,20.5f,-18,-6,-3,.010f},{14.6f,-.12f,-2,46.2f,18.9f,-8,-3,-1,.010f},{T_LOGO,0,20,37,405,0,0,0,.002f},{19.1f,0,20,37,388,0,0,0,.002f}};
#define NK 14
static f pch(const Key*k,int o,f t,int lg){f y[NK],m[NK],s[NK];for(int i=0;i<NK;i++){y[i]=((const f*)&k[i])[o];if(lg)y[i]=logf(y[i]);}for(int i=0;i<NK-1;i++)s[i]=(y[i+1]-y[i])/(k[i+1].t-k[i].t);m[0]=s[0];m[NK-1]=s[NK-2];for(int i=1;i<NK-1;i++)m[i]=s[i-1]*s[i]<=0?0:2*s[i-1]*s[i]/(s[i-1]+s[i]);
  int i=0;while(i<NK-2&&t>k[i+1].t)i++;f h=k[i+1].t-k[i].t,u=cl((t-k[i].t)/h),u2=u*u,u3=u2*u;f r=(2*u3-3*u2+1)*y[i]+(u3-2*u2+u)*h*m[i]+(-2*u3+3*u2)*y[i+1]+(u3-u2)*h*m[i+1];return lg?expf(r):r;}
typedef struct{V o,r,u,w;f d,ap;V tg;}Cam; static f FL;
static Cam cam(f t){const Key*k=PV?KV:KH;f x=pch(k,1,t,0),y=pch(k,2,t,0),z=pch(k,3,t,0),d=pch(k,4,t,1),ya=pch(k,5,t,0)*PI/180,pi=pch(k,6,t,0)*PI/180,ro=pch(k,7,t,0)*PI/180;Cam c;c.ap=pch(k,8,t,0);
  f sh=0;if(t>T_LOGO-.1f)sh=expf(-(t-T_LOGO+.1f)*7)*sinf((t-T_LOGO+.1f)*70)*.35f*(d/150);if(t>T_OPEN&&t<11)sh+=expf(-(t-T_OPEN)*6)*sinf((t-T_OPEN)*62)*.35f;
  c.tg=v(x,y,z+sh);c.d=d;V dir=v(sinf(ya)*cosf(pi),-cosf(ya)*cosf(pi),sinf(pi));c.w=mul(dir,-1);V r=v(cosf(ya),sinf(ya),0),u=cross(r,c.w);c.r=add(mul(r,cosf(ro)),mul(u,sinf(ro)));c.u=sub(mul(u,cosf(ro)),mul(r,sinf(ro)));c.o=add(c.tg,mul(dir,d));return c;}
/* ---------- raster ---------- */
typedef struct{int id;f u,v;int16_t lod;}G; static f*ZB; static G*GB;
typedef struct{int n;f*z;V r,u,w,c;f R;}SM; static SM K_,S_;
typedef struct{f x,y,w,u,v;}Vt;
static void tri(const Vt*a,const Vt*b,const Vt*c,int id,f tw){
  f ar=(b->x-a->x)*(c->y-a->y)-(b->y-a->y)*(c->x-a->x);if(fabsf(ar)<1e-6f)return;if(ar<0){const Vt*t=b;b=c;c=t;ar=-ar;}
  f x0=fminf(a->x,fminf(b->x,c->x)),x1=fmaxf(a->x,fmaxf(b->x,c->x)),y0=fminf(a->y,fminf(b->y,c->y)),y1=fmaxf(a->y,fmaxf(b->y,c->y));if(x1<0||y1<0||x0>=W||y0>=H)return;
  int X0=x0<0?0:(int)ceilf(x0-.5f),X1=x1>W?W-1:(int)floorf(x1-.5f),Y0=y0<0?0:(int)ceilf(y0-.5f),Y1=y1>H?H-1:(int)floorf(y1-.5f);if(X0<0)X0=0;if(Y0<0)Y0=0;if(X1>=W)X1=W-1;if(Y1>=H)Y1=H-1;if(X0>X1||Y0>Y1)return;
  f uva=fabsf((b->u/b->w-a->u/a->w)*(c->v/c->w-a->v/a->w)-(b->v/b->w-a->v/a->w)*(c->u/c->w-a->u/a->w))*tw*tw*SH;f l=.5f*log2f(uva/ar+1e-9f)-.35f;int lod=l<0?0:(int)(l+.5f);
  f i=1/ar,ea=-(c->y-b->y)*i,eb=-(a->y-c->y)*i,fa=(c->x-b->x)*i,fb=(a->x-c->x)*i;
  for(int y=Y0;y<=Y1;y++){f py=y+.5f,px=X0+.5f,wa=(px-b->x)*ea+(py-b->y)*fa,wb=(px-c->x)*eb+(py-c->y)*fb;int xs=X0,xe=X1;
    for(;xs<=xe;xs++){if(wa>=0&&wb>=0&&wa+wb<=1)break;wa+=ea;wb+=eb;}
    f*z=ZB+y*W;G*g=GB+y*W;for(;xs<=xe;xs++){f wc=1-wa-wb;if(wa<0||wb<0||wc<0)break;f q=wa*a->w+wb*b->w+wc*c->w;if(q>z[xs]){z[xs]=q;f k=1/q;g[xs].id=id;g[xs].u=(wa*a->u+wb*b->u+wc*c->u)*k;g[xs].v=(wa*a->v+wb*b->v+wc*c->v)*k;g[xs].lod=lod;}wa+=ea;wb+=eb;}}}
static void stri(SM*m,V a,V b,V c){f ar=(b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x);if(fabsf(ar)<1e-7f)return;if(ar<0){V t=b;b=c;c=t;ar=-ar;}int n=m->n;
  int X0=ceilf(fmaxf(fminf(a.x,fminf(b.x,c.x)),0)-.5f),X1=floorf(fminf(fmaxf(a.x,fmaxf(b.x,c.x)),n)-.5f),Y0=ceilf(fmaxf(fminf(a.y,fminf(b.y,c.y)),0)-.5f),Y1=floorf(fminf(fmaxf(a.y,fmaxf(b.y,c.y)),n)-.5f);if(X0<0)X0=0;if(Y0<0)Y0=0;
  f i=1/ar,ea=-(c.y-b.y)*i,eb=-(a.y-c.y)*i,fa=(c.x-b.x)*i,fb=(a.x-c.x)*i;for(int y=Y0;y<=Y1;y++){f py=y+.5f,px=X0+.5f,wa=(px-b.x)*ea+(py-b.y)*fa,wb=(px-c.x)*eb+(py-c.y)*fb;f*z=m->z+y*n;for(int x=X0;x<=X1;x++){f wc=1-wa-wb;if(wa>=0&&wb>=0&&wc>=0){f q=wa*a.z+wb*b.z+wc*c.z;if(q>z[x])z[x]=q;}wa+=ea;wb+=eb;}}}
static int SN; /* how many sheets cast */
static void shadow(SM*m,V L,V c,f R){m->w=L;m->r=norm(cross(fabsf(L.z)<.95f?v(0,0,1):v(0,1,0),L));m->u=cross(L,m->r);m->c=c;m->R=R;int n=m->n;for(int i=0;i<n*n;i++)m->z[i]=-1e9f;f k=n/(2*R);
  for(int i=0;i<SN;i++){const Sheet*s=&P[i];if(s->s<(i<NF?.02f:.0004f))continue;V d=sub(s->p,c);f x=dot(d,m->r),y=dot(d,m->u),e=s->s;if(fabsf(x)>R+e||fabsf(y)>R+e)continue;f px=e*k;int nx=px<8?1:px<50?2:6,ny=px<8?1:px<50?3:8;V g[70];
    for(int b=0;b<=ny;b++)for(int a=0;a<=nx;a++){V q=sub(at(s,(f)a/nx-.5f,(.5f-(f)b/ny)*SH),c);g[b*(nx+1)+a]=v((dot(q,m->r)+R)*k,(dot(q,m->u)+R)*k,dot(q,L));}
    for(int b=0;b<ny;b++)for(int a=0;a<nx;a++){V*q=g+b*(nx+1)+a;stri(m,q[0],q[1],q[nx+1]);stri(m,q[1],q[nx+2],q[nx+1]);}}}
static inline f vis(const SM*m,V p,f bias){V d=sub(p,m->c);f k=m->n/(2*m->R),x=(dot(d,m->r)+m->R)*k-.5f,y=(dot(d,m->u)+m->R)*k-.5f,z=dot(d,m->w)+bias;if(x<0||y<0||x>=m->n-1||y>=m->n-1)return 1;int X=x,Y=y;f a=x-X,b=y-Y;const f*q=m->z+Y*m->n+X;return((z>q[0])*(1-a)+(z>q[1])*a)*(1-b)+((z>q[m->n])*(1-a)+(z>q[m->n+1])*a)*b;}
static void sheets(const Cam*c,V o,f jx,f jy,V cw,f fd){f F=FL;
  for(int y=0;y<W*H;y++){ZB[y]=0;GB[y].id=-1;}
  for(int i=0;i<N;i++){const Sheet*s=&P[i];if(s->s<(i<NF?.02f:.0004f))continue;V d=sub(s->p,o);f z=dot(d,cw);f e=s->s*.95f;if(z<e*1.05f+.02f&&i)continue;if(z<.02f)continue;f x=dot(d,c->r),y=dot(d,c->u);f mx=(W*.5f/F)*z*1.1f+e*1.6f,my=(H*.5f/F)*z*1.1f+e*1.6f;if(fabsf(x)>mx||fabsf(y)>my)continue;
    f px=F*s->s/z;int nx=px<9?1:px<45?2:px<250?4:i?8:20,ny=px<9?1:px<45?3:px<250?6:i?12:28;Vt g[640];f lx=dot(sub(o,c->o),c->r),ly=dot(sub(o,c->o),c->u);int bad=0;
    for(int b=0;b<=ny;b++)for(int a=0;a<=nx;a++){f u=(f)a/nx,w=(f)b/ny;V q=sub(at(s,u-.5f,(.5f-w)*SH),o);f zz=dot(q,cw);if(zz<.01f){bad=1;zz=.01f;}f iz=1/zz;/* shifted lens: the focus plane stays put */
      f X=(dot(q,c->r)*iz+lx/fd)*F+W*.5f+jx,Y=H*.5f-(dot(q,c->u)*iz+ly/fd)*F+jy;g[b*(nx+1)+a]=(Vt){X,Y,iz,u*iz,w*iz};}
    if(bad&&i)continue;f tw=i?704:3000;
    for(int b=0;b<ny;b++)for(int a=0;a<nx;a++){Vt*q=g+b*(nx+1)+a;tri(q,q+1,q+nx+1,i,tw);tri(q+1,q+nx+2,q+nx+1,i,tw);}}}
/* ---------- one frame ---------- */
static f*AC,*CO; static f rad(int b,int i){f r=0,k=1.f/b;while(i){r+=k*(i%b);i/=b;k/=b;}return r;}
static void frame(f T,f dt,int NS){
  memset(AC,0,sizeof(f)*W*H*3);memset(CO,0,sizeof(f)*W*H);heroAt((int)floorf((T-T_WRITE)*60+.01f));
  for(int k=0;k<NS;k++){f t=T+dt*(k+.5f)/NS;pose(t);SN=t>15.35f||(t>7.6f&&t<9.8f)?N:NF;Cam c=cam(t);
    f la=2*PI*rad(2,k+1),lr=sqrtf(rad(3,k+1)),A_=c.ap*c.d;V o=add(c.o,add(mul(c.r,A_*lr*cosf(la)),mul(c.u,A_*lr*sinf(la))));f jx=rad(5,k+1)-.5f,jy=rad(7,k+1)-.5f;
    f st=ss((t-8)/2.f);V L=norm(mix(v(-.55f,.42f,.62f),v(-.52f,-.62f,.62f),st));V a=norm(cross(L,v(0,0,1))),b=cross(L,a);f q=2*PI*rad(3,k+1),qr=.085f*sqrtf(rad(5,k+1));L=norm(add(L,add(mul(a,qr*cosf(q)),mul(b,qr*sinf(q)))));
    V ax=norm(add(mul(c.w,-1),v(0,0,.45f)));f cz=.06f+.94f*rad(2,k+1),ph=2*PI*fmodf((k+1)*.7548777f,1),sr=sqrtf(1-cz*cz);V a1=norm(cross(ax,fabsf(ax.x)<.8f?v(1,0,0):v(0,1,0))),b1=cross(ax,a1);V SK=add(mul(ax,cz),add(mul(a1,sr*cosf(ph)),mul(b1,sr*sinf(ph))));
    f R=fmaxf(1.0f,c.d*(PV?.42f:.72f));if(R>125)R=125;V sc=c.tg;if(t>9.9f&&t<15.4f&&R<62)R=R<16?16:R;shadow(&K_,L,sc,R);shadow(&S_,SK,sc,R*1.05f);f bk=.012f+2.6f*R/K_.n,bs=.02f+3.2f*R/S_.n;
    sheets(&c,o,jx,jy,c.w,c.d);
    V L2=norm(mix(v(.7f,.5f,.35f),v(.75f,.35f,-.1f),st));V key=mul(v(1.f,.95f,.875f),1.52f),sky=v(.225f,.25f,.335f),rim=mul(v(.10f,.16f,1.f),.75f);f spr=1/(c.d*(PV?.52f:.66f)),spm=t<T_LOGO-.4f?.30f:.62f;V spc=add(c.tg,add(mul(c.r,-.10f*c.d),mul(c.u,.08f*c.d)));
    f fl=1-ss((t-7.9f)/1.0f),wl=ss((t-T_LOGO+.42f)/.40f),WY=EC.y+6.2f;f fg0=c.d*(PV?1.05f:1.12f)+3,fg1=c.d*(PV?1.75f:2.05f)+30;f lx=dot(sub(o,c.o),c.r),ly=dot(sub(o,c.o),c.u);f cz2=c.ap*FL;
    f dim=1-.46f*ss((t-6.75f)/.45f)*(1-ss((t-7.75f)/.35f));const Tx*M1=&T1,*M2=&T2;f m1w=PV?84:144,m2w=PV?76:126,m1h=m1w*M1->l[0].h/M1->l[0].w,m2h=m2w*M2->l[0].h/M2->l[0].w,cy1=PV?6:5,cy2=PV?36:29;
    for(int y=0;y<H;y++)for(int x=0;x<W;x++){int n=y*W+x;const G*g=&GB[n];f C[3];f px=(x+.5f-W*.5f-jx)/FL-lx/c.d,py=(H*.5f-(y+.5f)+jy)/FL-ly/c.d;V ray=add(c.w,add(mul(c.r,px),mul(c.u,py)));f z;
      V bg=mul(v(.0030f,.0045f,.022f),1+.9f*(.5f-(f)y/H));
      if(g->id>=0){const Sheet*s=&P[g->id];f lx_=g->u-.5f,ly_=(.5f-g->v)*SH;V p=at(s,lx_,ly_),nn=nrm(s,lx_,ly_);f pap=1;
        if(g->id<NF){f big=FL*s->s*ZB[n];if(big>120){f am=ss((big-120)/420),fu=g->u*2.3f,fv=g->v*3.25f;fu-=floorf(fu);fv-=floorf(fv);int l0=big*2/1024>1?0:(int)(log2f(1024*2.3f/big)+.3f);if(l0<0)l0=0;f h0=tex1(&FIB,fu,fv,l0),hx=tex1(&FIB,fu+.0016f*(1<<l0),fv,l0),hy=tex1(&FIB,fu,fv+.0016f*(1<<l0),l0);if(hx==0)hx=h0;if(hy==0)hy=h0;nn=norm(add(nn,add(mul(s->X,(hx-h0)*.55f*am),mul(s->Y,(h0-hy)*.55f*am))));pap*=1+(h0-.5f)*.085f*am;}
          if(big>26&&(!g->id||D[g->id].r3>.66f)){f sg=g->v<.337f?.05f:g->v<.660f?-.05f:.05f;for(int j=0;j<2;j++){f dv=(g->v-(j?.660f:.337f))/.0055f;if(fabsf(dv)<4){f e=expf(-dv*dv);sg+=(dv>0?-.34f:.34f)*e*(j?-1:1);pap*=1-.05f*e;}}nn=norm(add(nn,mul(s->Y,g->id?sg:sg*.7f)));}
          f ed=fminf(fminf(g->u,1-g->u),fminf(g->v,1-g->v)*SH);pap*=.86f+.14f*ss(ed/.006f);}z=1/ZB[n];int back=dot(nn,ray)>0;V fn=back?mul(nn,-1):nn;f al[3];
        if(back){V bc=s->back;if(s->paint1>0){f mu=((D[g->id].home.x-lx_)/m1w)+.5f,mv=.5f-(D[g->id].home.y+ly_-cy1)/m1h;f e=tex1(M1,mu,mv,(int)lroundf(log2f(M1->l[0].w/m1w*z/FL+1)-.3f));bc=mix(bc,mix(s->back,v(1,1,1),e),s->paint1);}if(s->paint3>0){f qx=p.x-EC.x,qz=p.z-EC.z,w3=PV?112:92,h3=w3/10,z3=PV?-33:-25,w4=PV?46:34,h4=w4*260/900,z4=PV?-51:-38;f e=tex1(&T3,(qx/w3)+.5f,.5f-(qz-z3)/h3,(int)lroundf(log2f(2600/w3*z/FL+.01f)))+tex1(&T4,(qx/w4)+.5f,.5f-(qz-z4)/h4,(int)lroundf(log2f(900/w4*z/FL+.01f)));bc=mix(bc,v(1.06f,1.06f,1.06f),cl(e));}al[0]=bc.x*.9f;al[1]=bc.y*.9f;al[2]=bc.z*.9f;}
        else{tex3(g->id?&CV[D[g->id].cv]:&HERO,g->u,g->v,g->lod,al);if(s->hl>0){const f*rc=RC[g->id?D[g->id].cv:NCV];f h=0;for(int j=0;j<2;j++){const f*q=rc+j*4;f x0=q[0]-.008f,x1=q[2]+.008f,pr=cl(s->hl*2-j),m_=(q[1]+q[3])*.5f,hh=(q[3]-q[1])*.47f;if(g->u>x0&&g->u<x0+(x1-x0)*pr&&fabsf(g->v-m_)<hh)h=1;}if(h>0){al[0]*=LIME.x;al[1]*=LIME.y;al[2]*=LIME.z;}}
          al[0]*=.9f*s->mul.x;al[1]*=.9f*s->mul.y;al[2]*=.9f*s->mul.z;
          if(s->paint2>0){f mu=((D[g->id].home.x+lx_)/m2w)+.5f,mv=.5f-(D[g->id].home.y+ly_-cy2)/m2h;f e=tex1(M2,mu,mv,(int)lroundf(log2f(M2->l[0].w/m2w*z/FL+1)-.3f));V fc=mul(mix(LIME,INK,e),.9f);al[0]=lerp(al[0],fc.x,s->paint2);al[1]=lerp(al[1],fc.y,s->paint2);al[2]=lerp(al[2],fc.z,s->paint2);}
          if(s->tint>0){al[0]=lerp(al[0],s->front.x,s->tint);al[1]=lerp(al[1],s->front.y,s->tint);al[2]=lerp(al[2],s->front.z,s->tint);}}
        for(int j=0;j<3;j++)al[j]*=pap;
        f nl=dot(fn,L),vk=vis(&K_,add(p,mul(nl>0?fn:mul(fn,-1),bk*.7f)),bk),kd=(nl>0?nl:-nl*.30f)*vk;f ns=dot(fn,SK),sk=ns>0?2*ns*vis(&S_,add(p,mul(fn,bs*.7f)),bs):0;f nr=dot(fn,L2),rd_=nr>0?nr:-nr*.25f;V dp=sub(p,spc);f sf=spm+(1-spm)*expf(-dot(dp,dp)*spr*spr);sf*=g->id?dim:1.15f;if(t>4.05f&&t<5.9f){f e=(p.x*.85f+p.y*.5f-lerp(-125,125,(t-4.05f)/1.75f))/13;sf*=1+.55f*expf(-e*e);}kd*=sf*1.12f;sk*=.4f+.6f*sf;
        V hv=norm(sub(L,norm(ray)));f sp=powf(cl(dot(fn,hv)),30)*.030f*vk*sf*(nl>0);
        C[0]=al[0]*(key.x*kd+sky.x*sk+rim.x*rd_)+sp;C[1]=al[1]*(key.y*kd+sky.y*sk+rim.y*rd_)+sp;C[2]=al[2]*(key.z*kd+sky.z*sk+rim.z*rd_)+sp;
        if(g->id>=SN){C[0]=al[0]*.95f;C[1]=al[1]*.92f;C[2]=al[2]*.92f;}
        f fo=fl*ss((z-fg0)/(fg1-fg0));C[0]=lerp(C[0],bg.x,fo);C[1]=lerp(C[1],bg.y,fo);C[2]=lerp(C[2],bg.z,fo);
      }else{C[0]=bg.x;C[1]=bg.y;C[2]=bg.z;z=1e4f;
        if(fl>0&&ray.z<-.01f){z=-o.z/ray.z;V p=add(o,mul(ray,z));f sk=2*fmaxf(SK.z,0)*vis(&S_,p,bs),kd=L.z*vis(&K_,p,bk),fo=1-fl*(1-ss((z-fg0)/(fg1-fg0)));V al=v(.010f,.014f,.05f);C[0]=lerp(al.x*(2*kd+.5f*sk),C[0],fo);C[1]=lerp(al.y*(2*kd+.5f*sk),C[1],fo);C[2]=lerp(al.z*(2*kd+.5f*sk),C[2],fo);}
        else if(wl>0&&ray.y>.05f){z=(WY-o.y)/ray.y;V p=add(o,mul(ray,z));f nl=-L.y,kd=nl*vis(&K_,p,bk),sk=SK.y<0?-2*SK.y*vis(&S_,p,bs):0;V al=COB;f qx=p.x-EC.x,qz=p.z-EC.z;f fall=1.12f-.30f*cl(hypotf(qx/110,(qz-10)/(PV?170:90)));al=mul(al,fall*.9f);C[0]=lerp(C[0],al.x*(key.x*kd+sky.x*sk),wl);C[1]=lerp(C[1],al.y*(key.y*kd+sky.y*sk),wl);C[2]=lerp(C[2],al.z*(key.z*kd+sky.z*sk*1.2f),wl);}}
      for(int j=0;j<3;j++)AC[n*3+j]+=C[j]>4?4:C[j];CO[n]+=fminf(cz2*fabsf(1-c.d/z),60);}
  }
  f in=1.f/NS;for(int i=0;i<W*H*3;i++)AC[i]*=in;for(int i=0;i<W*H;i++)CO[i]*=in;
}
static f*T0,*B1,*B2;
static void finish(int fr,int NS,uint8_t*out){
  /* close the gaps between lens samples */
  f g=1.15f/sqrtf(NS);memcpy(T0,AC,sizeof(f)*W*H*3);for(int y=0;y<H;y++)for(int x=0;x<W;x++){f r=CO[y*W+x]*g;if(r<.7f)continue;if(r>9)r=9;f s[3]={0},w=0;for(int k=0;k<14;k++){f a=k*2.39996f,d=r*sqrtf((k+.5f)/14);int X=x+(int)lroundf(d*cosf(a)),Y=y+(int)lroundf(d*sinf(a));if(X<0||Y<0||X>=W||Y>=H)continue;f q=CO[Y*W+X]*g>=d*.6f?1:.08f;for(int j=0;j<3;j++)s[j]+=T0[(Y*W+X)*3+j]*q;w+=q;}if(w>.5f)for(int j=0;j<3;j++)AC[(y*W+x)*3+j]=s[j]/w;}
  /* glow, at quarter size */
  int w=W/4,h=H/4;for(int y=0;y<h;y++)for(int x=0;x<w;x++)for(int j=0;j<3;j++){f s=0;for(int b=0;b<4;b++)for(int a=0;a<4;a++)s+=AC[((y*4+b)*W+x*4+a)*3+j];B1[(y*w+x)*3+j]=s/16;}
  int R=H>W?W/60:H/60;for(int p=0;p<3;p++){for(int y=0;y<h;y++)for(int j=0;j<3;j++){f s=0;for(int i=-R;i<=R;i++)s+=B1[(y*w+(i<0?0:i))*3+j];for(int x=0;x<w;x++){B2[(y*w+x)*3+j]=s/(2*R+1);int a=x+R+1,b=x-R;s+=B1[(y*w+(a>=w?w-1:a))*3+j]-B1[(y*w+(b<0?0:b))*3+j];}}
    for(int x=0;x<w;x++)for(int j=0;j<3;j++){f s=0;for(int i=-R;i<=R;i++)s+=B2[((i<0?0:i)*w+x)*3+j];for(int y=0;y<h;y++){B1[(y*w+x)*3+j]=s/(2*R+1);int a=y+R+1,b=y-R;s+=B2[((a>=h?h-1:a)*w+x)*3+j]-B2[((b<0?0:b)*w+x)*3+j];}}}
  uint32_t q=fr*7919u+17;for(int y=0;y<H;y++)for(int x=0;x<W;x++){f dx=(x-W*.5f)/W,dy=(y-H*.5f)/H,vg=1-.62f*(dx*dx+dy*dy)*(dx*dx+dy*dy)*4;f bx=fminf(fmaxf((x-1.5f)/4,0),w-1.01f),by=fminf(fmaxf((y-1.5f)/4,0),h-1.01f);int X=bx,Y=by;f a=bx-X,b=by-Y;q^=q<<13;q^=q>>17;q^=q<<5;f gr=((q>>8)/16777216.f-.5f);
    for(int j=0;j<3;j++){const f*m=B1+(Y*w+X)*3+j;f gl=(m[0]*(1-a)+m[3]*a)*(1-b)+(m[w*3]*(1-a)+m[w*3+3]*a)*b;f c=(AC[(y*W+x)*3+j]*.965f+gl*.055f)*vg;c=c<.62f?c:.62f+.38f*(1-expf(-(c-.62f)/.38f));f e=c<=.0031308f?c*12.92f:1.055f*powf(c,1/2.4f)-.055f;e+=gr*.013f;e=cl(e);out[(y*W+x)*3+j]=(uint8_t)(e*255+.5f);}}
}
int main(int n,char**a){DIR_=a[1];W=atoi(a[2]);H=atoi(a[3]);f fps=atof(a[4]);int NS=atoi(a[5]),f0=atoi(a[6]),f1=atoi(a[7]),st=atoi(a[8]);PV=H>W;A=(f)W/H;FL=1.5f*H;
  for(int i=0;i<256;i++){f c=i/255.f;LIN[i]=c<=.04045f?c/12.92f:powf((c+.055f)/1.055f,2.4f);}
  for(int k=0;k<NCV;k++){char b[32];snprintf(b,32,"cv%d.raw",k);CV[k]=mk(rd(DIR_,b,704*1000*3),704,1000,3);}HERO=mk(rd(DIR_,"hero.raw",3000*4242*3),3000,4242,3);
  T1=PV?mk(rd(DIR_,"t1v.raw",2000*1350),2000,1350,1):mk(rd(DIR_,"t1.raw",2600*900),2600,900,1);T2=PV?mk(rd(DIR_,"t2v.raw",1700*1350),1700,1350,1):mk(rd(DIR_,"t2.raw",2400*900),2400,900,1);T3=mk(rd(DIR_,"t3.raw",2600*260),2600,260,1);T4=mk(rd(DIR_,"t4.raw",900*260),900,260,1);
  {uint8_t*p=rd(DIR_,"rects.raw",sizeof RC);memcpy(RC,p,sizeof RC);
    f*h=calloc(1<<20,4);for(int i=0;i<52000;i++){f x=rnd()*1024,y=rnd()*1024,an=rnd()*6.2832f,L=6+34*rnd()*rnd(),am=rnd()-.5f,cv=(rnd()-.5f)*.08f;for(f s=0;s<L;s+=.7f){int X=(int)x&1023,Y=(int)y&1023;h[Y*1024+X]+=am;x+=cosf(an)*.7f;y+=sinf(an)*.7f;an+=cv;}}
    uint8_t*u=malloc(1<<20);for(int y=0;y<1024;y++)for(int x=0;x<1024;x++){f s=0;for(int b=-1;b<2;b++)for(int a=-1;a<2;a++)s+=h[((y+b)&1023)*1024+((x+a)&1023)]*(a||b?1:2);s=.5f+s*.042f;u[y*1024+x]=(uint8_t)(cl(s)*255);}free(h);FIB=mk(u,1024,1024,1);}
  qFace=qa(v(1,0,0),PI/2);seed();ZB=malloc(sizeof(f)*W*H);GB=malloc(sizeof(G)*W*H);AC=malloc(sizeof(f)*W*H*3);CO=malloc(sizeof(f)*W*H);T0=malloc(sizeof(f)*W*H*3);B1=malloc(sizeof(f)*W*H);B2=malloc(sizeof(f)*W*H);
  int sm=(W<H?W:H)>=1000?1536:768;K_.n=sm;S_.n=sm/2;K_.z=malloc(sizeof(f)*sm*sm);S_.z=malloc(sizeof(f)*sm*sm/4);uint8_t*o=malloc(W*H*3);
  for(int i=f0;i<f1;i+=st){f T=i/fps;int ns=NS;if(n>9&&atoi(a[9])){if((T>.95f&&T<3.6f)||(T>7.2f&&T<10.4f)||(T>11.2f&&T<12.4f)||(T>14.8f&&T<16.4f))ns=NS*3/2;}frame(T,.8f/60,ns);finish(i,ns,o);fwrite(o,1,W*H*3,stdout);}return 0;}
