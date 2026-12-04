"""Procjena broja pi Monte Carlo metodom: isti algoritam u tri implementacije.

Ideja: slučajne tačke u jediničnom kvadratu, udio onih u četvrtini kruga
(x*x + y*y <= 1) pomnožen sa 4 daje procjenu broja pi.
"""
import random

import numpy as np

try:
    from numba import njit
except ImportError:  # numba nije obavezna za pokretanje ostatka projekta
    njit = None


def _provjeri(n: int) -> None:
    if n <= 0:
        raise ValueError('n mora biti pozitivan broj')


# 1) Polazna verzija: čista Python petlja (usko grlo je upravo ova petlja)
def pi_python(n: int, seed: int = 0) -> float:
    _provjeri(n)
    rng = random.Random(seed)
    unutra = 0
    for _ in range(n):
        x, y = rng.random(), rng.random()
        if x * x + y * y <= 1:
            unutra += 1
    return 4 * unutra / n


# 2) NumPy: vektorizacija, petlju izvršava kompajlirani kod
def broji_unutra_numpy(n: int, seed: int = 0) -> int:
    rng = np.random.default_rng(seed)
    x = rng.random(n)
    y = rng.random(n)
    return int(np.count_nonzero(x * x + y * y <= 1.0))


def pi_numpy(n: int, seed: int = 0) -> float:
    _provjeri(n)
    return 4 * broji_unutra_numpy(n, seed) / n


# 3) Numba: ista petlja kao u Pythonu, ali kompajlirana pri prvom pozivu
if njit is not None:
    @njit
    def _unutra_numba(n, seed):
        np.random.seed(seed)
        unutra = 0
        for _ in range(n):
            x = np.random.random()
            y = np.random.random()
            if x * x + y * y <= 1.0:
                unutra += 1
        return unutra
else:
    _unutra_numba = None


def pi_numba(n: int, seed: int = 0) -> float:
    if _unutra_numba is None:
        raise ImportError('Numba nije instalirana: pip install numba')
    _provjeri(n)
    return 4 * _unutra_numba(n, seed) / n
