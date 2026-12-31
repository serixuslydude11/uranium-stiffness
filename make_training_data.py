"""Collect the Materials Project's stretched uranium crystals and write training.xyz.

You only need this to rebuild the file. It needs: pip install pyarrow requests
"""
import io
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pyarrow.parquet as pq
import requests
from ase import Atoms
from ase.calculators.singlepoint import SinglePointCalculator
from ase.io import write
from ase.units import GPa

STORE = "https://materialsproject-{}.s3.amazonaws.com/"
ELASTICITY = STORE.format("build") + (
    "collections/elasticity/version=2026-09-28/part-00000-05658061-4aba-4c90-8e2d-59b0527141f1-c000.zstd.parquet"
)
CALCULATIONS = STORE.format("parsed") + "core/tasks/part-0000{}-69435c4c-c5f2-4f31-908d-4df2fa9fe237-c000.zstd.parquet"
# Every uranium material we have a measurement for. The models must never train on these.
TEST_MATERIALS = {"U", "UC", "UN", "UO2", "UTe2", "UAs", "USb", "UCoAl"}
MAX_ATOMS = 20  # shortcut: bigger crystals are left out to keep training fast, add them if the result is unclear


class WebFile(io.RawIOBase):
    """A file on a web server that is read piece by piece, because the full set is about 7 GB."""

    def __init__(self, url):
        self.url, self.position, self.session = url, 0, requests.Session()
        self.size = int(self.session.head(url, timeout=30).headers["Content-Length"])

    def readable(self):
        return True

    def seekable(self):
        return True

    def tell(self):
        return self.position

    def seek(self, offset, whence=0):
        self.position = offset + (0, self.position, self.size)[whence]
        return self.position

    def readinto(self, buffer):
        end = min(self.position + len(buffer), self.size)
        if end <= self.position:
            return 0
        reply = self.session.get(self.url, headers={"Range": f"bytes={self.position}-{end - 1}"}, timeout=60)
        reply.raise_for_status()
        if reply.status_code != 206:
            raise RuntimeError("the server sent the whole file instead of a piece")
        buffer[: len(reply.content)] = reply.content
        self.position += len(reply.content)
        return len(reply.content)


def open_table(url):
    return pq.ParquetFile(io.BufferedReader(WebFile(url), 8 << 20))


def wanted_crystals():
    """The stress of every stretched uranium crystal, by calculation id."""
    columns = ["material_id", "formula_pretty", "elements", "nsites", "state", "fitting_data"]
    wanted = {}
    for row in open_table(ELASTICITY).read(columns=columns).to_pylist():
        if "U" not in row["elements"] or row["state"] != "successful" or row["nsites"] > MAX_ATOMS:
            continue
        if row["formula_pretty"] in TEST_MATERIALS:
            continue
        data = row["fitting_data"]
        for task, stress in zip(data["deformation_tasks"], data["cauchy_stresses"], strict=True):
            wanted[task] = (row["formula_pretty"], row["material_id"], stress)
    return wanted


def crystals_in(part, wanted):
    table, found = open_table(CALCULATIONS.format(part)), []
    for group in range(table.metadata.num_row_groups):
        tasks = table.read_row_group(group, columns=["task_id"])["task_id"].to_pylist()
        rows = [i for i, task in enumerate(tasks) if task in wanted]
        if not rows:
            continue
        for row in table.read_row_group(group, columns=["task_id", "output.structure", "run_type"]).take(rows).to_pylist():
            formula, material, stress = wanted[row["task_id"]]
            structure = row["output"]["structure"]
            atoms = Atoms(
                [site["species"][0]["element"] for site in structure["sites"]],
                scaled_positions=[site["abc"] for site in structure["sites"]],
                cell=structure["lattice"]["matrix"],
                pbc=True,
                info={"formula": formula, "material": material, "run_type": row["run_type"]},
            )
            s = np.array(stress) * GPa
            atoms.calc = SinglePointCalculator(atoms, stress=[s[0, 0], s[1, 1], s[2, 2], s[1, 2], s[0, 2], s[0, 1]])
            found.append(atoms)
    return found


if __name__ == "__main__":
    wanted = wanted_crystals()
    with ThreadPoolExecutor(7) as pool:
        crystals = [atoms for part in pool.map(lambda n: crystals_in(n, wanted), range(7)) for atoms in part]
    assert len(crystals) == len(wanted), "some crystals were not found"
    assert not TEST_MATERIALS & {atoms.info["formula"] for atoms in crystals}
    crystals.sort(key=lambda atoms: atoms.info["material"])
    write("training.xyz", crystals)
    print(f"{len(crystals)} crystals of {len({a.info['material'] for a in crystals})} materials written to training.xyz")
