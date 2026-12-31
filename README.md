# Why Machine-Learning Interatomic Potentials Mispredict Uranium Elastic Constants

**Question:** Why do universal machine-learning interatomic potentials (MLIPs) accurately predict the lattice parameters of uranium compounds while producing large elastic-constant errors, and how much additional data is needed to correct them?

**Status (26 December 2026):** All ten tests are complete and incorporated into `paper/paper-draft.docx`.

## What we found

- The best model, MACE-MPA-0, gets the size of 12 cubic compounds right to within 1.4%, but single stiffness numbers are up to 56% off, or 86% if NbN is counted, whose measurements are uncertain.
- The model's own error is clearly the bigger one for 5 of 14 materials, and narrowly for a sixth (TiN). UC is the only one with a large error that comes mainly from the calculation the model learned from.
- None of the three repairs we tried was dependable: extra training, a correction learned from measurements, and a better calculation for UC.
- Extra training also pushes C11 up in carbides and nitrides that need no push. It made TiC and HfC worse in all four runs (test 9), so a model must also be tested on compounds that were already too stiff.
- Adding 110 carbides and nitrides to the training stopped that push in ZrC and HfC, but not clearly in TiC. Adding 110 materials without carbon or nitrogen also stopped it, so a lack of carbides is not needed to explain it. UC kept its gain (test 10).
- For UC, correcting the calculation for the 5f electrons removes about a quarter of the miss, but C12 stays almost twice too high. An earlier version said it does not help. That came from a fault in the program Elk, found on 25 December (see `findings.md`).

`findings.md` has the full results and their limits.

## The ten tests

Each rule was written before its test. The numbers match Table 1 of the paper.

| | Question | Rule | Script | Results |
| --- | --- | --- | --- | --- |
| 1 | Do uranium's 5f electrons cause the error? | `hypothesis.md` | `stiffness.py`, then `stiffness.py --controls` | `results.csv`, `controls.csv` |
| 2 | Is the model or the calculation to blame? | `hypothesis-2.md` | `stiffness.py --test2`, `--test3` | `test2.csv`, `test3.csv` |
| 3 | Does extra training fix it? | `hypothesis-3.md` | `stiffness.py --bet3` | `bet3.csv` |
| 4 | Why do UC and UN improve? | `hypothesis-4.md` | `stiffness.py --bet4` | `bet4.csv` |
| 5 | Do calculations fail more often for uranium? | `hypothesis-failed-calculations.md` | `failed_calculations.py` | `failed-calculations.csv` |
| 6 | Can a few measurements correct the model? | `correction-rule.md` | `predict_new.py`, `correct.py` | `correction-new-predictions.csv`, `correction-results.csv`, `correction-curve.csv` |
| 7 | Can a better calculation fix UC? | `hypothesis-uc-calculation.md` | `uc_elk.py` | `uc-calculation.csv` |
| 8 | Does magnetic order fix UC? | `hypothesis-uc-magnetic.md` | `uc_magnetic.py` | `uc-magnetic.csv` |
| 9 | Does extra training make TiC and HfC worse? | `hypothesis-tic-hfc.md` | `stiffness.py --bet5` | `tic-hfc.csv` |
| 10 | Do added carbides and nitrides stop the push on C11? | `hypothesis-added-carbides.md` | `stiffness.py --bet6` | `added-carbides.csv` |

## Other files

