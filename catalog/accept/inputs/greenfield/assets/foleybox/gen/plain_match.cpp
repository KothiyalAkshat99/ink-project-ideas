// A second `foley match`, written from docs/patch, docs/sounds and docs/match alone, to see whether the limits are fair: what one would write first.
// Its own sound (another release, another filter, another noise) and its own search: throw dice for a fifth of the budget, then change one number after the other of the best, larger steps first.
// Shares no code with foley.cpp.   g++ -O2 -o plain_match gen/plain_match.cpp;  plain_match TARGET.wav EVALS SEED RELEASE(1 straight, 2 square, 3 exponential) [dice]
#include <cmath>
#include <complex>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <random>
#include <string>
#include <vector>
using namespace std; typedef vector<double> Wave;
struct Field { const char* name; double lo, hi; bool ratio; };
static const Field F[] = {{"wave", 0, 4, 0}, {"freq", 20, 15000, 1}, {"attack", 1, 5000, 1}, {"hold", 1, 5000, 1}, {"release", 1, 5000, 1}, {"start", 0, 5000, 0}, {"gain", 1, 100, 1}, {"grain", 1, 64, 1}, {"low", 20, 15000, 1}, {"high", 20, 15000, 1}, {"to", 20, 15000, 1}, {"glide", 1, 5000, 1}};
enum { WAVE, FREQ, ATT, HOLD, REL, START, GAIN, GRAIN, LOW, HIGH, TO, GLIDE, NF };
struct Layer { double v[NF]; }; typedef vector<Layer> Patch; static int fall = 2;

static void add(Wave& out, const Layer& l, int which) {
    int a = lround(l.v[ATT]) * 32, h = lround(l.v[HOLD]) * 32, r = lround(l.v[REL]) * 32, s = lround(l.v[START]) * 32, n = a + h + r, w = lround(l.v[WAVE]), g = max(1l, lround(l.v[GRAIN])); if ((int)out.size() < s + n) out.resize(s + n);
    minstd_rand z(77 + which); uniform_real_distribution<double> u(-1, 1); double ph = 0, held = 0, y = 0, slow = 0, kl = 1 - exp(-2 * M_PI * l.v[LOW] / 32000), kh = 1 - exp(-2 * M_PI * l.v[HIGH] / 32000), glide = l.v[GLIDE] * 32;
    for (int i = 0; i < n; i++) {
        double f = i < glide ? l.v[FREQ] + (l.v[TO] - l.v[FREQ]) * i / glide : l.v[TO], x; if (w == 4) { if (i % g == 0) held = u(z); x = held; } else { x = w == 0 ? sin(2 * M_PI * ph) : w == 1 ? (ph < .25 ? 4 * ph : ph < .75 ? 2 - 4 * ph : 4 * ph - 4) : w == 2 ? 2 * ph - 1 : ph < .5 ? 1 : -1; ph += f / 32000; ph -= floor(ph); }
        if (l.v[LOW] < 14900) { y += kl * (x - y); x = y; } if (l.v[HIGH] > 21) { slow += kh * (x - slow); x -= slow; }
        double q = i < a ? (double)i / a : i < a + h ? 1 : 1 - (double)(i - a - h) / r; if (i >= a + h) q = fall == 1 ? q : fall == 2 ? q * q : (exp(5 * (q - 1)) - exp(-5.)) / (1 - exp(-5.));
        out[s + i] += x * q * l.v[GAIN] / 100;
    }
}
static Wave sound(const Patch& p) { Wave o; for (size_t i = 0; i < p.size(); i++) add(o, p[i], i); for (double& x : o) x = floor(max(-1., min(1., x)) * 32767) / 32768; return o; }
typedef complex<double> Z;
static void fft(vector<Z>& a) { size_t n = a.size(); for (size_t i = 1, j = 0; i < n; i++) { size_t b = n >> 1; for (; j & b; b >>= 1) j ^= b; j ^= b; if (i < j) swap(a[i], a[j]); } for (size_t m = 2; m <= n; m *= 2) { Z s = polar(1., -2 * M_PI / m); for (size_t i = 0; i < n; i += m) { Z w = 1; for (size_t k = 0; k < m / 2; k++) { Z u = a[i + k], v = a[i + k + m / 2] * w; a[i + k] = u + v; a[i + k + m / 2] = u - v; w *= s; } } } }
static vector<double> bands(const Wave& d, size_t frames) { static const int e[] = {1, 4, 7, 13, 26, 51, 103, 205, 410}; vector<double> o; for (size_t f = 0; f < frames; f++) { vector<Z> a(1024); bool any = false; for (size_t i = 0; i < 1024 && f * 512 + i < d.size(); i++) a[i] = d[f * 512 + i], any |= d[f * 512 + i] != 0; if (any) fft(a); for (int b = 0; b < 8; b++) { double s = 0; for (int k = e[b]; k < e[b + 1]; k++) s += norm(a[k]); o.push_back(10 * log10(s / 1024 + 1e-6)); } } return o; }
static double distance_(const Wave& a, const Wave& b) { size_t n = max((a.size() + 511) / 512, (b.size() + 511) / 512); auto x = bands(a, n), y = bands(b, n); double s = 0; for (size_t i = 0; i < x.size(); i++) s += fabs(x[i] - y[i]); return s / x.size(); }

