// The fewest steps a second way, with nothing shared with refgrid.cpp: for a sum of steps, all ways to split it among the robots; for each split, all ways of each robot with
// exactly that length, walked through together time after time. The first sum that has a solution is the best. One square to visit per robot; .closed files with times only.
// usage: joint FLOOR TEAM
#include <cstdio>
#include <fstream>
#include <functional>
#include <map>
#include <set>
#include <sstream>
#include <string>
#include <unordered_set>
#include <vector>
using namespace std; using S = string;
int main(int, char** v) {
  ifstream f(v[1]), t(v[2]), z(S(v[1]).substr(0, S(v[1]).rfind('.')) + ".closed"); vector<S> g; S l; while (getline(f, l)) if (!l.empty()) g.push_back(l); int W = g[0].size(); auto sq = [&](const S& w) { int x, y; sscanf(w.c_str(), "%d,%d", &x, &y); return y * W + x; };
  map<int, vector<pair<int, int>>> shut; while (z && getline(z, l)) { istringstream i(l); S w; if (l[0] == '#' || !(i >> w)) continue; int a, b; sscanf(w.c_str(), "%d..%d", &a, &b); while (i >> w) shut[sq(w)].push_back({a, b}); }
  vector<int> A, Z; while (getline(t, l)) { istringstream i(l); S n, a, x, b; if (l.empty() || l[0] == '#') continue; i >> n >> a >> x >> b; A.push_back(sq(a)); Z.push_back(sq(b)); } int n = A.size();
  auto ok = [&](int c, int t) { if (g[c / W][c % W] != '.') return false; for (auto& p : shut[c]) if (t >= p.first && t <= p.second) return false; return true; };
  // layer[i][c][t]: squares robot i can stand on at t if it arrives for good exactly at c
  vector<map<int, vector<set<int>>>> LA(n); auto layers = [&](int i, int c) -> vector<set<int>>& { auto it = LA[i].find(c); if (it != LA[i].end()) return it->second; vector<set<int>> F(c + 1), R(c + 1); F[0] = {A[i]}; for (int t = 1; t <= c; t++) for (int a : F[t - 1]) for (int o : {0, 1, -1, W, -W}) if (ok(a + o, t)) F[t].insert(a + o);
    bool end = F[c].count(Z[i]); for (int t = c; t < 80; t++) if (!ok(Z[i], t)) end = false; if (end) { R[c] = {Z[i]}; for (int t = c - 1; t >= 0; t--) for (int a : F[t]) { if (t == c - 1 && a == Z[i]) continue; for (int o : {0, 1, -1, W, -W}) if (R[t + 1].count(a + o)) { R[t].insert(a); break; } } } else R.assign(c + 1, {}); return LA[i][c] = R; };
  auto together = [&](const vector<int>& who, const vector<int>& c) { int k = who.size(), T = 0; for (int x : c) T = max(T, x); vector<vector<set<int>>*> L; for (int i = 0; i < k; i++) { L.push_back(&layers(who[i], c[i])); if ((*L[i])[0].empty()) return false; } unordered_set<S> dead; vector<int> p; for (int i : who) p.push_back(A[i]);
    function<bool(int, vector<int>&)> go = [&](int t, vector<int>& p) { if (t == T) return true; S key(1, (char)t); for (int x : p) key += (char)x, key += (char)(x >> 8); if (dead.count(key)) return false; vector<int> q(k);
      function<bool(int)> pick = [&](int i) { if (i == k) { vector<int> r = q; return go(t + 1, r); } for (int o : {0, 1, -1, W, -W}) { int b = p[i] + o; if (t + 1 >= c[i] ? b != Z[who[i]] || (t >= c[i] && o) : !(*L[i])[t + 1].count(b)) continue; bool fine = true; for (int j = 0; j < i && fine; j++) if (q[j] == b || (q[j] == p[i] && b == p[j])) fine = false; if (!fine) continue; q[i] = b; if (pick(i + 1)) return true; } return false; };
      if (pick(0)) return true; dead.insert(key); return false; }; return go(0, p); };
  vector<int> mn(n); int base = 0; for (int i = 0; i < n; i++) { int c = 0; while (layers(i, c)[0].empty()) if (++c > 90) { puts("none"); return 1; } mn[i] = c; base += c; }
  map<array<int, 4>, bool> two; auto pair2 = [&](int i, int a, int j, int b) { array<int, 4> k{i, a, j, b}; auto it = two.find(k); return it != two.end() ? it->second : two[k] = together({i, j}, {a, b}); };
  map<array<int, 6>, bool> three; auto tri = [&](int h, int x, int i, int a, int j, int b) { array<int, 6> k{h, x, i, a, j, b}; auto it = three.find(k); return it != three.end() ? it->second : three[k] = together({h, i, j}, {x, a, b}); };
  vector<int> all; for (int i = 0; i < n; i++) all.push_back(i);
  for (int D = 0; D < 60; D++) { vector<int> c(n); long tried = 0; function<bool(int, int)> split = [&](int i, int left) { if (i == n) { if (left) return false; tried++; return together(all, c); } for (int x = i == n - 1 ? left : 0; x <= left; x++) { c[i] = mn[i] + x; if (layers(i, c[i])[0].empty()) continue; bool fine = true; for (int j = 0; j < i && fine; j++) fine = pair2(j, c[j], i, c[i]); for (int h = 0; h < i && fine; h++) for (int j = h + 1; j < i && fine; j++) fine = tri(h, c[h], j, c[j], i, c[i]); if (fine && split(i + 1, left - x)) return true; } return false; };
    bool y = split(0, D); fprintf(stderr, "%d: %ld splits\n", base + D, tried); if (y) { printf("%d\n", base + D); return 0; } }
}
