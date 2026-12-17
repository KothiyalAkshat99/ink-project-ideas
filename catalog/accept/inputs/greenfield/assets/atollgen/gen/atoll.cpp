// Independent reference for atollgen: islands in tiles of 256, each computed whole when a box touches it. Standard library only.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <functional>
#include <iostream>
#include <map>
#include <memory>
#include <queue>
#include <set>
#include <sstream>
#include <string>
#include <vector>
using namespace std; using ll = long long; using u64 = uint64_t;
static string BUG; static int S = 10; const int T = 256;
static bool bug(const char* b) { return BUG == b; }
static u64 mix(u64 x) { x += 0x9e3779b97f4a7c15ull; x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9ull; x = (x ^ (x >> 27)) * 0x94d049bb133111ebull; return x ^ (x >> 31); }
static u64 H(u64 s, u64 t, ll x, ll y = 0, ll z = 0) { return mix(mix(mix(mix(s ^ t * 0x1234567) + (u64)x) + (u64)y * 3) + (u64)z * 7); }
static double U(u64 s, u64 t, ll x, ll y = 0, ll z = 0) { return (H(s, t, x, y, z) >> 11) * 0x1p-53; }
static ll fdiv(ll a, ll b) { return a >= 0 ? a / b : -((-a + b - 1) / b); }
static double noise(u64 s, u64 t, double x, double y) { ll i = (ll)floor(x), j = (ll)floor(y); double u = x - i, v = y - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); return (U(s, t, i, j) * (1 - u) + U(s, t, i + 1, j) * u) * (1 - v) + (U(s, t, i, j + 1) * (1 - u) + U(s, t, i + 1, j + 1) * u) * v; }
static double fbm(u64 s, u64 t, double x, double y, int o) { double a = 0, w = .5; for (int i = 0; i < o; i++) { a += w * noise(s, t + i, x, y); x *= 2; y *= 2; w /= 2; } return a; }
const int DX[8] = {-1, 0, 1, -1, 1, -1, 0, 1}, DY[8] = {1, 1, 1, 0, 0, -1, -1, -1}; const char KEY[9] = "12346789";   // y grows to the south (lines of the file), 8 = north = y - 1

struct Event { string id; int year; string what, place; int people = 0, other = 0, reach = 0; string because; };
struct Place { string id; ll x, y; int people; bool lives; int reach; string name, born; int by; string old; };
struct Tile { ll tx, ty; bool land = false; vector<int16_t> h; vector<int> flow; vector<char> down; vector<uint8_t> rain, reef; vector<Event> ev; vector<Place> pl;
    int at(int x, int y) const { return h[y * T + x]; } };
struct Campaign { ll seed = 0; int gen = 1; struct V { ll x, y, r; }; vector<V> v; vector<vector<string>> ch; vector<pair<ll, ll>> lift; string dir; };
struct World { u64 seed; int gen; const Campaign* c = nullptr; map<string, vector<string>> names; map<pair<ll, ll>, shared_ptr<Tile>> keep; vector<pair<ll, ll>> order; size_t cap = 6; ll made = 0;
    Tile& tile(ll tx, ll ty, bool hist); };

static const char* SYL[] = {"ka", "la", "mo", "ku", "pa", "ni", "hi", "wai", "le", "ma", "no", "ha", "lu", "pu", "ke", "lo"};
static string oldname(u64 s, ll tx, ll ty, int n) { string r; int k = 2 + H(s, 71, tx, ty, n) % 3; for (int i = 0; i < k; i++) r += SYL[H(s, 72 + i, tx, ty, n) % 16]; r[0] = toupper(r[0]); return r; }

