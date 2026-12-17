// refnet: reference trainer used to make the old model in samples/old and to prove that every bound in the checks is
// reachable. Not shown to anyone who builds the product. g++ -O2 -std=c++20 -pthread gen/refnet.cpp -o sproutnet
// BAD=<name> in the environment switches on one deliberate mistake (the checks must catch it).
#include <algorithm>
#include <atomic>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iostream>
#include <map>
#include <sstream>
#include <string>
#include <thread>
#include <vector>
#include <unistd.h>
using namespace std; using F = vector<float>; using u64 = uint64_t;
static string BAD = getenv("BAD") ? getenv("BAD") : "";
static bool bad(const char* s) { return BAD == s; }
[[noreturn]] static void die(const string& m) { cerr << "sproutnet: " << m << "\n"; exit(2); }
static string slurp(const string& p) { ifstream f(p, ios::binary); if (!f) die("cannot open " + p); stringstream s; s << f.rdbuf(); return s.str(); }
static uint32_t crc(const string& s) { uint32_t c = ~0u; for (unsigned char b : s) { c ^= b; for (int k = 0; k < 8; k++) c = c >> 1 ^ (0xEDB88320u & -(c & 1)); } return ~c; }
struct Rng { u64 s; u64 next() { u64 z = (s += 0x9E3779B97F4A7C15ull); z = (z ^ z >> 30) * 0xBF58476D1CE4E5B9ull; z = (z ^ z >> 27) * 0x94D049BB133111EBull; return z ^ z >> 31; } double u() { return (next() >> 11) * 0x1p-53; } };

struct Layer { int line = 0; char kind = 0; int T, D, K, C, To; bool relu; F w, b; size_t out() const { return (size_t)To * C; } size_t in() const { return (size_t)T * D; } };
struct Net { int T = 0, D = 1; vector<Layer> L; vector<string> labels, recipe; };
static void dims(Net& n) { int T = n.T, D = n.D; for (auto& l : n.L) { l.T = T; l.D = D; if (l.kind == 'p') { l.To = T / l.K; l.C = D; } else { if (l.kind == 'd') l.K = T; l.To = T - l.K + 1; } if (l.To < 1) die("line " + to_string(l.line) + ": the layer is wider than the " + to_string(T) + " steps that come into it"); T = l.To; D = l.C; } }
static Net readNet(const string& p) {
  Net n; stringstream f(slurp(p)); string ln; int no = 0;
  while (getline(f, ln)) { no++; ln = ln.substr(0, ln.find('#')); stringstream s(ln); string a, x, r; if (!(s >> a)) continue;
    auto err = [&](string m) { die(p + ":" + to_string(no) + ": " + m); };
    Layer l{}; if (a == "input") { if (!(s >> n.T)) err("input needs a number"); if (s >> x) { if (x != "x" || !(s >> n.D)) err("write: input STEPS x NUMBERS"); } continue; }
    if (!n.T) err("the first line must be input");
    if (a == "dense") { l.kind = 'd'; if (!(s >> l.C)) err("dense needs a number"); } else if (a == "conv") { l.kind = 'c'; if (!(s >> l.C >> l.K)) err("conv needs two numbers"); } else if (a == "pool") { l.kind = 'p'; if (!(s >> l.K)) err("pool needs a number"); } else err("unknown layer '" + a + "'");
    if (s >> r) { if (r == "relu") l.relu = true; else err("unknown word '" + r + "'"); } l.line = no; n.L.push_back(l); }
  dims(n); return n; }
static string hexf(double v) { char b[64]; snprintf(b, 64, "%a", v); return b; }
static void writeModel(const Net& n, const string& p) {
  string o = "sproutnet-model 1\nlabels " + to_string(n.labels.size()) + "\n"; for (auto& l : n.labels) o += l + "\n";
  o += "input " + to_string(n.T) + " x " + to_string(n.D) + "\nlayers " + to_string(n.L.size()) + "\n";
  for (auto& l : n.L) { if (l.kind == 'p') { o += "pool " + to_string(l.K) + "\n"; continue; }
    o += (l.kind == 'd' ? "dense " + to_string(l.C) : "conv " + to_string(l.C) + " " + to_string(l.K)) + (l.relu ? " relu\n" : "\n"); int m = l.K * l.D;
    for (int c = 0; c < l.C; c++) { for (int i = 0; i < m; i++) o += hexf(l.w[(size_t)c * m + i]) + " "; o += "b " + hexf(l.b[c]) + "\n"; } }
  o += "recipe " + to_string(n.recipe.size()) + "\n"; for (auto& r : n.recipe) o += r + "\n"; o += "end\n";
  ofstream f(p, ios::binary); f << o; if (!f) die("cannot write " + p); }
