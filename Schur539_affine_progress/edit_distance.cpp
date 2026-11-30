// Count compulsory edits among the old vertices when one vertex changes colour.
#include <algorithm>
#include <array>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

constexpr int n = 538;
using Word = std::array<int, n+1>;

int blocker_cost(const Word& w, int v, int c) {
    // Old c-coloured positions are vertices. Edges encode a+b=v or b-a=v.
    // Repeated summands force changes at 2v and v/2 separately.
    int cost = 0;
    std::array<bool,n+1> available{};
    std::array<bool,n+1> visited{};
    for (int a=1; a<=n; ++a) if (w[a]==c) {
        if (a==2*v || 2*a==v) ++cost;
        else available[a] = true;
    }
    for (int a=1; a<=n; ++a) if (available[a] && !visited[a]) {
        std::vector<int> todo{a};
        visited[a]=true;
        int size=0;
        while (!todo.empty()) {
            int b=todo.back(); todo.pop_back(); ++size;
            // The two possible neighbours are |b-v| and b+v.
            for (int t : {std::abs(b-v), b+v}) {
                if (t>=1 && t<=n && available[t] && !visited[t]) {
                    visited[t]=true; todo.push_back(t);
                }
            }
        }
        cost += size/2;
    }
    return cost;
}

int main() {
    std::string digits;
    while (std::cin >> digits) {
        if (digits.size()!=n) throw std::runtime_error("invalid word length");
        Word w{};
        for (int i=1; i<=n; ++i) {
            w[i]=digits[i-1]-'1';
            if(w[i]<0 || w[i]>=6) throw std::runtime_error("invalid colour");
        }
        std::array<int,6> pairs{}, extra{};
        for (int x=1; x<=(n+1)/2; ++x) {
            int y=n+1-x, c=w[x];
            if (w[y]!=c) continue;
            ++pairs[c];
            int need=n;
            for (int v : {x,y}) for (int other=0; other<6; ++other) if (other!=c) {
                need=std::min(need,blocker_cost(w,v,other));
            }
            extra[c]=std::max(extra[c],need);
        }
        for (int c=0; c<6; ++c) std::cout << pairs[c]+extra[c] << (c==5?'\n':' ');
    }
}