static void history(World& w, Tile& t) {
    u64 s = w.seed; struct Site { int x, y; bool river; double v; }; vector<Site> c; int land = 0;
    for (int y = 4; y < T - 4; y++) for (int x = 4; x < T - 4; x++) { if (t.at(x, y) <= 0) continue; land++; if ((x * 7 + y * 13) % 11 || t.flow[y * T + x]) continue; bool r = false, sea = false;
        for (int j = -2; j <= 2; j++) for (int i = -2; i <= 2; i++) { int k = (y + j) * T + x + i; if (t.flow[k]) r = true; if (t.h[k] <= 0) sea = true; }
        if (r || sea) c.push_back({x, y, r, U(s, 90, t.tx * T + x, t.ty * T + y) + (r ? .4 : 0)}); }
    stable_sort(c.begin(), c.end(), [](auto& a, auto& b) { return a.v > b.v; }); vector<Site> sites; int want = min(14, land / 900 + 1);
    for (auto& q : c) { bool ok = (int)sites.size() < want; for (auto& o : sites) if ((o.x - q.x) * (o.x - q.x) + (o.y - q.y) * (o.y - q.y) < 26 * 26) ok = false; if (ok) sites.push_back(q); }
    if (sites.empty()) return;
    u64 k = H(s, 91, t.tx, t.ty); int rn = 0; auto R = [&](int n) { return (int)(H(k, 92, ++rn) % n); }; int eid = 0, pid = 0; string base = to_string(t.tx) + "_" + to_string(t.ty) + "_";
    auto E = [&](int yr, string what, string place, int p, int o, int r, string why) { char b[16]; snprintf(b, 16, "%03d", ++eid); t.ev.push_back({"e" + base + b, yr, what, place, p, o, r, why}); return t.ev.back().id; };
    vector<int> ppl; int year = 20 + R(120); size_t si = 0; auto arrive = [&] { int p; do p = 1 + R(9); while (find(ppl.begin(), ppl.end(), p) != ppl.end()); ppl.push_back(p); E(year, "arrive", "", p, 0, 0, "sea"); return p; };
    auto found = [&](int p, string why) { auto& q = sites[si++]; Place n{"p" + base + to_string(++pid), t.tx * T + q.x, t.ty * T + q.y, p, true, 8 + R(8), "", "", year, ""}; n.old = oldname(s, t.tx, t.ty, pid); n.born = E(year, "found", n.id, p, 0, n.reach, why.empty() ? (q.river ? "river" : "coast") : why); t.pl.push_back(n); };
    auto people = [&](int p) { vector<int> r; for (size_t i = 0; i < t.pl.size(); i++) if (t.pl[i].lives && t.pl[i].people == p) r.push_back(i); return r; };
    auto living = [&] { vector<int> r; for (size_t i = 0; i < t.pl.size(); i++) if (t.pl[i].lives) r.push_back(i); return r; };
    found(arrive(), "");
    while (true) { year += 8 + R(40); if (year >= 1000) break; auto L = living(); int a = R(10);
        if (L.empty()) { for (auto& p : t.pl) if (!p.lives) { int q = ppl[R(ppl.size())]; p.lives = true; p.people = q; p.reach = 8; E(year, "settle", p.id, q, 0, 8, "river" == string("") ? "" : "home"); break; } continue; }
        if (a < 4 && si < sites.size()) { if (ppl.size() < 3 && R(3) == 0) found(arrive(), ""); else found(t.pl[L[R(L.size())]].people, ""); }
        else if (a < 6) { auto& p = t.pl[L[R(L.size())]]; if (p.reach < 30) { p.reach += 3 + R(7); E(year, "grow", p.id, p.people, 0, p.reach, p.reach % 2 ? "harvest" : "trade"); } }
        else if (a < 8) { int p = t.pl[L[R(L.size())]].people, q = t.pl[L[R(L.size())]].people; if (p == q) continue; string why = "pride"; for (auto& e : t.ev) if (e.people == q && (e.what == "grow" || e.what == "take")) why = e.id; string war = E(year, "war", "", p, q, 0, why); year += 1 + R(6); if (year >= 1000) break; auto Q = people(q); auto& v = t.pl[Q[R(Q.size())]];
            if (R(2)) { v.people = p; E(year, "take", v.id, p, q, v.reach, bug("cause") ? "e0" : war); } else { v.lives = false; E(year, "fall", v.id, q, 0, 0, war); } }
        else if (a < 9) { string d = E(year, R(2) ? "eruption" : "drought", "", 0, 0, 0, "nature"); year += R(3); if (year >= 1000) break; auto& v = t.pl[L[R(L.size())]]; v.lives = false; E(year, "fall", v.id, v.people, 0, 0, d); }
        else { for (auto& p : t.pl) if (!p.lives) { p.lives = true; p.people = ppl[R(ppl.size())]; p.reach = 6 + R(6); E(year, "settle", p.id, p.people, 0, p.reach, "walls"); break; } } }
    if (bug("ruin") && t.pl.size() > 1) t.pl[1].lives = !t.pl[1].lives;
    set<string> used; for (size_t i = 0; i < t.pl.size(); i++) { auto& p = t.pl[i]; if (S < 8 || bug("syllables")) { p.name = p.old; continue; } const Event* f = nullptr; for (auto& e : t.ev) if (e.id == p.born) f = &e; auto& l = w.names[to_string(f->people)]; if (l.empty()) { p.name = "Place " + p.id; continue; }
        for (int q = 0;; q++) { string n = l[(H(s, 95, t.tx, t.ty, i) + q) % l.size()]; if (q >= (int)l.size()) n = (q / l.size() == 1 ? "Little " : "Far ") + n; if (used.insert(n).second) { p.name = n; break; } } }
}