static Net readModel(const string& p) {
  stringstream f(slurp(p)); string a, b, x, ln; int k, nl; Net n; f >> a >> b; if (a != "sproutnet-model") die(p + " is not a model"); f >> a >> k; getline(f, ln); while (k--) { getline(f, ln); n.labels.push_back(ln); }
  f >> a >> n.T >> x >> n.D >> a >> nl; getline(f, ln); vector<streampos> at;
  while (nl--) { getline(f, ln); stringstream s(ln); Layer l{}; string t, r; s >> t; l.kind = t[0]; if (t == "dense") s >> l.C; else if (t == "conv") s >> l.C >> l.K; else s >> l.K; if (s >> r) l.relu = true; n.L.push_back(l); dims(n); Layer& q = n.L.back(); if (q.kind == 'p') continue; int m = q.K * q.D; q.w.resize((size_t)m * q.C); q.b.resize(q.C); for (int c = 0; c < q.C; c++) { for (int i = 0; i < m; i++) { f >> a; q.w[(size_t)c * m + i] = strtof(a.c_str(), 0); } f >> a >> a; q.b[c] = strtof(a.c_str(), 0); } getline(f, ln); }
  f >> a >> k; getline(f, ln); while (k--) { getline(f, ln); n.recipe.push_back(ln); } return n; }
struct Data { vector<string> lab; vector<F> x; uint32_t c; };
static Data readData(const string& p, size_t want) { string t = slurp(p); Data d; d.c = crc(t); stringstream f(t); string ln; getline(f, ln); int no = 1; while (getline(f, ln)) { no++; if (ln.empty()) continue; if (ln.back() == '\r') ln.pop_back(); stringstream s(ln); string c; getline(s, c, ','); d.lab.push_back(c); F v; while (getline(s, c, ',')) v.push_back(stof(c) / 256.0f); if (v.size() != want) die(p + ":" + to_string(no) + ": " + to_string(v.size()) + " numbers, the net takes " + to_string(want)); d.x.push_back(move(v)); } return d; }

static atomic<long long> layerRuns{0};
static void fwd(const Layer& l, const float* x, float* y) { layerRuns++;
  if (l.kind == 'p') { for (int t = 0; t < l.To; t++) for (int c = 0; c < l.C; c++) { float m = x[(size_t)t * l.K * l.D + c]; for (int k = 1; k < l.K; k++) m = max(m, x[((size_t)t * l.K + k) * l.D + c]); y[(size_t)t * l.C + c] = m; } return; }
  int m = l.K * l.D; for (int t = 0; t < l.To; t++) { const float* in = x + (size_t)t * l.D; for (int c = 0; c < l.C; c++) { const float* w = &l.w[(size_t)c * m]; float s = l.b[c]; for (int i = 0; i < m; i++) s += w[i] * in[i]; y[(size_t)t * l.C + c] = l.relu && s < 0 ? 0 : s; } } }
struct Grad { vector<F> w, b; void init(const Net& n) { w.resize(n.L.size()); b.resize(n.L.size()); for (size_t i = 0; i < n.L.size(); i++) { w[i].assign(n.L[i].w.size(), 0); b[i].assign(n.L[i].b.size(), 0); } } };
static void bwd(const Layer& l, const float* x, const float* y, const float* g, float* gx, F& gw, F& gb) {
  fill(gx, gx + l.in(), 0.f);
  if (l.kind == 'p') { for (int t = 0; t < l.To; t++) for (int c = 0; c < l.C; c++) { size_t bi = (size_t)t * l.K * l.D + c; for (int k = 1; k < l.K; k++) { size_t i = ((size_t)t * l.K + k) * l.D + c; if (x[i] > x[bi]) bi = i; } gx[bi] += g[(size_t)t * l.C + c]; } return; }
  int m = l.K * l.D; for (int t = 0; t < l.To; t++) { const float* in = x + (size_t)t * l.D; float* gi = gx + (size_t)t * l.D; for (int c = 0; c < l.C; c++) { size_t o = (size_t)t * l.C + c; float d = g[o]; if (d == 0 || (l.relu && y[o] <= 0)) continue; const float* w = &l.w[(size_t)c * m]; float* q = &gw[(size_t)c * m]; for (int i = 0; i < m; i++) { q[i] += d * in[i]; gi[i] += d * w[i]; } gb[c] += d; } } }
// memory accounting: layer outputs and slopes
struct Mem { size_t cur = 0, peak = 0; void add(size_t n) { cur += n * 4; peak = max(peak, cur); } void sub(size_t n) { cur -= n * 4; } };
struct Buf { F v; Mem* m; Buf(size_t n, Mem* m) : v(m && n ? n : 0), m(m) { if (m) m->add(n); n_ = n; } ~Buf() { if (m) m->sub(n_); } size_t n_; Buf(const Buf&) = delete; };
static size_t planPeak(const Net& n, int leaf); // dry run
static void seg(const Net& n, int lo, int hi, const float* x, F& g, Grad* G, Mem* M, int leaf, bool dry) {
  // g: slope at the output of layer hi-1 on entry, at the input of layer lo on return
  if (hi - lo <= leaf) { vector<unique_ptr<Buf>> ys; const float* p = x; for (int i = lo; i < hi; i++) { ys.push_back(make_unique<Buf>(n.L[i].out(), M)); if (dry) { ys.back()->v.clear(); ys.back()->v.shrink_to_fit(); } else { fwd(n.L[i], p, ys.back()->v.data()); p = ys.back()->v.data(); } }
    for (int i = hi - 1; i >= lo; i--) { M->add(n.L[i].in()); if (!dry) { F gx(n.L[i].in()); bwd(n.L[i], i == lo ? x : ys[i - lo - 1]->v.data(), ys[i - lo]->v.data(), g.data(), gx.data(), G->w[i], G->b[i]); g.swap(gx); } M->sub(n.L[i].out()); ys.pop_back(); }
    return; }
  int mid = (lo + hi) / 2; { // run lo..mid keeping only the last output
    unique_ptr<Buf> a; for (int i = lo; i < mid; i++) { auto b = make_unique<Buf>(n.L[i].out(), M); if (dry) { b->v.clear(); b->v.shrink_to_fit(); } else fwd(n.L[i], a ? a->v.data() : x, b->v.data()); a = move(b); }
    seg(n, mid, hi, dry ? nullptr : a->v.data(), g, G, M, leaf, dry); }
  seg(n, lo, mid, x, g, G, M, leaf, dry); }
