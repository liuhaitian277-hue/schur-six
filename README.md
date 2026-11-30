# Obstructions to Extending Six-Colour Schur Partitions to 539

Haitian Liu (刘海天), 26 November 2026.

[English preprint](papers/Schur6_English.pdf) · [中文预印本](papers/Schur6_Chinese.pdf) · [LaTeX sources](manuscript/)

These results concern restricted attempts to construct a six-colouring of the integers from 1 to 539 with no monochromatic solution to `x + y = z`. The affine-sampling checks leave 626 candidate parameter pairs for the two source words studied. The manuscript also derives restrictions on equality in the upper bound of 1776, conditional on the cited Ramsey bound. The exact value of the sixth Schur number remains open.

## Reproduce the checks

Use Python 3.8 or later and a C++17 compiler. Set `CXX` to use a compiler other than `c++`. Run the following commands from the repository root.

```sh
python3 fetch_inputs.py
python3 verify_all.py
python3 verify_splice.py
```

The first command downloads the pinned Chen–Zhu–Long input and checks its SHA-256 digest. The second replays 101 LRAT refutations and 1,831 refutation trees, reconstructs the parameter screening at length 539, and checks witness words, distance bounds, and endpoint arithmetic. It ends with `All proof certificates and endpoint arithmetic verified.` The third checks 10,245,172 word-splice pairs across 12 cuts. The replays use the supplied Python and C++ checkers. For the Lean verification of the previously known lower bound of 538, see [Adam McKenna's upstream proof](https://github.com/mysticflounder/schur-538/blob/main/lean/SchurSix538.lean).

| Entry | Contents |
|---|---|
| `verify_schur6.py` | Distance bounds for the McKenna words and 30 small two-colour cores |
| [`Schur539/`](Schur539/) | 40 LRAT proofs for retention of three old classes |
| [`Schur6_536_limit/`](Schur6_536_limit/) | 61 LRAT proofs for zero-offset sampling and its exact maximum of 536 |
| [`Schur539_affine_progress/`](Schur539_affine_progress/) | The 538-term example, affine scan, refutation trees, distance checks, and the list of remaining parameter pairs |
| [`manuscript/`](manuscript/) | Chinese and English LaTeX sources |

To build the manuscripts, run `xelatex Schur6_English.tex` and `xelatex Schur6_Chinese.tex` twice each from `manuscript/`. The sources use Latin Modern, Nimbus Sans, and Noto Serif CJK SC.

## Data attribution

The `A.word` and `B.word` files are renamed copies of Adam McKenna's two 538-term witnesses. The example `affine538.word` was computed starting from McKenna's first word and retains the positions specified in the paper. These files are attributed to [McKenna's repository](https://github.com/mysticflounder/schur-538) and [publication](https://doi.org/10.5281/zenodo.23937655) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

The 1,696-term seven-colour word is due to Fred Rowley and the 1,778-term word to Luca Amaru. These inputs come from the [Schur certificates in Leaps in Bounds](https://github.com/daniel-munro/leaps-in-bounds/tree/main/certificates/schur) and are accompanied by the upstream [MIT notice](third-party/leaps-in-bounds-MIT.txt).

The 1,021 length-538 records are drawn from [Chen, Zhu and Long's follow-up data](https://github.com/jeffchen006/Schur-Number-6/tree/5148494527df1e61e199bad21018e9a0bebbf0e0/evolve538). The pinned input is fetched from that source at replay time.

## 中文复核说明

在仓库根目录先运行 `python3 fetch_inputs.py` 获取并核对第三方输入数据。接着运行 `python3 verify_all.py` 复核证书，再运行 `python3 verify_splice.py` 复核指定切分位置的拼接检验。第六舒尔数的精确值仍未确定。626 组指论文所研究的两个固定输入中尚未排除的平移取样参数对。