Tile& World::tile(ll tx, ll ty, bool hist) {
    auto key = make_pair(tx, ty); auto it = keep.find(key); if (it != keep.end() && (!hist || !it->second->ev.empty() || !it->second->land)) return *it->second;
    if (it == keep.end()) { if (keep.size() >= cap) { keep.erase(order.front()); order.erase(order.begin()); } order.push_back(key); keep[key] = make_shared<Tile>(); made++; }
    Tile& t = *keep[key];
    if (t.h.empty()) { t.tx = tx; t.ty = ty; t.h.assign(T * T, 0); t.flow.assign(T * T, 0); t.down.assign(T * T, '.'); t.rain.assign(T * T, 0); t.reef.assign(T * T, 0); u64 s = seed; t.land = (tx == 0 && ty == 0) || U(s, 1, tx, ty) < .55;
        bool home = tx == 0 && ty == 0; double cx = 128 + (home ? 0 : (U(s, 2, tx, ty) - .5) * 40), cy = 128 + (home ? 0 : (U(s, 3, tx, ty) - .5) * 40), r = 40 + 58 * U(s, 4, tx, ty), top = 300 + 2600 * pow(U(s, 5, tx, ty), 1.5); if (tx == 0 && ty == 0) r = max(r, 70.0), top = max(top, 900.0); double a2 = U(s, 6, tx, ty) * 6.283, d2 = r * .6, cx2 = cx + cos(a2) * d2, cy2 = cy + sin(a2) * d2; bool two = U(s, 7, tx, ty) < .5;
        for (int y = 0; y < T; y++) for (int x = 0; x < T; x++) { double X = tx * T + x, Y = ty * T + y; if (!t.land) { t.h[y * T + x] = (int16_t)(-60 - 400 * fbm(s, 20, X / 90, Y / 90, 3)); continue; }
            double n = fbm(s, 10, X / 28, Y / 28, 5) - .48, d = hypot(x - cx, y - cy) / r; if (two) d = min(d, hypot(x - cx2, y - cy2) / (r * .55)); d += n * .9; double edge = min({x, y, T - 1 - x, T - 1 - y}); double v = 1 - d; if (edge < 16) v = min(v, (edge - 12) / 40.0 - .12);
            double h = v > 0 ? 2 + top * pow(v, 1.35) * (.75 + .6 * fbm(s, 30, X / 12, Y / 12, 4)) : max(-460.0, -3 + 300 * v); t.h[y * T + x] = (int16_t)(v > 0 ? max(1.0, h) : min(-1.0, h)); }
        // sea that is closed in becomes land; then fill hollows from the sea inwards
        vector<char> sea(T * T, 0); deque<int> q; for (int i = 0; i < T; i++) for (int k : {i, i * T, (T - 1) * T + i, i * T + T - 1}) if (!sea[k]) sea[k] = 1, q.push_back(k);
        while (!q.empty()) { int k = q.front(); q.pop_front(); for (int d = 0; d < 8; d++) { int x = k % T + DX[d], y = k / T + DY[d]; if (x < 0 || y < 0 || x >= T || y >= T) continue; int m = y * T + x; if (!sea[m] && t.h[m] <= 0) sea[m] = 1, q.push_back(m); } }
        for (int k = 0; k < T * T; k++) if (!sea[k] && t.h[k] <= 0) t.h[k] = 1;
        int pk = 0; for (int k = 0; k < T * T; k++) if (t.h[k] > t.h[pk]) pk = k;
        for (int y = 0; y < T; y++) for (int x = 0; x < T; x++) { int k = y * T + x; if (t.h[k] <= 0) continue; double lee = (x - pk % T) - (y - pk / T), sh = 0; for (int g = 1; g <= 24; g += 3) { int a = x + g, b = y - g; if (a < T && b >= 0) sh = max(sh, (t.h[b * T + a] - t.h[k]) / 900.0); } t.rain[k] = (uint8_t)clamp((1 + (bug("lee") ? 0 : .55) * tanh(lee / 12)) * (60 + t.h[k] / 30.0) - 130 * sh + 30 * fbm(s, 40, (tx * T + x) / 20.0, (ty * T + y) / 20.0, 2), 5.0, 250.0); }
        using Q = tuple<int, u64, int>; priority_queue<Q, vector<Q>, greater<Q>> pq; vector<char> done(T * T, 0); vector<int> seq, nx(T * T, -1);
        for (int k = 0; k < T * T; k++) if (sea[k]) { done[k] = 1; for (int d = 0; d < 8; d++) { int x = k % T + DX[d], y = k / T + DY[d]; if (x >= 0 && y >= 0 && x < T && y < T && !sea[y * T + x]) { pq.push({t.h[k], H(s, 50, tx * T + k % T, ty * T + k / T), k}); break; } } }
        while (!pq.empty()) { auto [h, _, k] = pq.top(); pq.pop(); if (!sea[k]) seq.push_back(k); for (int d = 0; d < 8; d++) { int x = k % T + DX[d], y = k / T + DY[d]; if (x < 0 || y < 0 || x >= T || y >= T) continue; int m = y * T + x; if (done[m]) continue; done[m] = 1; nx[m] = k; t.down[m] = KEY[7 - d]; if (t.h[m] < h && !bug("uphill")) t.h[m] = (int16_t)h; pq.push({(int)t.h[m], H(s, 50, tx * T + x, ty * T + y), m}); } }
        vector<int> acc(T * T, 0); for (int i = (int)seq.size() - 1; i >= 0; i--) { int k = seq[i]; acc[k] += t.rain[k] / 5; if (!sea[nx[k]]) acc[nx[k]] += acc[k]; }
        for (int k = 0; k < T * T; k++) if (!sea[k] && acc[k] >= 1500) t.flow[k] = acc[k]; else t.down[k] = '.';
        int g = gen; if (c) { g = c->gen; if (c->gen == 1 && S >= 9) { g = 2; for (auto& v : c->v) { ll nx_ = max(tx * T, min(v.x, tx * T + T - 1)), ny_ = max(ty * T, min(v.y, ty * T + T - 1)); if ((nx_ - v.x) * (nx_ - v.x) + (ny_ - v.y) * (ny_ - v.y) <= v.r * v.r) g = 1; } for (auto& q : c->ch) if (q[1] == "height" || q[1] == "found") { if (fdiv(stoll(q[2]), T) == tx && fdiv(stoll(q[3]), T) == ty) g = 1; } else { string b = "p" + to_string(tx) + "_" + to_string(ty) + "_"; if (q[2].rfind(b, 0) == 0) g = 1; } for (auto& l : c->lift) if (fdiv(l.first, T) == tx && fdiv(l.second, T) == ty) g = 2; if (bug("cells")) g = 2; if (bug("allold")) g = 1; } }
        if (S < 9) g = 1;
        if (g == 2 && t.land) { vector<int> ds(T * T, 99); deque<int> qq; for (int k = 0; k < T * T; k++) if (!sea[k]) ds[k] = 0, qq.push_back(k); while (!qq.empty()) { int k = qq.front(); qq.pop_front(); if (ds[k] >= 8) continue; for (int d = 0; d < 8; d++) { int x = k % T + DX[d], y = k / T + DY[d]; if (x < 0 || y < 0 || x >= T || y >= T) continue; int m = y * T + x; if (ds[m] == 99) ds[m] = ds[k] + 1, qq.push_back(m); } }
            for (int y = 1; y < T - 1; y++) for (int x = 1; x < T - 1; x++) { int k = y * T + x; if (sea[k] && ds[k] == 5 && noise(s, 60, (tx * T + x) / 9.0, (ty * T + y) / 9.0) > .3) t.reef[k] = 1, t.h[k] = -1; else if (sea[k] && ds[k] < 5) t.h[k] = max<int16_t>(t.h[k], -9); } } }
    if (hist && t.land && t.ev.empty()) history(*this, t);
    return t;
}

