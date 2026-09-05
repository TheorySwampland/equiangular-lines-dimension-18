// Exact threshold-clique search. Compile: c++ -O3 -std=c++17 this.cpp -o /tmp/core_geometry_clique
// Run: /tmp/core_geometry_clique graph.dimacs [target=23] [seconds=60] [anchor=0] [anchor2=0]
// Optional anchor is a 1-based vertex required in the clique; 0 means global.
// Or: graph.dimacs target seconds --edges edge-list.txt (one "u v" per line).
// EXCLUDED means exhaustive proof omega(G)<target; TIMEOUT makes no such claim.
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

using Bits = std::vector<uint64_t>;
using Clock = std::chrono::steady_clock;

static int first(const Bits& b) {
    for (size_t i = 0; i < b.size(); ++i)
        if (b[i]) return int(64 * i + __builtin_ctzll(b[i]));
    return -1;
}
static void reset(Bits& b, int v) { b[v / 64] &= ~(uint64_t(1) << (v % 64)); }
static void set(Bits& b, int v) { b[v / 64] |= uint64_t(1) << (v % 64); }
static bool test(const Bits& b, int v) { return (b[v / 64] >> (v % 64)) & 1; }
static int count(const Bits& b) {
    int n = 0;
    for (uint64_t x : b) n += __builtin_popcountll(x);
    return n;
}

struct Search {
    int n, words, target;
    double limit;
    std::vector<Bits> adj;
    std::vector<int> label, current, best;
    uint64_t nodes = 0;
    bool found = false, timeout = false;
    Clock::time_point start = Clock::now();

    double elapsed() const {
        return std::chrono::duration<double>(Clock::now() - start).count();
    }
    bool expired() {
        if (limit > 0 && elapsed() >= limit) timeout = true;
        return timeout;
    }
    // A color class is an independent set. Prefixes are bounded by colors[i].
    void color(const Bits& p, std::vector<int>& order, std::vector<int>& colors) {
        Bits left = p;
        int c = 0;
        while (first(left) >= 0) {
            ++c;
            Bits available = left;
            for (int v; (v = first(available)) >= 0;) {
                order.push_back(v);
                colors.push_back(c);
                reset(left, v);
                reset(available, v);
                for (int w = 0; w < words; ++w) available[w] &= ~adj[v][w];
            }
        }
    }
    void expand(Bits p) {
        ++nodes;
        if ((nodes & 1023) == 0 && expired()) return;
        if (current.size() > best.size()) best = current;
        if (int(current.size()) >= target) { found = true; return; }
        if (int(current.size()) + count(p) < target) return;
        std::vector<int> order, colors;
        order.reserve(count(p)); colors.reserve(order.capacity());
        color(p, order, colors);
        for (int i = int(order.size()) - 1; i >= 0; --i) {
            if (int(current.size()) + colors[i] < target) return;
            int v = order[i];
            current.push_back(v);
            Bits child(words);
            for (int w = 0; w < words; ++w) child[w] = p[w] & adj[v][w];
            expand(std::move(child));
            current.pop_back();
            if (found || timeout) return;
            reset(p, v);
        }
    }
};

