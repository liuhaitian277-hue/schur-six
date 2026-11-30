// Scan shifted progressions at length 539. Build with a C++17 compiler.
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <vector>

constexpr int target = 539;

void scan(int length) {
    const std::string filename = "schur-7-lower-" + std::to_string(length) + ".txt";
    std::ifstream input(filename);
    if (!input) throw std::runtime_error("cannot open " + filename);
    std::vector<int> source(1, -1);  // No colour at residue zero.
    char digit;
    while (input >> digit) {
        if (digit < '0' || digit > '6') throw std::runtime_error("invalid source digit");
        source.push_back(digit - '0');
    }
    const int modulus = length + 1;
    if (static_cast<int>(source.size()) != modulus) throw std::runtime_error("wrong length");

    std::int64_t total = 0, rejected = 0, zero_offset = 0, nonzero_offset = 0;
    for (int step = 1; step < modulus; ++step) {
        if (modulus / std::gcd(modulus, step) < target) continue;
        std::vector<bool> hits_zero(modulus, false);
        for (int x = 1; x <= target; ++x) {
            hits_zero[(modulus - step * x % modulus) % modulus] = true;
        }
        for (int offset = 0; offset < modulus; ++offset) {
            if (hits_zero[offset]) continue;
            ++total;
            std::array<int, target + 1> colour{};
            std::array<bool, 7> bad{};
            int bad_count = 0;
            for (int z = 1; z <= target && bad_count < 3; ++z) {
                int c = source[(offset + step * z) % modulus];
                colour[z] = c;
                if (bad[c]) continue;
                for (int x = 1; x <= z / 2; ++x) {
                    if (colour[x] == c && colour[z - x] == c) {
                        bad[c] = true;
                        ++bad_count;
                        break;
                    }
                }
            }
            if (bad_count >= 3) ++rejected;
            else if (offset == 0) ++zero_offset;
            else ++nonzero_offset;
        }
    }
    std::cout << length << "  " << total << "  " << rejected << "  "
              << zero_offset << "  " << nonzero_offset << '\n';
    const std::array<std::int64_t, 4> observed{total, rejected, zero_offset, nonzero_offset};
    const std::array<std::int64_t, 4> expected = length == 1696
        ? std::array<std::int64_t, 4>{1963968, 1961794, 1696, 478}
        : std::array<std::int64_t, 4>{2202240, 2199862, 1776, 602};
    if (observed != expected) throw std::runtime_error("unexpected counts");
}

int main() {
    std::cout << "length  samplings  rejected_by_three_colours  zero_offset  nonzero_offset\n";
    scan(1696);
    scan(1778);
}
