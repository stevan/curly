#include <stdio.h>
#include <stdint.h>
#include <inttypes.h>
#include <string.h>
#include <time.h>
static const char pairs[201] =
"00010203040506070809101112131415161718192021222324252627282930313233343536373839"
"40414243444546474849505152535455565758596061626364656667686970717273747576777879"
"8081828384858687888990919293949596979899";
static int fmt_int(int64_t v, char *buf) {
    uint64_t u = v < 0 ? 0 - (uint64_t)v : (uint64_t)v;
    int neg = v < 0, n = 1;
    for (uint64_t t = u; t >= 10; t /= 10) n++;
    char *p = buf + neg + n; *p = 0;
    while (u >= 100) { unsigned r = (unsigned)(u % 100); u /= 100; p -= 2; p[0]=pairs[2*r]; p[1]=pairs[2*r+1]; }
    if (u < 10) *--p = (char)('0' + u); else { p -= 2; p[0]=pairs[2*u]; p[1]=pairs[2*u+1]; }
    if (neg) buf[0] = '-';
    return neg + n;
}
static double now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec+t.tv_nsec*1e-9;}
int main(void){
    char a[32], b[32]; uint64_t sum=0; int64_t N=20000000;
    uint64_t x=88172645463325252ULL;
    for (int64_t i=0;i<N;i++){ x^=x<<13;x^=x>>7;x^=x<<17; int64_t v=(int64_t)x>>(x&63); snprintf(a,32,"%" PRId64,v); fmt_int(v,b); if(strcmp(a,b)){printf("MISMATCH %s %s\n",a,b);return 1;} }
    int64_t e[]={INT64_MIN,INT64_MAX,0,-1}; for(int k=0;k<4;k++){snprintf(a,32,"%" PRId64,e[k]); fmt_int(e[k],b); if(strcmp(a,b)){printf("MISMATCH %s %s\n",a,b);return 1;}}
    double t0=now(); for (int64_t i=0;i<N;i++) sum+=snprintf(a,32,"%" PRId64,i*7%100000); double t1=now();
    for (int64_t i=0;i<N;i++) sum+=fmt_int(i*7%100000,a); double t2=now();
    for (int64_t i=0;i<N;i++) sum+=i*7%100000+a[0]; double t3=now();
    printf("5-digit: snprintf %.1f ns, table %.1f ns, loop alone %.1f ns [%llu]\n",(t1-t0)/N*1e9,(t2-t1)/N*1e9,(t3-t2)/N*1e9,(unsigned long long)sum);
    return 0;
}
