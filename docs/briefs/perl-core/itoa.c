#include <stdio.h>
#include <stdint.h>
#include <inttypes.h>
#include <string.h>
#include <time.h>
static const char pairs[201] =
"00010203040506070809101112131415161718192021222324252627282930313233343536373839"
"40414243444546474849505152535455565758596061626364656667686970717273747576777879"
"8081828384858687888990919293949596979899";
// digits written backwards from the end of buf, then moved to the front
static int fmt_int(int64_t v, char buf[32]) {
    char tmp[24]; char *e = tmp + sizeof tmp, *p = e;
    uint64_t u = v < 0 ? 0 - (uint64_t)v : (uint64_t)v;
    while (u >= 100) { unsigned r = (unsigned)(u % 100); u /= 100; p -= 2; memcpy(p, pairs + 2*r, 2); }
    if (u < 10) *--p = (char)('0' + u); else { p -= 2; memcpy(p, pairs + 2*u, 2); }
    if (v < 0) *--p = '-';
    int n = (int)(e - p); memcpy(buf, p, n); buf[n] = 0; return n;
}
static double now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec+t.tv_nsec*1e-9;}
int main(void){
    char a[32], b[32]; uint64_t sum=0; int64_t N=20000000;
    // check equality over a spread of values
    int64_t probes[] = {0,1,-1,9,10,99,100,-100,12345,INT64_MAX,INT64_MIN,INT64_MIN+1,1000000000000000000LL,-999999999999999999LL};
    for (unsigned k=0;k<sizeof probes/sizeof*probes;k++){ snprintf(a,32,"%" PRId64,probes[k]); fmt_int(probes[k],b); if(strcmp(a,b)){printf("MISMATCH %s %s\n",a,b);return 1;} }
    uint64_t x=88172645463325252ULL;
    for (int64_t i=0;i<N;i++){ x^=x<<13;x^=x>>7;x^=x<<17; int64_t v=(int64_t)x>>(x&63); snprintf(a,32,"%" PRId64,v); fmt_int(v,b); if(strcmp(a,b)){printf("MISMATCH %s %s\n",a,b);return 1;} }
    printf("random check of %lld values: equal\n",(long long)N);
    double t0=now(); for (int64_t i=0;i<N;i++) sum+=snprintf(a,32,"%" PRId64,i*7%100000); double t1=now();
    for (int64_t i=0;i<N;i++) sum+=fmt_int(i*7%100000,a); double t2=now();
    printf("5-digit ints, %lld each: snprintf %.1f ns, pair table %.1f ns (%.1fx) [%llu]\n",(long long)N,(t1-t0)/N*1e9,(t2-t1)/N*1e9,(t1-t0)/(t2-t1),(unsigned long long)sum);
    t0=now(); for (int64_t i=0;i<N;i++) sum+=snprintf(a,32,"%" PRId64,i*1000003); t1=now();
    for (int64_t i=0;i<N;i++) sum+=fmt_int(i*1000003,a); t2=now();
    printf("~13-digit ints: snprintf %.1f ns, pair table %.1f ns (%.1fx)\n",(t1-t0)/N*1e9,(t2-t1)/N*1e9,(t1-t0)/(t2-t1));
    return 0;
}