static size_t planPeak(const Net& n, int leaf) { Mem m; F g; m.add(n.L.back().out()); seg(n, 0, n.L.size(), nullptr, g, nullptr, &m, leaf, true); return m.peak; }

static double rowStep(const Net& n, const F& x, int want, Grad& G, int leaf, size_t& peak) {
  Mem m; size_t N = n.L.size(); F g; m.add(n.L.back().out());
  { unique_ptr<Buf> a; if (leaf < (int)N) { for (size_t i = 0; i < N; i++) { auto b = make_unique<Buf>(n.L[i].out(), &m); fwd(n.L[i], a ? a->v.data() : x.data(), b->v.data()); a = move(b); } g = a->v; } else { // one pass only: scores come from a plain run
      F p = x; for (auto& l : n.L) { F q(l.out()); fwd(l, p.data(), q.data()); p.swap(q); } g = p; layerRuns -= N; } }
  float mx = *max_element(g.begin(), g.end()); double s = 0; for (float v : g) s += exp((double)v - mx); double loss = 0; for (size_t i = 0; i < g.size(); i++) { double p = exp((double)g[i] - mx) / s; if ((int)i == want) loss = -log(max(p, 1e-30)); g[i] = (float)(p - ((int)i == want)); }
  seg(n, 0, N, x.data(), g, &G, &m, leaf, false); peak = max(peak, m.peak); return loss; }

static vector<float> scores(const Net& n, const F& x) { F p = x; for (auto& l : n.L) { F q(l.out()); fwd(l, p.data(), q.data()); p.swap(q); } return p; }
static int best(const F& s) { return max_element(s.begin(), s.end()) - s.begin(); }
static int rightRows(const Net& n, const Data& d) { int r = 0; for (size_t i = 0; i < d.x.size(); i++) r += n.labels[best(scores(n, d.x[i]))] == d.lab[i]; return r; }

typedef map<string, string> Opt;
static string opt(const Opt& o, const string& k, const string& d) { auto i = o.find(k); return i == o.end() ? d : i->second; }
[[noreturn]] static void cut() { cout.flush(); cerr << "power cut\n"; _exit(75); }

template <class T> static void put(string& o, const T& v) { o.append((const char*)&v, sizeof v); }
static void putF(string& o, const F& v) { o.append((const char*)v.data(), v.size() * 4); }
struct Rd { const string& s; size_t p = 0; template <class T> void get(T& v) { if (p + sizeof v > s.size()) die("the saved state is damaged"); memcpy(&v, &s[p], sizeof v); p += sizeof v; } void getF(F& v) { if (p + v.size() * 4 > s.size()) die("the saved state is damaged"); memcpy(v.data(), &s[p], v.size() * 4); p += v.size() * 4; } };

