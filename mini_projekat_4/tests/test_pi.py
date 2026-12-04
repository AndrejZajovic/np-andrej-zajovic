import math

import pytest

import pi_metode as pm

N = 1_000_000
TOL = 0.01


@pytest.mark.parametrize('fn', [pm.pi_python, pm.pi_numpy])
def test_procjena_je_oko_pi(fn):
    assert abs(fn(N) - math.pi) < TOL


def test_isti_seed_daje_isti_rezultat():
    assert pm.pi_numpy(100_000, seed=3) == pm.pi_numpy(100_000, seed=3)
    assert pm.pi_python(10_000, seed=3) == pm.pi_python(10_000, seed=3)


def test_razlicit_seed_daje_razlicit_rezultat():
    assert pm.pi_numpy(100_000, seed=1) != pm.pi_numpy(100_000, seed=2)


@pytest.mark.parametrize('fn', [pm.pi_python, pm.pi_numpy])
@pytest.mark.parametrize('n', [0, -5])
def test_neispravan_n_podize_value_error(fn, n):
    with pytest.raises(ValueError):
        fn(n)


def test_broj_tacaka_unutra_je_u_granicama():
    unutra = pm.broji_unutra_numpy(10_000, seed=0)
    assert 0 < unutra < 10_000


def test_najmanji_n_radi():
    assert pm.pi_numpy(1) in (0.0, 4.0)


def test_numba_daje_pi():
    pytest.importorskip('numba')
    assert abs(pm.pi_numba(N) - math.pi) < TOL


def test_dask_daje_pi_na_malom_poslu():
    pytest.importorskip('dask')
    from dask_skaliranje import pi_dask
    assert abs(pi_dask(8_000_000, 2_000_000, radnici=2) - math.pi) < 0.01
