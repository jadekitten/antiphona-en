/* OOCH (clsOOLZSS) codec. Format: header (u16 size @6, 0x800 or 0x40); u32 comp_size @8, u32 raw_size @0xC.
   Bitstream MSB-first at 0x800: flag 0 -> 8-bit literal; flag 1 -> 8-bit distance, 8-bit length.
   usage: ooch d in out | ooch c in out [template_header] */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
static uint8_t *rf(const char *p, long *n){FILE*f=fopen(p,"rb");if(!f){perror(p);exit(1);}fseek(f,0,2);*n=ftell(f);fseek(f,0,0);uint8_t*b=malloc(*n+16);fread(b,1,*n,f);fclose(f);return b;}
static void wf(const char*p,const uint8_t*b,long n){FILE*f=fopen(p,"wb");if(!f){perror(p);exit(1);}fwrite(b,1,n,f);fclose(f);}
static uint32_t rd32(const uint8_t*p){return p[0]|p[1]<<8|p[2]<<16|(uint32_t)p[3]<<24;}
static void wr32(uint8_t*p,uint32_t v){p[0]=v;p[1]=v>>8;p[2]=v>>16;p[3]=v>>24;}
int main(int argc,char**argv){
  if(argc<4){fprintf(stderr,"usage\n");return 2;}
  long n; uint8_t*d=rf(argv[2],&n);
  if(argv[1][0]=='d'){
    if(memcmp(d,"OOCH",4)){fprintf(stderr,"not OOCH\n");return 1;}
    uint32_t comp=rd32(d+8),size=rd32(d+12); uint32_t hs=d[6]|d[7]<<8; const uint8_t*s=d+hs; uint64_t pos=0,nb=(uint64_t)comp*8;
    uint8_t*o=malloc(size+256); uint32_t op=0;
#define BIT() ((s[pos>>3]>>(7-(pos&7)))&1)
    while(op<size){
      if(pos+9>nb+8){fprintf(stderr,"overrun\n");return 1;}
      int f=BIT();pos++;
      if(!f){int v=0;for(int i=0;i<8;i++){v=(v<<1)|BIT();pos++;}o[op++]=v;}
      else{int a=0,l=0;for(int i=0;i<8;i++){a=(a<<1)|BIT();pos++;}for(int i=0;i<8;i++){l=(l<<1)|BIT();pos++;}
        if(a==0||(uint32_t)a>op){fprintf(stderr,"bad dist %d at %u\n",a,op);return 1;}
        for(int k=0;k<l;k++){o[op]=o[op-a];op++;}}
    }
    wf(argv[3],o,size); return 0;
  } else {
    /* compressor: greedy LZ, distance 1..255, length 3..255 */
    uint8_t*o=calloc(0x800+n*9/8+64,1);
    if(argc>4){long hn;uint8_t*h=rf(argv[4],&hn);uint32_t th=h[6]|h[7]<<8;memcpy(o,h,th);} else {memcpy(o,"OOCH\x02\x00\x00\x08",8);
      uint8_t t[]={0x18,0,0x1c,0,1,0,0,0,0,0,0,0,0x20,0,0,0,8,0,0,0,8,0,0,0};memcpy(o+0x10,t,sizeof t);}
    uint32_t hs=o[6]|o[7]<<8; uint8_t*s=o+hs; uint64_t pos=0;
#define PUT(v,k) do{for(int _i=(k)-1;_i>=0;_i--){if(((v)>>_i)&1)s[pos>>3]|=0x80>>(pos&7);pos++;}}while(0)
    long i=0;
    /* optimal parse (shortest bit cost) via backward DP over best match per position */
    int *ml=malloc(sizeof(int)*(n+1)),*md=malloc(sizeof(int)*(n+1));
    for(long p=0;p<n;p++){int bl=0,bd=0;long maxl=n-p;if(maxl>255)maxl=255;
      for(int dd=1;dd<=255&&dd<=p;dd++){const uint8_t*a=d+p,*b=d+p-dd;int l=0;while(l<maxl&&a[l]==b[l])l++;if(l>bl){bl=l;bd=dd;if(l==maxl)break;}}
      ml[p]=bl;md[p]=bd;}
    uint64_t *cost=malloc(sizeof(uint64_t)*(n+1)); int *ch=malloc(sizeof(int)*(n+1)); cost[n]=0;
    for(long p=n-1;p>=0;p--){cost[p]=9+cost[p+1];ch[p]=0;
      for(int l=3;l<=ml[p];l++){uint64_t c=17+cost[p+l];if(c<cost[p]){cost[p]=c;ch[p]=l;}}}
    while(i<n){ if(ch[i]){PUT(1,1);PUT(md[i],8);PUT(ch[i],8);i+=ch[i];} else {PUT(0,1);PUT(d[i],8);i++;} }
    uint32_t comp=(uint32_t)((pos+7)/8); wr32(o+8,comp); wr32(o+12,(uint32_t)n);
    wf(argv[3],o,hs+comp); return 0;
  }
}