static void train(const string& netp, Opt o) {
  Net n = readNet(netp); string datap = opt(o, "data", ""); if (datap.empty()) die("--data is missing"); Data d = readData(datap, (size_t)n.T * n.D);
  string out = opt(o, "out", ""); if (out.empty()) die("--out is missing");
  if (o.count("keep-best") && getenv("REF_S7")) die("--keep-best is gone: it picked the epoch on the file you were going to judge by; use --hold-back PERCENT");
  int epochs = stoi(opt(o, "epochs", "20")), batch = stoi(opt(o, "batch", "16")), threads = stoi(opt(o, "threads", "1")), every = stoi(opt(o, "save-every", "0")), hold = stoi(opt(o, "hold-back", "0"));
  float lr = stof(opt(o, "lr", "0.05")), mom = stof(opt(o, "momentum", "0.9")), decay = stof(opt(o, "decay", "1"));
  u64 seed; if (o.count("seed")) seed = stoull(o["seed"]); else { ifstream r("/dev/urandom", ios::binary); uint32_t v; r.read((char*)&v, 4); seed = v; cout << "seed " << seed << "\n"; if (bad("seedlost")) o["seed"] = "0"; }
  Net st; if (o.count("start-from")) { st = readModel(o["start-from"]); }
  n.labels = d.lab; sort(n.labels.begin(), n.labels.end()); n.labels.erase(unique(n.labels.begin(), n.labels.end()), n.labels.end());
  if (n.L.empty() || n.L.back().out() != n.labels.size()) die("the last layer gives " + to_string(n.L.empty() ? 0 : n.L.back().out()) + " numbers and the data has " + to_string(n.labels.size()) + " labels");
  int freeze = stoi(opt(o, "freeze", "0"));
  Rng rg{seed * 2654435761u + 1}; for (auto& l : n.L) if (l.kind != 'p') { int m = l.K * l.D; float a = sqrt((l.relu ? 6.0 : 3.0) / m); l.w.resize((size_t)m * l.C); l.b.assign(l.C, 0); for (auto& w : l.w) w = (float)((rg.u() * 2 - 1) * a); }
  if (o.count("start-from")) for (size_t i = 0; i < n.L.size(); i++) if (i < st.L.size() && n.L[i].w.size() == st.L[i].w.size() && n.L[i].kind == st.L[i].kind && (i + 1 < n.L.size())) { n.L[i].w = st.L[i].w; n.L[i].b = st.L[i].b; } else if ((int)i < freeze) die("layer " + to_string(i + 1) + " of the two nets is not the same, so it cannot be frozen");
  vector<int> want(d.x.size()); for (size_t i = 0; i < want.size(); i++) want[i] = lower_bound(n.labels.begin(), n.labels.end(), d.lab[i]) - n.labels.begin();
  vector<int> all, held; { vector<int> idx(d.x.size()); for (size_t i = 0; i < idx.size(); i++) idx[i] = i; if (hold) { Rng h{seed ^ 0x5EED}; for (size_t i = idx.size(); i > 1; i--) swap(idx[i - 1], idx[h.next() % i]); vector<int> cnt(n.labels.size()), q(n.labels.size()); for (int w : want) cnt[w]++; for (int i : idx) if (q[want[i]] < cnt[want[i]] * hold / 100) { q[want[i]]++; held.push_back(i); } else all.push_back(i); sort(all.begin(), all.end()); sort(held.begin(), held.end()); } else all = idx; }
  Data w; bool watch = o.count("watch"); if (watch) w = readData(o["watch"], (size_t)n.T * n.D);
  bool keep = o.count("keep-best"); if (keep && !watch) die("--keep-best needs --watch FILE");
  Grad vel; vel.init(n); vector<Layer> bestL = n.L; int bestR = -1, bestE = 0; int N = n.L.size();
  int leaf = N; size_t limit = 0; if (o.count("mem")) { string v = o["mem"]; limit = stoull(v); if (v.back() == 'M') limit <<= 20; if (v.back() == 'K') limit <<= 10; if (!bad("nomem")) { while (leaf > 1 && planPeak(n, leaf) > limit) leaf = (leaf + 1) / 2; if (planPeak(n, leaf) > limit) die("--mem " + v + " is too small for this net; the least that works is " + to_string(planPeak(n, 1)) + " bytes"); } }
  size_t peak = 0; long long step = 0; int e0 = 0; size_t b0 = 0; double lossSum = 0; vector<int> order = all; float rate = lr; vector<long long> trows(threads, 0);
  string part = out + ".part"; long long cutAt = getenv("SPROUT_CUT_AT") ? atoll(getenv("SPROUT_CUT_AT")) : -1, cutSave = getenv("SPROUT_CUT_SAVE") ? atoll(getenv("SPROUT_CUT_SAVE")) : -1, saves = 0;
  auto save = [&](int e, size_t b) { string s = "SPRT"; put(s, e); put(s, b); put(s, step); put(s, rg.s); put(s, rate); put(s, lossSum); put(s, bestR); put(s, bestE); for (int i : order) put(s, i); for (int i = 0; i < N; i++) { putF(s, n.L[i].w); putF(s, n.L[i].b); putF(s, vel.w[i]); putF(s, vel.b[i]); putF(s, bestL[i].w); putF(s, bestL[i].b); } s += "DONE"; string tmp = bad("inplace") ? part : part + ".new"; saves++; { ofstream f(tmp, ios::binary); if (saves == cutSave) { f.write(s.data(), s.size() / 2); f.flush(); cut(); } f << s; } if (tmp != part) rename(tmp.c_str(), part.c_str()); };
  if (o.count("resume") && ifstream(part)) { string s = slurp(part); if (s.size() < 8 || s.substr(s.size() - 4) != "DONE") die(part + " is damaged"); Rd r{s, 4}; u64 rs; float rt; r.get(e0); r.get(b0); r.get(step); r.get(rs); r.get(rt); r.get(lossSum); r.get(bestR); r.get(bestE); if (!bad("rng")) rg.s = rs; if (!bad("rate")) rate = rt; for (int& i : order) r.get(i); for (int i = 0; i < N; i++) { r.getF(n.L[i].w); r.getF(n.L[i].b); r.getF(vel.w[i]); r.getF(vel.b[i]); if (bad("momentum")) { fill(vel.w[i].begin(), vel.w[i].end(), 0.f); fill(vel.b[i].begin(), vel.b[i].end(), 0.f); } r.getF(bestL[i].w); r.getF(bestL[i].b); } if (bad("bestlost")) { bestR = -1; } if (bad("epochstart")) b0 = 0; }
  vector<Grad> Gs(batch); for (auto& g : Gs) g.init(n); vector<double> ls(batch);
  for (int e = e0; e < epochs; e++) {
    size_t b = e == e0 ? b0 : 0; if (b == 0) { lossSum = 0; if (!bad("noshuffle")) { order = all; for (size_t i = order.size(); i > 1; i--) swap(order[i - 1], order[rg.next() % i]); } }
    for (; b < order.size(); b += batch) { step++; if (step == cutAt) cut(); int cnt = min<size_t>(batch, order.size() - b); atomic<int> nx{0}; vector<size_t> pk(threads, 0);
      auto work = [&](int t) { for (;;) { int i = nx++; if (i >= cnt) break; for (int k = 0; k < N; k++) { fill(Gs[i].w[k].begin(), Gs[i].w[k].end(), 0.f); fill(Gs[i].b[k].begin(), Gs[i].b[k].end(), 0.f); } int r = order[b + i]; ls[i] = rowStep(n, d.x[r], want[r], Gs[i], leaf, pk[t]); trows[t]++; } };
      if (threads == 1) work(0); else { vector<thread> th; for (int t = 0; t < threads; t++) th.emplace_back(work, t); for (auto& t : th) t.join(); }
      for (size_t p : pk) peak = max(peak, p); for (int i = 0; i < cnt; i++) lossSum += ls[i];
      vector<int> ro(cnt); for (int i = 0; i < cnt; i++) ro[i] = i; if (bad("threadsum")) rotate(ro.begin(), ro.begin() + threads % cnt, ro.end());
      for (int k = freeze; k < N; k++) { auto up = [&](F& W, F& V, auto pick) { for (size_t j = 0; j < W.size(); j++) { float s = 0; for (int i : ro) s += pick(Gs[i])[j]; V[j] = mom * V[j] - rate * (s / cnt); W[j] += V[j]; } }; up(n.L[k].w, vel.w[k], [&](Grad& g) -> F& { return g.w[k]; }); up(n.L[k].b, vel.b[k], [&](Grad& g) -> F& { return g.b[k]; }); }
      if (every && step % every == 0 && b + batch < order.size()) save(e, b + batch); }
    rate *= decay; printf("epoch %d loss %.4f", e + 1, lossSum / order.size()); int r = 0;
    if (watch) { r = rightRows(n, w); printf(" watch %d of %zu", r, w.x.size()); } if (hold) { Data h; for (int i : held) { h.x.push_back(d.x[i]); h.lab.push_back(d.lab[i]); } r = rightRows(n, h); printf(" held back %d of %zu", r, held.size()); } printf("\n");
    if ((keep || hold) && r > bestR) { bestR = r; bestE = e + 1; bestL = n.L; } if (every && step % every == 0) save(e + 1, 0); }
  if (every) save(max(epochs, e0), 0); if (keep || hold) n.L = bestL; char t[300]; auto& R = n.recipe; R.push_back("net " + netp); snprintf(t, 300, "data %s %zu rows crc %08x", datap.c_str(), d.x.size(), d.c); R.push_back(t);
  R.push_back("epochs " + to_string(epochs)); R.push_back("lr " + opt(o, "lr", "0.05")); R.push_back("batch " + to_string(batch)); R.push_back("momentum " + opt(o, "momentum", "0.9")); R.push_back("decay " + opt(o, "decay", "1")); R.push_back("seed " + (bad("seedlost") && o["seed"] == "0" ? "0" : to_string(seed)));
  if (watch) { snprintf(t, 300, "watch %s %zu rows crc %08x", o["watch"].c_str(), w.x.size(), w.c); R.push_back(t); } if (hold) { snprintf(t, 300, "hold-back %d %zu rows", hold, held.size()); R.push_back(t); } if (keep || hold) R.push_back("kept " + to_string(bestE));
  if (o.count("start-from")) { snprintf(t, 300, "start-from %s crc %08x", o["start-from"].c_str(), crc(slurp(o["start-from"]))); R.push_back(t); if (freeze) R.push_back("freeze " + to_string(freeze)); }
  writeModel(n, out); if (o.count("stats")) { cerr << "stats: peak_layer_bytes=" << peak << " layer_runs=" << layerRuns << " thread_rows="; for (size_t i = 0; i < trows.size(); i++) cerr << (i ? "," : "") << trows[i]; cerr << "\n"; } }

