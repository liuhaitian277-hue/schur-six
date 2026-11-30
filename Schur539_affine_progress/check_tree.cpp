// Check a refutation by fixing colours and explicitly computing integer sums
// and differences. Each internal node must cover every remaining colour.
#include <array>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

constexpr int limit = 539;
constexpr int colours = 6;
constexpr int all = (1 << colours) - 1;
void require(bool value, const char* message) {
    if (!value) throw std::runtime_error(message);
}
bool single(int mask) { return mask && !(mask & (mask - 1)); }

struct Position {
    std::array<unsigned char, limit + 1> domain{};
    std::array<bool, limit + 1> assigned{};
    std::array<std::vector<int>, colours> sets;
    std::vector<int> pending;
    bool conflict = false;
    Position() { domain.fill(all); }

    void forbid(int x, int c) {
        if (x < 1 || x > limit || !(domain[x] & (1 << c))) return;
        domain[x] &= ~(1 << c);
        if (!domain[x]) conflict = true;
        else if (single(domain[x]) && !assigned[x]) pending.push_back(x);
    }

    void force(int x, int c) {
        if (!(domain[x] & (1 << c))) { conflict = true; return; }
        domain[x] = 1 << c;
        if (!assigned[x]) pending.push_back(x);
    }

    void propagate() {
        while (!pending.empty() && !conflict) {
            int x = pending.back();
            pending.pop_back();
            if (assigned[x]) continue;
            require(single(domain[x]), "pending position has several colours");
            int c = 0;
            while (!(domain[x] & (1 << c))) ++c;
            assigned[x] = true;
            forbid(2 * x, c);
            if (x % 2 == 0) forbid(x / 2, c);
            for (int a : sets[c]) {
                forbid(a + x, c);
                forbid(std::abs(a - x), c);
            }
            sets[c].push_back(x);
        }
    }
};

void check(std::istream& proof, const Position& current) {
    int token;
    require(bool(proof >> token), "truncated branch");
    if (token == 0) {
        require(current.conflict, "leaf without a contradiction");
        return;
    }
    int x = token / 64, mask = token % 64;
    require(x >= 1 && x <= limit && mask > 0, "invalid split");
    require(!current.conflict && !current.assigned[x] && mask == current.domain[x],
            "split does not cover exactly the available colours");
    for (int c = 0; c < colours; ++c) if (mask & (1 << c)) {
        Position child = current;
        child.force(x, c);
        child.propagate();
        check(proof, child);
    }
}

int main(int argc, char** argv) {
    require(argc == 3, "expected a position file and a proof file");
    std::ifstream positions(argv[1]), proofs(argv[2]);
    require(positions && proofs, "cannot open input");
    int id, count = 0, previous = -1;
    std::string pins, line;
    while (positions >> id >> pins) {
        require(id > previous && pins.size() == limit, "invalid problem record");
        previous = id;
        require(bool(std::getline(proofs, line)), "missing proof");
        std::istringstream stream(line);
        int proof_id;
        require(bool(stream >> proof_id) && proof_id == id, "incorrect proof identifier");
        Position at_root;
        for (int x = 1; x <= limit; ++x) {
            int digit = pins[x - 1] - '0';
            require(digit >= 0 && digit <= colours, "invalid colour");
            if (digit) at_root.force(x, digit - 1);
        }
        at_root.propagate();
        check(stream, at_root);
        std::string extra;
        require(!(stream >> extra), "unexpected trailing proof steps");
        ++count;
    }
    require(positions.eof(), "unreadable position record");
    require(!std::getline(proofs, line), "extra proof record");
    std::cout << count << " checked refutations\n";
}