- `measurements.csv`: measured values and where each one was quoted. `original_paper_checked` says `yes` if the original paper was read, `abstract` if the numbers were confirmed in its abstract, `one of two` if only one of two sources was read, and `no` if the value is only quoted by later papers.
- `calculations.csv`: the calculated stiffness that the models are compared with, mostly from the Materials Project.
- `training.xyz`: the training data. `make_training_data.py` rebuilds it from the Materials Project's public files.
- `added.xyz` and `added.csv`: the extra materials for test 10 and the list of them. `make_added_data.py` rebuilds both.
- `check_seed3.py` and `added-carbides-seed3.csv`: why one training run of test 10 kept the untrained model, and what its trained version would have given.
- `finetune.py`: gives MACE-MPA-0 extra training and saves a `model-….pt` file.
- `model-110.pt` and `model-110-1.pt` to `model-110-3.pt`: the four trained models for test 3, the first half of test 4, test 9 and test 10.
- `model-110-…-no-relatives.pt` and `model-110-…-no-others.pt`: the 16 trained models for the second half of test 4.
- `model-110-…-plus-carbides-nitrides.pt` and `model-110-…-plus-others.pt`: the eight trained models for test 10.
- `paper/`: the current draft, its four figures, and `figures.py`, which draws them from the result files.
- `requirements.txt`: the package versions. Keep them, because newer ones broke two of the models.
- `.venv` and `.tools`: hidden folders with the Python setup. The commands below rebuild them.

Units: size `a` is in angstrom, stiffness is in GPa.

## Run it

In Terminal, each time:

```sh
cd ~/Desktop/uranium-stiffness
source .venv/bin/activate
python3 stiffness.py --check
```

- Each `stiffness.py` run replaces its results file. Running it with no option replaces `results.csv`.
- `--bet3`, `--bet4`, `--bet5` and `--bet6` need the `model-….pt` files next to `stiffness.py`. Without them, train the models again with `finetune.py`, for example `python3 finetune.py 110 1` or `python3 finetune.py 110 0 no-relatives`. The `plus-…` kinds each need up to about 4 GB of memory.
- `python3 correct.py` and `python3 paper/figures.py` need only the result files, not the models.
- `make_training_data.py`, `make_added_data.py` and `failed_calculations.py` need extra packages: `.tools/bin/uv pip install pyarrow statsmodels`.
- `uc_elk.py` needs the free program Elk and takes about 6 hours. Its first lines explain the setup.
- `python3 uc_magnetic.py --fit` recalculates the magnetic results from `uc-magnetic.csv` and does not need Elk.

To set it up from the beginning (large downloads, so use Wi-Fi):

```sh
cd ~/Desktop/uranium-stiffness
python3 -m venv .tools
.tools/bin/pip install uv
.tools/bin/uv venv --clear --python 3.12
.tools/bin/uv pip install -r requirements.txt
source .venv/bin/activate
```

The MACE/CHGNet stack does not support Python 3.15 yet, so these commands install a separate project-local Python 3.12 environment without altering the system Python.

## Still open

- Some measured values are still only quoted from later papers. `findings.md` lists what was checked. These original papers could not be opened for free. The most useful are first:

| Material | Original paper | Why it matters |
| --- | --- | --- |
| NbN, TiN | Kim et al., [J. Appl. Phys. 72 (1992) 1805](https://doi.org/10.1063/1.351651) | Its NbN values decide the first half of test 2. If you can't get it, try the same group's [J. Mater. Res. 7 (1992) 2248](https://doi.org/10.1557/JMR.1992.2248), which uses their measured TiN and NbN values |
| UC | Routbort, [J. Nucl. Mater. 40 (1971) 17](https://doi.org/10.1016/0022-3115(71)90112-7); Graham, Nadler and Chang, J. Appl. Phys. 34 (1963) 1572 | UC is the main case where the calculation is to blame |
| UN | Salleh et al., J. Mater. Sci. 21 (1986) 2577 | One of the main uranium compounds |
| UAs, USb | Jackman et al., [Phys. Rev. B 33 (1986) 7144](https://doi.org/10.1103/PhysRevB.33.7144) | Large uncertainty, and the sources disagree on C12 of UAs |
| UO2, lower set | Fritz, "Elastic properties of UO2 at high pressure" (1976) | Small effect |
| ThO2 | Macedo, Capps and Wachtman, J. Am. Ceram. Soc. 47 (1964) 651 | Small effect, and a newer experiment already agrees |
| HfC | Weber, Phys. Rev. B 8 (1973) 5082 | May come from a model, not a direct measurement |

- [MACE-Osaka26](https://arxiv.org/abs/2603.03223), a universal MLIP trained for nuclear elements, has not been tested yet.