struct Box { ll x, y, w, h; };
static Box box(string s) { Box b; replace(s.begin(), s.end(), ',', ' '); istringstream i(s); i >> b.x >> b.y >> b.w >> b.h; return b; }
struct Cell { int h, flow; char down; int rain; bool reef; };
static Cell cell(World& w, ll x, ll y) { ll tx = fdiv(x, T), ty = fdiv(y, T); Tile& t = w.tile(tx, ty, false); int k = (int)((y - ty * T) * T + (x - tx * T)); Cell c{t.h[k], t.flow[k], t.down[k], t.rain[k], (bool)t.reef[k]}; if (w.c) for (auto& q : w.c->ch) if (q[1] == "height" && stoll(q[2]) == x && stoll(q[3]) == y) c.h = stoi(q[4]); if (bug("seam") && (x & 63) == 0 && c.flow) c.flow = 0, c.down = '.'; return c; }

static void put(ostream& o, World& w, Box b) {
    o << "atoll map\nseed " << w.seed << "\nbox " << b.x << " " << b.y << " " << b.w << " " << b.h << "\n"; vector<Cell> c; c.reserve(b.w * b.h); for (ll y = 0; y < b.h; y++) for (ll x = 0; x < b.w; x++) c.push_back(cell(w, b.x + x, b.y + y));
    auto L = [&](const char* n, function<void(Cell&)> f, bool sp) { o << "[" << n << "]\n"; for (ll y = 0; y < b.h; y++) { for (ll x = 0; x < b.w; x++) { if (sp && x) o << ' '; f(c[y * b.w + x]); } o << "\n"; } };
    L("height", [&](Cell& q) { o << q.h; }, true); L("water", [&](Cell& q) { o << (q.h <= 0 ? (q.reef ? 'r' : '~') : q.flow && S >= 2 ? '=' : '.'); }, false);
    if (S >= 2) { L("flow", [&](Cell& q) { o << q.flow; }, true); L("down", [&](Cell& q) { o << q.down; }, false); L("rain", [&](Cell& q) { o << q.rain; }, true); }
}