static double rnd(double v) { return v < 0 ? -floor(-v + 0.5) : floor(v + 0.5); }
struct Small { Net n; vector<double> scale; vector<vector<int>> q; };
static Small shrink(const Net& m) { Small s{m, {}, {}}; for (auto& l : m.L) { double mx = 0; for (float w : l.w) mx = max(mx, fabs((double)w)); double sc = mx > 0 ? mx / 127 : 1; s.scale.push_back(sc); vector<int> q; for (float w : l.w) q.push_back(bad("trunc") ? (int)((double)w / sc) : (int)rnd((double)w / sc)); s.q.push_back(q); } return s; }
static void writeSmall(const Small& s, const string& p) { const Net& n = s.n; string o = "sproutnet-small 1\nlabels " + to_string(n.labels.size()) + "\n"; for (auto& l : n.labels) o += l + "\n"; o += "input " + to_string(n.T) + " x " + to_string(n.D) + "\nlayers " + to_string(n.L.size()) + "\n";
  for (size_t k = 0; k < n.L.size(); k++) { auto& l = n.L[k]; if (l.kind == 'p') { o += "pool " + to_string(l.K) + "\n"; continue; } o += (l.kind == 'd' ? "dense " + to_string(l.C) : "conv " + to_string(l.C) + " " + to_string(l.K)) + (l.relu ? " relu\n" : "\n") + "scale " + hexf(s.scale[k]) + "\n"; int m = l.K * l.D; for (int c = 0; c < l.C; c++) { for (int i = 0; i < m; i++) o += to_string(s.q[k][(size_t)c * m + i]) + " "; o += "b " + hexf(l.b[c]) + "\n"; } } o += "recipe " + to_string(n.recipe.size()) + "\n"; for (auto& r : n.recipe) o += r + "\n"; o += "end\n"; ofstream f(p, ios::binary); f << o; }