int main(int argc, char** argv) {
    try {
        if (argc < 2 || argc > 6)
            throw std::runtime_error("usage: clique graph.dimacs [target=23] [seconds=60] [anchor=0] [anchor2=0]");
        Search s;
        s.target = argc >= 3 ? std::stoi(argv[2]) : 23;
        s.limit = argc >= 4 ? std::stod(argv[3]) : 60;
        bool batch = argc == 6 && std::string(argv[4]) == "--edges";
        int anchor = argc >= 5 && !batch ? std::stoi(argv[4]) : 0;
        int anchor2 = argc >= 6 && !batch ? std::stoi(argv[5]) : 0;
        if (s.target < 1) throw std::runtime_error("target must be positive");
        std::ifstream in(argv[1]);
        if (!in) throw std::runtime_error("cannot open graph");
        int n = -1; long long declared_edges = -1;
        std::vector<std::pair<int, int>> edges;
        std::string line;
        while (std::getline(in, line)) {
            std::istringstream row(line);
            char type;
            if (!(row >> type) || type == 'c') continue;
            if (type == 'p') {
                std::string kind;
                if (n >= 0 || !(row >> kind >> n >> declared_edges) || n < 0 || declared_edges < 0 ||
                    (kind != "edge" && kind != "col")) throw std::runtime_error("invalid problem line");
            } else if (type == 'e') {
                int u, v;
                if (!(row >> u >> v) || u < 1 || u > n || v < 1 || v > n || u == v)
                    throw std::runtime_error("invalid edge");
                edges.emplace_back(u - 1, v - 1);
            } else throw std::runtime_error("unknown DIMACS line");
        }
        if (n < 0 || static_cast<long long>(edges.size()) != declared_edges)
            throw std::runtime_error("missing header or edge count mismatch");
        if (anchor < 0 || anchor > n) throw std::runtime_error("invalid anchor");
        if (anchor2 < 0 || anchor2 > n || (anchor2 && (!anchor || anchor == anchor2)))
            throw std::runtime_error("invalid second anchor");
        std::vector<std::pair<int, int>> cases;
        if (batch) {
            std::ifstream edge_in(argv[5]);
            if (!edge_in) throw std::runtime_error("cannot open edge list");
            while (std::getline(edge_in, line)) {
                std::istringstream row(line);
                int u, v;
                if (!(row >> u >> v) || u < 1 || u > n || v < 1 || v > n || u == v)
                    throw std::runtime_error("invalid edge-list entry");
                cases.emplace_back(u, v);
            }
        } else cases.emplace_back(anchor, anchor2);
        const int words = (n + 63) / 64;
        std::vector<Bits> original(n, Bits(words));
        std::vector<int> degree(n, 0);
        for (auto [u, v] : edges) {
            if (test(original[u], v)) throw std::runtime_error("duplicate edge");
            set(original[u], v); set(original[v], u); ++degree[u]; ++degree[v];
        }
        // Every vertex in a target-clique survives iterative degree-(target-1) deletion.
        std::vector<bool> alive(n, true);
        std::vector<int> queue;
        for (int v = 0; v < n; ++v) if (degree[v] < s.target - 1) { alive[v] = false; queue.push_back(v); }
        for (size_t i = 0; i < queue.size(); ++i) {
            int v = queue[i];
            for (int u = 0; u < n; ++u)
                if (alive[u] && test(original[v], u) && --degree[u] < s.target - 1) {
                    alive[u] = false; queue.push_back(u);
                }
        }
        for (int v = 0; v < n; ++v) if (alive[v]) s.label.push_back(v);
        std::stable_sort(s.label.begin(), s.label.end(), [&](int a, int b) { return degree[a] > degree[b]; });
        s.n = int(s.label.size()); s.words = (s.n + 63) / 64;
        s.adj.assign(s.n, Bits(s.words));
        for (int i = 0; i < s.n; ++i)
            for (int j = 0; j < s.n; ++j) if (test(original[s.label[i]], s.label[j])) set(s.adj[i], j);
        size_t completed_cases = 0;
        for (auto anchors : cases) {
            anchor = anchors.first; anchor2 = anchors.second;
            s.current.clear();
            Bits p(s.words);
            for (int v = 0; v < s.n; ++v) set(p, v);
            bool anchor_survives = true;
            if (anchor) {
                auto it = std::find(s.label.begin(), s.label.end(), anchor - 1);
                anchor_survives = it != s.label.end();
                if (anchor_survives) {
                    int v = int(it - s.label.begin());
                    s.current.push_back(v);
                    p = s.adj[v];
                }
            }
            if (anchor2 && anchor_survives) {
                auto it = std::find(s.label.begin(), s.label.end(), anchor2 - 1);
                anchor_survives = it != s.label.end() && test(original[anchor - 1], anchor2 - 1);
                if (anchor_survives) {
                    int v = int(it - s.label.begin());
                    s.current.push_back(v);
                    for (int w = 0; w < s.words; ++w) p[w] &= s.adj[v][w];
                }
            }
            if (anchor_survives && !s.expired()) s.expand(std::move(p));
            if (s.found || s.timeout) break;
            ++completed_cases;
        }
        // Independently validate a reported witness against the original graph.
        for (size_t i = 0; i < s.best.size(); ++i)
            for (size_t j = 0; j < i; ++j)
                if (!test(original[s.label[s.best[i]]], s.label[s.best[j]]))
                    throw std::runtime_error("internal invalid clique");
        std::cout << "{\"status\":\"" << (s.found ? "WITNESS" : s.timeout ? "TIMEOUT" : "EXCLUDED")
                  << "\",\"scope\":\"" << (batch ? "edge_list" : anchor2 ? "edge" : anchor ? "anchor" : "global") << "\",\"anchor\":" << anchor
                  << ",\"anchor2\":" << anchor2
                  << ",\"case_count\":" << cases.size() << ",\"completed_cases\":" << completed_cases
                  << ",\"target\":" << s.target << ",\"vertices\":" << n
                  << ",\"edges\":" << edges.size() << ",\"core_vertices\":" << s.n
                  << ",\"nodes\":" << s.nodes << ",\"seconds\":" << s.elapsed()
                  << ",\"lower_bound\":" << s.best.size() << ",\"clique\":[";
        for (size_t i = 0; i < s.best.size(); ++i) {
            if (i) std::cout << ',';
            std::cout << s.label[s.best[i]] + 1;
        }
        std::cout << ']';
        if (!s.found && !s.timeout) std::cout << ",\"upper_bound\":" << s.target - 1;
        std::cout << "}\n";
        return 0;
    } catch (const std::exception& e) {
        std::cerr << "error: " << e.what() << '\n';
        return 2;
    }
}