struct Hist { vector<Event> e; vector<Place> p; };
static bool apply(Hist& h, const vector<string>& q, int n) { int y = stoi(q[0]); string id = "x" + to_string(1000000 + n).substr(1); auto P = [&](const string& k) -> Place* { for (auto& p : h.p) if (p.id == k) return &p; return nullptr; }; auto tail = [&](size_t i) { string r; for (; i < q.size(); i++) r += (r.empty() ? "" : " ") + q[i]; return r; };
    if (q[1] == "found") { Place p{"c" + to_string(n), stoll(q[2]), stoll(q[3]), stoi(q[4]), true, stoi(q[5]), tail(6), id, y, ""}; h.p.push_back(p); h.e.push_back({id, y, "found", p.id, p.people, 0, p.reach, "players"}); return true; }
    if (q[1] == "height") return true; Place* p = P(q[2]); if (!p) return false;
    if (q[1] == "burn") { h.e.push_back({id, y, "fall", p->id, p->people, 0, 0, "players"}); p->lives = false; } else if (q[1] == "rename") p->name = tail(3); else if (q[1] == "take") { h.e.push_back({id, y, "take", p->id, stoi(q[3]), p->people, p->reach, "players"}); p->people = stoi(q[3]); } else return false; return true; }
static Hist gather(World& w, Box b) {       // everything within 40 cells of the box, then what touches it
    Hist h; for (ll ty = fdiv(b.y - 40, T); ty <= fdiv(b.y + b.h + 39, T); ty++) for (ll tx = fdiv(b.x - 40, T); tx <= fdiv(b.x + b.w + 39, T); tx++) { Tile& t = w.tile(tx, ty, true); h.e.insert(h.e.end(), t.ev.begin(), t.ev.end()); h.p.insert(h.p.end(), t.pl.begin(), t.pl.end()); }
    if (w.c) { int n = 0; for (auto& q : w.c->ch) { n++; apply(h, q, n); } } return h; }
static void cut(Hist& h, Box b) { set<string> t; auto island = [](const string& id) { auto k = id.rfind('_'); return k == string::npos ? id : id.substr(1, k - 1); };
    vector<Place> k; for (auto& p : h.p) { ll dx = max({b.x - p.x, p.x - (b.x + b.w - 1), 0ll}), dy = max({b.y - p.y, p.y - (b.y + b.h - 1), 0ll}); if (dx * dx + dy * dy <= (ll)p.reach * p.reach) t.insert(island(p.id)); } for (auto& p : h.p) if (t.count(island(p.id))) k.push_back(p);
    set<string> ids; for (auto& p : k) ids.insert(p.id); vector<Event> e; for (auto& x : h.e) if (ids.count(x.place) || (x.id[0] == 'e' && t.count(island(x.id)))) e.push_back(x); h.p = k; h.e = e; stable_sort(h.e.begin(), h.e.end(), [](auto& a, auto& b) { return make_pair(a.year, a.id) < make_pair(b.year, b.id); }); sort(h.p.begin(), h.p.end(), [](auto& a, auto& b) { return a.id < b.id; }); }

static map<string, vector<string>> readnames(string dir) { map<string, vector<string>> m; for (int i = 1; i <= 9; i++) { ifstream f(dir + "/" + to_string(i) + ".txt"); string l; while (getline(f, l)) { while (!l.empty() && isspace((unsigned char)l.back())) l.pop_back(); if (!l.empty() && l[0] != '#') m[to_string(i)].push_back(l); } } return m; }
static Campaign readc(string d) { Campaign c; c.dir = d; ifstream f(d + "/campaign.txt"); if (!f) throw runtime_error("no campaign in " + d); string l; while (getline(f, l)) { istringstream i(l); string k; i >> k; if (k == "seed") i >> c.seed; else if (k == "gen") i >> c.gen; else if (k == "visit") { Campaign::V v; i >> v.x >> v.y >> v.r; c.v.push_back(v); } else if (k == "lift") { ll x, y; i >> x >> y; c.lift.push_back({x, y}); } else if (k == "change") { vector<string> q; string a; while (i >> a) q.push_back(a); c.ch.push_back(q); } } return c; }
static void addline(const string& d, const string& l) { string p = d + "/campaign.txt", t; { ifstream f(p); stringstream s; s << f.rdbuf(); t = s.str(); } { ofstream o(p + ".new"); o << t << l << "\n"; } filesystem::rename(p + ".new", p); }