int main(int c, char** v) {
    FILE* f = fopen(v[1], "rb"); fseek(f, 44, SEEK_SET); Wave t; int16_t q; while (fread(&q, 2, 1, f) == 1) t.push_back(q / 32768.); int budget = atoi(v[2]), used = 0; mt19937 r(atoi(v[3])); fall = atoi(v[4]); bool dice = c > 5; double ms = t.size() / 32.;
    uniform_real_distribution<double> u(0, 1); auto ratio = [&](double a, double b) { return a * pow(b / a, u(r)); };
    auto one = [&] { Layer l; l.v[WAVE] = floor(u(r) * 5); l.v[FREQ] = ratio(50, 8000); l.v[TO] = u(r) < .5 ? l.v[FREQ] : ratio(50, 8000); l.v[GLIDE] = ratio(1, ms); l.v[ATT] = ratio(1, ms / 3 + 1); l.v[HOLD] = ratio(1, ms / 2 + 1); l.v[REL] = ratio(5, ms); l.v[START] = u(r) < .6 ? 0 : u(r) * ms * .8; l.v[GAIN] = ratio(5, 100); l.v[GRAIN] = u(r) < .5 ? 1 : ratio(1, 64); l.v[LOW] = u(r) < .5 ? 15000 : ratio(100, 15000); l.v[HIGH] = u(r) < .5 ? 20 : ratio(20, 6000); return l; };
    auto judge = [&](const Patch& p) { used++; return distance_(sound(p), t); }; Patch best; double d = 1e9;
    auto tryit = [&](const Patch& p) { if (used >= budget) return false; double e = judge(p); if (e < d) { d = e; best = p; return true; } return false; };
    while (used < (dice ? budget : budget / 5)) { Patch p(1 + (u(r) < .5)); for (auto& l : p) l = one(); tryit(p); }
    double step = 1;
    while (used < budget) {
        bool any = false;
        for (size_t i = 0; i < best.size(); i++) for (int k = 0; k < NF && used < budget; k++) {
            if (k == WAVE) { if (step == 1) for (int w = 0; w < 5; w++) { Patch p = best; p[i].v[WAVE] = w; any |= tryit(p); } continue; }
            if ((k == GRAIN) != (best[i].v[WAVE] == 4) && (k == GRAIN || k == FREQ || k == TO || k == GLIDE)) continue;      // does nothing here
            for (int s : {1, -1}) { Patch p = best; double& x = p[i].v[k]; double old = x; x = F[k].ratio ? x * pow(4, s * step) : x + s * step * ms / 4; x = max(F[k].lo, min(F[k].hi, x)); if (k == FREQ && p[i].v[TO] == old) p[i].v[TO] = x; if (x != old && tryit(p)) { any = true; break; } }
        }
        if (!any) step /= 2;
        if (step < .05) { step = 1; if (best.size() < 4) for (int n = 0; n < budget / 15; n++) { Patch p = best; p.push_back(one()); if (tryit(p)) break; } }
    }
    for (auto& l : best) for (int k = 0; k < NF; k++) l.v[k] = round(l.v[k]);
    printf("%.2f evals %d layers %zu\n", distance_(sound(best), t), used, best.size());
}