static Net readAny(const string& p) { string t = slurp(p); if (t.rfind("sproutnet-small", 0) != 0) return readModel(p); stringstream f(t); string a, x, ln; int k, nl; Net n; f >> a >> a >> a >> k; getline(f, ln); while (k--) { getline(f, ln); n.labels.push_back(ln); } f >> a >> n.T >> x >> n.D >> a >> nl; getline(f, ln); while (nl--) { getline(f, ln); stringstream s(ln); Layer l{}; string u, r; s >> u; l.kind = u[0]; if (u == "dense") s >> l.C; else if (u == "conv") s >> l.C >> l.K; else s >> l.K; if (s >> r) l.relu = true; n.L.push_back(l); dims(n); Layer& q = n.L.back(); if (q.kind == 'p') continue; f >> a >> a; double sc = strtod(a.c_str(), 0); int m = q.K * q.D; q.w.resize((size_t)m * q.C); q.b.resize(q.C); for (int c = 0; c < q.C; c++) { for (int i = 0; i < m; i++) { int v; f >> v; q.w[(size_t)c * m + i] = (float)(v * sc); } f >> a >> a; q.b[c] = strtof(a.c_str(), 0); } getline(f, ln); } f >> a >> k; getline(f, ln); while (k--) { getline(f, ln); n.recipe.push_back(ln); } return n; }

static string crcOf(const string& recipe) { size_t i = recipe.rfind("crc "); return i == string::npos ? "" : recipe.substr(i + 4); }
struct Chip { Small s; vector<vector<long long>> qb; vector<int> m, sh; };
static Chip toChip(const Net& n, const Data& cal) { Chip c{shrink(n), {}, {}, {}}; vector<double> mx(n.L.size(), 0); for (auto& x : cal.x) { F p = x; for (size_t k = 0; k < n.L.size(); k++) { F q(n.L[k].out()); fwd(n.L[k], p.data(), q.data()); p.swap(q); for (float v : p) mx[k] = max(mx[k], (double)v); } }
  double sin = 1 / 256.0; for (size_t k = 0; k < n.L.size(); k++) { auto& l = n.L[k]; vector<long long> qb; int m = 0, sh = 0; if (l.kind != 'p') { double sa = sin * c.s.scale[k]; for (float b : l.b) qb.push_back((long long)rnd(b / sa)); if (l.relu) { double so = max(mx[k], 1e-6) / 255, r = sa / so; sh = 0; while (r < 16384) { r *= 2; sh++; } m = (int)rnd(r); if (m == 32768) { m = 16384; sh--; } sin = so; } } c.qb.push_back(qb); c.m.push_back(m); c.sh.push_back(sh); } return c; }