int main(int argc, char** argv) {
    vector<string> a(argv + 1, argv + argc); if (getenv("REF_BUG")) BUG = getenv("REF_BUG"); if (getenv("REF_S") && *getenv("REF_S")) S = atoi(getenv("REF_S")); map<string, string> o;
    for (size_t i = 0; i < a.size();) if (a[i].rfind("--", 0) == 0 && i + 1 < a.size()) { o[a[i].substr(2)] = a[i + 1]; a.erase(a.begin() + i, a.begin() + i + 2); } else i++;
    auto die = [](string m) { cerr << m << "\n"; return 2; }; if (a.empty()) return die("commands: map regions history campaign visit change handout atlas islands oldnames find route");
    try {
        string cmd = a[0]; Campaign C; World w; w.gen = o.count("gen") ? stoi(o["gen"]) : 2; if (o.count("campaign")) C = readc(o["campaign"]), w.c = &C, w.seed = C.seed; else if (a.size() > 1 && cmd != "campaign" && cmd != "lift" && cmd != "seen" && cmd != "visit" && cmd != "change" && cmd != "handout") w.seed = stoull(a[1]);
        w.names = readnames(o.count("names") ? o["names"] : "names"); if (S < 9) w.gen = 1;
        if (cmd == "map") { ofstream f(o["out"]); put(f, w, box(o["box"])); return 0; }
        if (cmd == "regions") { filesystem::create_directories(o["out-dir"]); ifstream f(o["list"]); ll x, y; while (f >> x >> y) { if (bug("order")) w.seed += w.made; ofstream g(o["out-dir"] + "/" + to_string(x) + "_" + to_string(y) + ".txt"); put(g, w, {x * 64, y * 64, 64, 64}); } return 0; }
        if (cmd == "history") { Box b = box(o["box"]); Hist h = gather(w, b); cut(h, b); string d = o["out-dir"]; filesystem::create_directories(d); { ofstream f(d + "/events.csv"); f << "id,year,event,place,people,other,reach,because\n"; for (auto& e : h.e) f << e.id << "," << e.year << "," << e.what << "," << e.place << "," << (e.people ? to_string(e.people) : "") << "," << (e.other ? to_string(e.other) : "") << "," << (e.reach ? to_string(e.reach) : "") << "," << e.because << "\n"; }
            { ofstream f(d + "/places.csv"); f << "place,x,y,people,state,reach,name\n"; for (auto& p : h.p) f << p.id << "," << p.x << "," << p.y << "," << p.people << "," << (p.lives ? "lives" : "ruin") << "," << p.reach << "," << p.name << "\n"; }
            ofstream f(d + "/owners.txt"); f << "atoll map\nseed " << w.seed << "\nbox " << b.x << " " << b.y << " " << b.w << " " << b.h << "\n[owner]\n"; for (ll y = b.y; y < b.y + b.h; y++) for (ll x = b.x; x < b.x + b.w; x++) { int own = 0; if (cell(w, x, y).h > 0) { const Place* best = nullptr; ll bd = 0; for (auto& p : h.p) if (p.lives) { ll d2 = (p.x - x) * (p.x - x) + (p.y - y) * (p.y - y); if (d2 > (ll)p.reach * p.reach) continue; if (!best || d2 < bd || (d2 == bd && make_pair(p.by, p.born) < make_pair(best->by, best->born))) best = &p, bd = d2; } if (best) own = best->people; } f << own << (x + 1 == b.x + b.w ? "\n" : " "); } return 0; }
        if (cmd == "campaign") { if (filesystem::exists(a[1] + "/campaign.txt")) return die("there is a campaign already"); filesystem::create_directories(a[1]); ofstream f(a[1] + "/campaign.txt"); f << "seed " << o["seed"] << "\n"; if (S >= 9) f << "gen 2\n"; return 0; }
        if (cmd == "visit") { C = readc(a[1]); addline(a[1], "visit " + a[2] + " " + a[3] + " " + a[4]); return 0; }
        if (cmd == "lift") { C = readc(a[1]); addline(a[1], "lift " + a[2] + " " + a[3]); return 0; }
        if (cmd == "at") { Cell c = cell(w, stoll(a[2]), stoll(a[3])); cout << "height " << c.h << "\n"; return 0; }
        if (cmd == "seen") { C = readc(a[1]); w.c = &C; w.seed = C.seed; set<pair<ll, ll>> q; for (auto& v : C.v) for (ll y = v.y - v.r; y <= v.y + v.r; y++) for (ll x = v.x - v.r; x <= v.x + v.r; x++) if ((x - v.x) * (x - v.x) + (y - v.y) * (y - v.y) <= v.r * v.r) q.insert({y, x}); ll l = 0; for (auto& [y, x] : q) l += cell(w, x, y).h > 0; cout << "cells " << q.size() << "\nland " << l << "\n"; return 0; }
        if (cmd == "change") { C = readc(a[1]); w.c = &C; w.seed = C.seed; string l; for (size_t i = 2; i < a.size(); i++) l += (l.empty() ? "" : " ") + a[i]; vector<string> q(a.begin() + 2, a.end()); if (q.size() < 3 || stoi(q[0]) < 1000) return die("YEAR WHAT ..., the year 1000 or later"); for (auto& c : C.ch) if (stoi(c[0]) > stoi(q[0])) return die("there is a later change already");
            if (q[1] == "height") { Cell c = cell(w, stoll(q[2]), stoll(q[3])); if (c.h <= 0 || c.flow) return die("only dry land can be dug or heaped up"); if (stoi(q[4]) < 1) return die("land stays land"); }
            else if (q[1] == "found") { if (cell(w, stoll(q[2]), stoll(q[3])).h <= 0) return die("nobody lives in the sea"); Box b{stoll(q[2]), stoll(q[3]), 1, 1}; Hist h = gather(w, b); for (auto& p : h.p) if (p.x == b.x && p.y == b.y) return die("there is " + p.id + " already"); if (stoi(q[4]) < 1 || stoi(q[4]) > 9 || stoi(q[5]) < 1 || stoi(q[5]) > 40 || q.size() < 7) return die("found X Y PEOPLE REACH NAME"); }
            else { Hist h; string id = q[2]; if (id[0] == 'p') { ll tx, ty; if (sscanf(id.c_str(), "p%lld_%lld_", &tx, &ty) == 2) h = gather(w, {tx * T + 128, ty * T + 128, 1, 1}); } else h = gather(w, {0, 0, 1, 1}); Place* p = nullptr; for (auto& x : h.p) if (x.id == id) p = &x; if (!p) return die("no place " + id); if (q[1] != "rename" && !p->lives) return die(id + " is a ruin"); if (q[1] == "take" && (q.size() != 4 || stoi(q[3]) < 1 || stoi(q[3]) > 9)) return die("the peoples are 1 to 9"); if (q[1] == "take" && stoi(q[3]) == p->people) return die("they live there already"); if (q[1] == "rename" && q.size() < 4) return die("rename PLACE NAME"); if (q[1] != "rename" && q[1] != "take" && q[1] != "burn") return die(q[1] + "?"); }
            addline(a[1], "change " + l); return 0; }
        if (cmd == "handout") { C = readc(a[1]); w.c = &C; w.seed = C.seed; Box b = box(o["box"]); ofstream f(o["out"]); for (ll y = b.y; y < b.y + b.h; y++) { for (ll x = b.x; x < b.x + b.w; x++) { bool seen = bug("leak"); for (auto& v : C.v) if ((x - v.x) * (x - v.x) + (y - v.y) * (y - v.y) <= v.r * v.r) seen = true; if (!seen) { f << '?'; continue; } Cell c = cell(w, x, y); f << (c.h <= 0 ? (c.reef ? 'r' : '~') : c.flow ? '=' : c.h >= 600 ? '^' : '.'); } f << "\n"; } return 0; }
        if (cmd == "atlas") { Box b = box(o["box"]); int s = stoi(o["scale"]); bool pl = o["places"] == "yes"; vector<int> np; ll W = b.w / s, HH = b.h / s; vector<int> hi(W * HH, -32768), la(W * HH, 0), fl(W * HH, 0); np.assign(W * HH, 0); vector<int16_t> all; if (bug("whole")) all.assign(b.w * b.h * 3, 1);
            for (ll ty = fdiv(b.y, T); ty <= fdiv(b.y + b.h - 1, T); ty++) for (ll tx = fdiv(b.x, T); tx <= fdiv(b.x + b.w - 1, T); tx++) { Tile& tt = w.tile(tx, ty, pl); if (pl) for (auto& p : tt.pl) if (p.lives && p.x >= b.x && p.x < b.x + b.w && p.y >= b.y && p.y < b.y + b.h) np[(p.y - b.y) / s * W + (p.x - b.x) / s]++; for (ll y = max(b.y, ty * T); y < min(b.y + b.h, ty * T + T); y++) for (ll x = max(b.x, tx * T); x < min(b.x + b.w, tx * T + T); x++) { Cell c = cell(w, x, y); ll k = (y - b.y) / s * W + (x - b.x) / s; hi[k] = max(hi[k], c.h); la[k] += c.h > 0; fl[k] = max(fl[k], c.flow); } }
            ofstream f(o["out"]); f << "atoll atlas\nseed " << w.seed << "\nbox " << b.x << " " << b.y << " " << b.w << " " << b.h << "\nscale " << s << "\n"; pair<const char*, vector<int>*> L[] = {{"high", &hi}, {"land", &la}, {"flow", &fl}, {"places", &np}}; for (auto& [n, v] : L) { if (v == &np && !pl) continue; f << "[" << n << "]\n"; for (ll y = 0; y < HH; y++) for (ll x = 0; x < W; x++) f << (*v)[y * W + x] << (x + 1 == W ? "\n" : " "); } return 0; }
        if (cmd == "islands") { Box b = box(o["box"]); vector<int> h(b.w * b.h); for (ll y = 0; y < b.h; y++) for (ll x = 0; x < b.w; x++) h[y * b.w + x] = cell(w, b.x + x, b.y + y).h; vector<char> d(b.w * b.h, 0); vector<tuple<ll, ll, ll, int>> R; for (ll k = 0; k < b.w * b.h; k++) if (h[k] > 0 && !d[k]) { vector<ll> q{k}; d[k] = 1; bool edge = false; ll top = k; for (size_t i = 0; i < q.size(); i++) { ll x = q[i] % b.w, y = q[i] / b.w; if (h[q[i]] > h[top] || (h[q[i]] == h[top] && q[i] < top)) top = q[i]; if (!x || !y || x == b.w - 1 || y == b.h - 1) edge = true; for (int e = 0; e < 8; e++) { ll X = x + DX[e], Y = y + DY[e]; if (X < 0 || Y < 0 || X >= b.w || Y >= b.h) continue; ll m = Y * b.w + X; if (h[m] > 0 && !d[m]) d[m] = 1, q.push_back(m); } } if (!edge) R.push_back({-(ll)q.size(), b.y + top / b.w, b.x + top % b.w, h[top]}); } sort(R.begin(), R.end()); cout << "x,y,height,land\n"; for (auto& [n, y, x, t] : R) cout << x << "," << y << "," << t << "," << -n << "\n"; return 0; }
        if (cmd == "oldnames") { Box b = box(o["box"]); Hist h = gather(w, b); cut(h, b); cout << "old,place,x,y,name\n"; for (auto& p : h.p) if (!p.old.empty()) cout << p.old << "," << p.id << "," << p.x << "," << p.y << "," << p.name << "\n"; return 0; }
        if (cmd == "route") { bool foot = o["on"] == "foot"; Box b = box(o["box"]); auto P = [&](string s) { Box q = box(s + ",1,1"); return (q.y - b.y) * b.w + q.x - b.x; }; ll A = P(o["from"]), Z = P(o["to"]); vector<Cell> c; for (ll y = 0; y < b.h; y++) for (ll x = 0; x < b.w; x++) c.push_back(cell(w, b.x + x, b.y + y)); vector<ll> d(b.w * b.h, 1ll << 60); vector<ll> pr(b.w * b.h, -1); priority_queue<pair<ll, ll>, vector<pair<ll, ll>>, greater<>> q; d[A] = 0; q.push({0, A}); while (!q.empty()) { auto [e, k] = q.top(); q.pop(); if (e > d[k]) continue; if (k == Z) break; for (int i = 0; i < 8; i++) { ll x = k % b.w + DX[i], y = k / b.w + DY[i]; if (x < 0 || y < 0 || x >= b.w || y >= b.h) continue; ll m = y * b.w + x; bool s1 = c[k].h <= 0, s2 = c[m].h <= 0; ll t; if (c[m].reef) continue; if (foot && (s1 || s2)) continue; if (s1 && s2) t = 5; else if (s1 != s2) t = 30; else { t = 15 + max(0, c[m].h - c[k].h) / 10; if (c[m].flow && !c[k].flow && !bug("ford")) t += 15; } if (DX[i] && DY[i]) t = t * 14 / 10; if (e + t < d[m]) d[m] = e + t, pr[m] = k, q.push({e + t, m}); } } if (d[Z] >= 1ll << 60) return die("no way"); cout << "minutes " << d[Z] << "\n"; vector<ll> r; for (ll k = Z; k >= 0; k = pr[k]) r.push_back(k); for (int i = (int)r.size() - 1; i >= 0; i--) cout << b.x + r[i] % b.w << " " << b.y + r[i] / b.w << "\n"; return 0; }
        return die(cmd + "?");
    } catch (exception& e) { return die(e.what()); }
}
