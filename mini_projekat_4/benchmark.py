"""Mjerenje, profilisanje i poređenje implementacija (timeit + cProfile)."""
import cProfile
import csv
import io
import math
import pstats
import timeit

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402

import pi_metode as pm  # noqa: E402

N = 5_000_000
TOLERANCIJA = 0.01  # rezultat mora ostati oko 3,14


def izmjeri(fn, ponavljanja: int, zagrijavanje: bool = False) -> tuple[float, float]:
    """Vraća (najbolje vrijeme u sekundama, rezultat)."""
    if zagrijavanje:
        fn()  # prvi poziv Numbe uključuje kompajliranje, pa se ne mjeri
    vrijeme = min(timeit.repeat(fn, number=1, repeat=ponavljanja))
    return vrijeme, fn()


def profilisi() -> str:
    """cProfile: pokazuje gdje se troši vrijeme u polaznoj verziji."""
    pr = cProfile.Profile()
    pr.enable()
    pm.pi_python(1_000_000)
    pr.disable()
    izlaz = io.StringIO()
    pstats.Stats(pr, stream=izlaz).sort_stats('tottime').print_stats(6)
    return izlaz.getvalue()


def po_velicini() -> list[tuple[int, float, float]]:
    """Isto poređenje za više veličina ulaza (da se vidi da ubrzanje nije slučajno)."""
    redovi = []
    for n in (100_000, 1_000_000, 5_000_000):
        tp = min(timeit.repeat(lambda: pm.pi_python(n), number=1, repeat=3 if n < N else 1))
        tn = min(timeit.repeat(lambda: pm.pi_numpy(n), number=1, repeat=5))
        redovi.append((n, tp, tn))
    return redovi


def main() -> None:
    kandidati = [('Python petlja (polazna)', lambda: pm.pi_python(N), 1, False),
                 ('NumPy (vektorizacija)', lambda: pm.pi_numpy(N), 5, False)]
    if pm._unutra_numba is not None:
        kandidati.append(('Numba (@njit)', lambda: pm.pi_numba(N), 5, True))
    else:
        print('Numba nije instalirana, preskačem (pip install numba).')

    redovi = []
    for naziv, fn, ponavljanja, zagrijavanje in kandidati:
        vrijeme, rezultat = izmjeri(fn, ponavljanja, zagrijavanje)
        redovi.append((naziv, vrijeme, rezultat))
        assert abs(rezultat - math.pi) < TOLERANCIJA, f'{naziv}: rezultat {rezultat}'
        print(f'{naziv:26s} {vrijeme:8.4f} s   pi ~ {rezultat:.5f}')

    osnova = redovi[0][1]
    with open('rezultati.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['implementacija', 'vrijeme_s', 'ubrzanje', 'pi'])
        for naziv, t, r in redovi:
            w.writerow([naziv, f'{t:.4f}', f'{osnova / t:.1f}', f'{r:.5f}'])
    with open('rezultati.md', 'w', encoding='utf-8') as f:
        f.write(f'| Implementacija | Vrijeme (s), n={N:,} | Ubrzanje | Procjena pi |\n|---|---|---|---|\n')
        for naziv, t, r in redovi:
            f.write(f'| {naziv} | {t:.4f} | {osnova / t:.1f}x | {r:.5f} |\n')

    with open('rezultati_po_n.md', 'w', encoding='utf-8') as f:
        f.write('| n | Python petlja (s) | NumPy (s) | Ubrzanje |\n|---|---|---|---|\n')
        for n, tp, tn in po_velicini():
            f.write(f'| {n:,} | {tp:.4f} | {tn:.4f} | {tp / tn:.1f}x |\n')

    with open('profil.txt', 'w', encoding='utf-8') as f:
        f.write(profilisi())

    fig, ax = plt.subplots(figsize=(7, 3.2))
    nazivi = [r[0] for r in redovi]
    ax.barh(nazivi, [osnova / r[1] for r in redovi], color='#2F5597')
    ax.set_xscale('log')
    ax.set_xlabel('Ubrzanje u odnosu na Python petlju (puta, log skala)')
    ax.invert_yaxis()
    fig.tight_layout()
    fig.savefig('ubrzanje.png', dpi=150)
    print('Sačuvano: rezultati.csv, rezultati.md, profil.txt, ubrzanje.png')


if __name__ == '__main__':
    main()
