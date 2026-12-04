"""Skaliranje na veći posao pomoću Dask-a: isti izračun podijeljen u dijelove."""
import csv
import math
import os
import time

import dask
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402

from pi_metode import broji_unutra_numpy  # noqa: E402

N_UKUPNO = 100_000_000   # 20x veći posao od mjerenja u benchmark.py
DIO = 2_000_000          # veličina jednog dijela (chunk)


def pi_dask(n_ukupno: int, dio: int, radnici: int) -> float:
    """Svaki dio je zaseban zadatak; zbir brojeva tačaka u krugu daje pi."""
    zadaci = [dask.delayed(broji_unutra_numpy)(dio, seed)
              for seed in range(n_ukupno // dio)]
    unutra = dask.delayed(sum)(zadaci).compute(scheduler='processes', num_workers=radnici)
    return 4 * unutra / (dio * len(zadaci))


def main() -> None:
    radnici_lista = sorted({1, 2, 4, os.cpu_count() or 1})
    redovi = []
    for radnici in radnici_lista:
        pocetak = time.perf_counter()
        pi = pi_dask(N_UKUPNO, DIO, radnici)
        trajanje = time.perf_counter() - pocetak
        assert abs(pi - math.pi) < 0.001, f'neočekivan rezultat: {pi}'
        redovi.append((radnici, trajanje, pi))
        print(f'radnika: {radnici:2d}  vrijeme: {trajanje:7.2f} s  pi ~ {pi:.5f}')

    t1 = redovi[0][1]
    with open('dask_rezultati.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['radnika', 'vrijeme_s', 'ubrzanje', 'pi'])
        for r, t, pi in redovi:
            w.writerow([r, f'{t:.2f}', f'{t1 / t:.2f}', f'{pi:.5f}'])
    with open('dask_rezultati.md', 'w', encoding='utf-8') as f:
        f.write(f'| Radnika | Vrijeme (s), n={N_UKUPNO:,} | Ubrzanje | Procjena pi |\n|---|---|---|---|\n')
        for r, t, pi in redovi:
            f.write(f'| {r} | {t:.2f} | {t1 / t:.2f}x | {pi:.5f} |\n')

    fig, ax = plt.subplots(figsize=(6, 3.2))
    ax.plot([r[0] for r in redovi], [t1 / r[1] for r in redovi], 'o-', label='izmjereno')
    ax.plot([r[0] for r in redovi], [r[0] for r in redovi], '--', label='idealno')
    ax.set_xlabel('Broj radnika')
    ax.set_ylabel('Ubrzanje')
    ax.legend()
    fig.tight_layout()
    fig.savefig('dask_skaliranje.png', dpi=150)
    print('Sačuvano: dask_rezultati.csv, dask_rezultati.md, dask_skaliranje.png')


if __name__ == '__main__':   # obavezno na Windowsu zbog procesa
    main()