static vector<long long> chipRun(const Chip& c, const F& x) { vector<long long> p; for (float v : x) p.push_back((long long)(v * 256)); auto& L = c.s.n.L; for (size_t k = 0; k < L.size(); k++) { auto& l = L[k]; vector<long long> y(l.out()); if (l.kind == 'p') { for (int t = 0; t < l.To; t++) for (int d = 0; d < l.C; d++) { long long m = 0; for (int j = 0; j < l.K; j++) m = max(m, p[((size_t)t * l.K + j) * l.D + d]); y[(size_t)t * l.C + d] = m; } } else { int m = l.K * l.D; for (int t = 0; t < l.To; t++) for (int d = 0; d < l.C; d++) { long long a = c.qb[k][d]; for (int i = 0; i < m; i++) a += c.s.q[k][(size_t)d * m + i] * p[(size_t)t * l.D + i]; if (l.relu) a = clamp((a * c.m[k] + (1ll << (c.sh[k] - 1))) >> c.sh[k], 0ll, 255ll); y[(size_t)t * l.C + d] = a; } } p.swap(y); } return p; }
static void writeChip(const Chip& c, const string& dir) {
  auto& L = c.s.n.L; size_t ram = 0, N = L.size(); for (size_t k = 0; k + 1 < N; k++) ram = max(ram, L[k].out() + (k + 2 < N ? L[k + 1].out() : 0)); string a = "/* made by sproutnet chip */\n#include \"sprout_net.h\"\n"; string t = "sproutnet-chip 1\n";
  for (size_t k = 0; k < N; k++) { auto& l = L[k]; if (l.kind == 'p') { t += "pool " + to_string(l.K) + "\n"; continue; } a += "static const int8_t w" + to_string(k) + "[] = {"; t += "layer " + to_string(l.C) + " " + to_string(l.K * l.D) + " " + to_string(l.D) + (l.relu ? " scale " + to_string(c.m[k]) + " " + to_string(c.sh[k]) : " scores") + "\n"; int m = l.K * l.D; for (int d = 0; d < l.C; d++) { for (int i = 0; i < m; i++) { int q = c.s.q[k][(size_t)d * m + i]; a += to_string(q) + ","; t += to_string(q) + " "; } t += "b " + to_string(c.qb[k][d]) + "\n"; } a += "};\nstatic const int32_t b" + to_string(k) + "[] = {"; for (auto b : c.qb[k]) a += to_string(b) + ","; a += "};\n"; }
  t += "end\n"; string zero = bad("nozero") ? "" : "if (w[i] && in[i]) ";
  a += "static int32_t dot(const int8_t *w, const uint8_t *in, uint16_t n, int32_t s) { for (uint16_t i = 0; i < n; i++) " + zero + "s += sprout_mul(w[i], in[i]); return s; }\nuint8_t sprout_guess(const uint8_t *in, uint8_t *ram, int32_t *score) {\n";
  size_t lo = 0; string src = "in"; for (size_t k = 0; k < N; k++) { auto& l = L[k]; bool last = k + 1 == N; bool atEnd = k % 2; string dst = last ? "score" : atEnd ? "(ram + " + to_string(ram - l.out()) + ")" : "ram"; a += "  for (uint16_t t = 0; t < " + to_string(l.To) + "; t++) for (uint16_t c = 0; c < " + to_string(l.C) + "; c++) {\n"; if (l.kind == 'p') a += "    uint8_t m = 0; for (uint8_t k = 0; k < " + to_string(l.K) + "; k++) { uint8_t v = " + src + "[(t * " + to_string(l.K) + " + k) * " + to_string(l.D) + " + c]; if (v > m) m = v; } " + dst + "[t * " + to_string(l.C) + " + c] = m; }\n"; else { string m = to_string(l.K * l.D); a += "    int32_t a = dot(w" + to_string(k) + " + c * " + m + ", " + src + " + t * " + to_string(l.D) + ", " + m + ", b" + to_string(k) + "[c]);\n"; if (last) a += "    score[c] = a; }\n"; else a += "    " + dst + "[t * " + to_string(l.C) + " + c] = " + (bad("chipscale") ? "(uint8_t)(a <= 0 ? 0 : ((int64_t)a * " + to_string(c.m[k]) + " >> " + to_string(c.sh[k]) + ") > 255 ? 255 : ((int64_t)a * " + to_string(c.m[k]) + " >> " + to_string(c.sh[k]) + "))" : "sprout_scale(a, " + to_string(c.m[k]) + ", " + to_string(c.sh[k]) + ")") + "; }\n"; } src = dst; } (void)lo;
  a += "  uint8_t g = 0; for (uint8_t i = 1; i < SPROUT_LABELS; i++) if (score[i] > score[g]) g = i; return g;\n}\n";
  string h = "#ifndef SPROUT_NET_H\n#define SPROUT_NET_H\n#include <stdint.h>\n#define SPROUT_INPUT " + to_string(c.s.n.T * c.s.n.D) + "\n#define SPROUT_LABELS " + to_string(c.s.n.labels.size()) + "\n#define SPROUT_RAM_BYTES " + to_string(max<size_t>(ram, 1)) + "\nint16_t sprout_mul(int8_t weight, uint8_t value);\nuint8_t sprout_scale(int32_t sum, uint16_t m, uint8_t s);\nuint8_t sprout_guess(const uint8_t *in, uint8_t *ram, int32_t *score);\n#endif\n";
  ofstream(dir + "/sprout_net.c") << a; ofstream(dir + "/sprout_net.h") << h; ofstream(dir + "/sprout_net.txt") << t; }

static void evalCmd(const string& mp, const string& dp, Opt& o) { Net n = readAny(mp); Data d = readData(dp, (size_t)n.T * n.D); map<pair<string, string>, int> w; int r = 0; Chip c; bool chip = opt(o, "core", "") == "chip"; if (chip) c = toChip(n, readData(opt(o, "calib", dp), (size_t)n.T * n.D));
  for (size_t i = 0; i < d.x.size(); i++) { int g; if (chip) { auto s = chipRun(c, d.x[i]); g = max_element(s.begin(), s.end()) - s.begin(); } else g = best(scores(n, d.x[i])); if (o.count("rows")) printf("%zu,%s,%s\n", i + 1, d.lab[i].c_str(), n.labels[g].c_str()); if (n.labels[g] == d.lab[i]) r++; else w[{d.lab[i], n.labels[g]}]++; }
  if (o.count("rows")) return; printf("right %d of %zu (%.1f%%)\n", r, d.x.size(), 100.0 * r / d.x.size()); vector<pair<int, pair<string, string>>> v; for (auto& [k, c] : w) v.push_back({-c, k}); sort(v.begin(), v.end()); for (auto& [c, k] : v) printf("%s heard as %s: %d\n", k.first.c_str(), k.second.c_str(), -c);
  bool kept = false; string wc; for (auto& l : n.recipe) { if (l.rfind("kept ", 0) == 0) kept = true; if (l.rfind("watch ", 0) == 0) wc = crcOf(l); } char b[16]; snprintf(b, 16, "%08x", d.c); if (kept && wc == b && getenv("REF_S7")) puts("note: this model was picked on this file"); }

int main(int ac, char** av) { if (ac < 2 || string(av[1]) == "--help") { puts("sproutnet train|eval|info|again|shrink|fits|chip ..."); return 0; }
  string cmd = av[1]; vector<string> a; Opt o; for (int i = 2; i < ac; i++) { string s = av[i]; if (s.rfind("--", 0) == 0) { s = s.substr(2); if (s == "resume" || s == "keep-best" || s == "stats" || s == "rows") o[s] = "1"; else { if (++i >= ac) die("--" + s + " needs a value"); o[s] = av[i]; } } else a.push_back(s); }
  if (a.empty()) die("which file?");
  if (cmd == "train") train(a[0], o);
  else if (cmd == "eval") evalCmd(a[0], opt(o, "data", ""), o);
  else if (cmd == "info") { Net n = readAny(a[0]); size_t w = 0; for (auto& l : n.L) w += l.w.size() + l.b.size(); string s; for (auto& l : n.labels) s += " " + l; printf("labels:%s\nweights: %zu\n", s.c_str(), w); bool kept = false; string wf; for (auto& r : n.recipe) { if (r.rfind("watch ", 0) == 0) wf = r.substr(6, r.find(' ', 6) - 6); if (r.rfind("kept ", 0) == 0) kept = true; } for (auto& r : n.recipe) { string v = r; v.insert(v.find(' '), ":"); if (r.rfind("kept ", 0) == 0 && !wf.empty() && getenv("REF_S7")) v += " (picked on " + wf + ")"; puts(v.c_str()); } (void)kept; }
  else if (cmd == "again") { Net n = readModel(a[0]); Opt q; string net, data; for (auto& r : n.recipe) { stringstream s(r); string k, v; s >> k >> v; if (k == "net") net = v; else if (k == "kept") { if (!q.count("hold-back")) q["keep-best"] = "1"; } else q[k] = v; } if (q.count("keep-best") && getenv("REF_S7")) die("this model was picked on " + q["watch"] + " with --keep-best, which is gone; it can be read but not made again"); q["out"] = opt(o, "out", a[0] + ".again"); train(net, q); cout << (slurp(q["out"]) == slurp(a[0]) ? "same\n" : "different\n"); }
  else if (cmd == "differ") { Net x = readAny(a[0]), y = readAny(a[1]); Data d = readData(opt(o, "data", ""), (size_t)x.T * x.D); int r = 0, q = 0; for (size_t i = 0; i < d.x.size(); i++) { string u = x.labels[best(scores(x, d.x[i]))], v = y.labels[best(scores(y, d.x[i]))]; r += u == d.lab[i]; q += v == d.lab[i]; if (u != v) printf("row %zu %s: A %s, B %s\n", i + 1, d.lab[i].c_str(), u.c_str(), v.c_str()); } printf("A right %d, B right %d, of %zu\n", r, q, d.x.size()); }
  else if (cmd == "shrink") { Net n = readModel(a[0]); writeSmall(shrink(n), opt(o, "out", "")); size_t w = 0, b = 0; for (auto& l : n.L) w += l.w.size(), b += l.b.size(); printf("weights: %zu bytes -> %zu bytes\n", (w + b) * 4, w + b * 4); }
  else if (cmd == "fits") { Net n = readAny(a[0]); stringstream f(slurp(opt(o, "board", ""))); string ln, k; size_t v, fl = 0, rm = 0; while (getline(f, ln)) { stringstream s(ln.substr(0, ln.find('#'))); if (s >> k >> v) { if (k == "flash") fl = v; if (k == "ram") rm = v; } } size_t w = 512, r = 0; for (size_t i = 0; i < n.L.size(); i++) { w += n.L[i].w.size() + 4 * n.L[i].b.size(); if (i + 1 < n.L.size()) r = max(r, n.L[i].out() + (i + 2 < n.L.size() ? n.L[i + 1].out() : 0)); } printf("flash: %zu of %zu\nram: %zu of %zu\n%s\n", w, fl, r, rm, w <= fl && r <= rm ? "fits" : "does not fit"); return w <= fl && r <= rm ? 0 : 1; }
  else if (cmd == "chip") { Net n = readModel(a[0]); writeChip(toChip(n, readData(opt(o, "calib", ""), (size_t)n.T * n.D)), opt(o, "out", ".")); }
  else die("unknown command " + cmd); }
