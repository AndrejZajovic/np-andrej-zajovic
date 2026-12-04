# Mini projekat 4: optimizacija i skaliranje

Predmet: Napredno programiranje (FIST4NP), Univerzitet Donja Gorica
Autor: Andrej Zajović

U ovom projektu ubrzavam sporu funkciju: procjenu broja pi Monte Carlo metodom (zadata funkcija iz vježbe). Slučajne tačke bacam u jedinični kvadrat, a udio onih koje upadnu u četvrtinu kruga (`x*x + y*y <= 1`) pomnožen sa 4 daje procjenu broja pi.

## Struktura

```
mini_projekat_4/
├── pi_metode.py          # tri implementacije istog algoritma (Python, NumPy, Numba)
├── benchmark.py          # timeit mjerenje, cProfile, tabele i grafik ubrzanja
├── dask_skaliranje.py    # skaliranje na veći posao pomoću Dask-a
├── tests/test_pi.py      # pytest testovi
├── rezultati.md, rezultati.csv, rezultati_po_n.md, profil.txt, ubrzanje.png   # izlaz benchmark.py
├── requirements.txt
└── README.md
```

## Pokretanje

```bash
python -m venv .venv
.venv\Scripts\activate          # Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt

python benchmark.py             # mjerenje, profilisanje, tabele i grafik
python dask_skaliranje.py       # skaliranje pomoću Dask-a
pytest -v
```

## Postupak (ciklus optimizacije)

1. **Mjerenje:** `timeit` na polaznoj Python petlji (n = 5 000 000), uzimam najbolje vrijeme od više ponavljanja.
2. **Usko grlo:** `cProfile` pokazuje gdje se troši vrijeme (vidi niže).
3. **Izmjena, jedna po jedna:**
   - **NumPy:** vektorizacija, petlju izvršava kompajlirani kod umjesto Pythona.
   - **Numba:** ista petlja sa dekoratorom `@njit`, koja se kompajlira pri prvom pozivu (prvi poziv ne mjerim).
4. **Verifikacija:** svaka verzija mora dati procjenu u granici 0,01 od broja pi (`benchmark.py` prekida rad ako nije tako), a isto provjeravaju i testovi. Verzije koriste različite generatore slučajnih brojeva, pa rezultati nijesu identični broj po broj, nego statistički isti (oko 3,14).
5. **Skaliranje:** isti izračun dijelim na dijelove i izvršavam u Dask-u (vidi niže).

## Okruženje mjerenja

Mjerenja su izvršena na Linux okruženju (Python 3.12.3, NumPy 2.5.4, jedno procesorsko jezgro). Vremena variraju od pokretanja do pokretanja; u više pokretanja ubrzanje NumPy verzije bilo je između 8 i 12 puta. Apsolutna vremena zavise od računara, pa je smisleno upoređivati odnose.

## Rezultati

Procjena pi za n = 5 000 000 (rezultat posljednjeg pokretanja):

| Implementacija | Vrijeme (s) | Ubrzanje | Procjena pi |
|---|---|---|---|
| Python petlja (polazna) | 0.8201 | 1.0x | 3.14148 |
| NumPy (vektorizacija) | 0.0664 | 12.4x | 3.14158 |

![Ubrzanje](ubrzanje.png)

Ista dva pristupa za različite veličine ulaza:

| n | Python petlja (s) | NumPy (s) | Ubrzanje |
|---|---|---|---|
| 100,000 | 0.0142 | 0.0007 | 19.5x |
| 1,000,000 | 0.1535 | 0.0121 | 12.7x |
| 5,000,000 | 0.7835 | 0.0848 | 9.2x |

NumPy je u svim mjerenjima bio najmanje 8 puta brži uz isti rezultat, što ispunjava uslov ubrzanja od najmanje 5 puta.

## Profilisanje (cProfile, n = 1 000 000)

```
         2000008 function calls in 0.668 seconds
   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        1    0.419    0.419    0.668    0.668 pi_metode.py:22(pi_python)
  2000000    0.248    0.000    0.248    0.000 {method 'random' of '_random.Random' objects}
```

Usko grlo je petlja u funkciji `pi_python`: oko 63% vremena troši sama petlja (poređenja, množenja, brojač), a oko 37% dva poziva `random()` po iteraciji, ukupno dva miliona poziva. Sve ostalo je zanemarljivo. Zato se isplati zamijeniti petlju, a ne mijenjati okolni kod.

## Numba

Verzija `pi_numba` je ista petlja kao u polaznoj funkciji, sa dekoratorom `@njit`, koja se kompajlira pri prvom pozivu. Uključena je u `benchmark.py`: kada je Numba instalirana, automatski se dodaje u tabelu i na grafik, a pripadajući test `test_numba_daje_pi` se tada izvršava. Tabele iznad prikazuju Python i NumPy verziju, jer je mjerenje izvršeno u okruženju bez Numbe.

## Dask skaliranje

`dask_skaliranje.py` dijeli posao od 100 miliona tačaka (20 puta veći od mjerenja gore) na 50 dijelova po 2 miliona. Svaki dio je zaseban zadatak (`dask.delayed`), zbir brojeva tačaka u krugu daje procjenu, a izvršavanje ide kroz `processes` raspoređivač sa 1, 2, 4 i svim dostupnim jezgrima. Skripta provjerava rezultat (procjena u granici 0,001 od broja pi) i sprema tabelu i grafik ubrzanja (`dask_rezultati.md`, `dask_skaliranje.png`).

Rezultati skaliranja nijesu uključeni u ovu verziju izvještaja, jer mjerenje ubrzanja zahtijeva računar sa više jezgara, a skripta ih generiše pri pokretanju. Očekivano ponašanje: ubrzanje raste sa brojem jezgara, ali ostaje ispod idealnog linearnog, jer postoji serijski dio (podjela posla, pokretanje procesa, prikupljanje rezultata). Granicu daje Amdahlov zakon: ako je 90% posla paralelizabilno, najveće moguće ubrzanje je 10 puta.

## Testovi

`pytest` pokreće 12 provjera: procjena blizu broja pi za obje implementacije, ponovljivost za isti `seed`, različit rezultat za različit `seed`, `ValueError` za neispravan `n`, granični slučaj `n = 1`, te testovi za Numbu i Dask. Testovi za Numbu i Dask izvršavaju se kada su te biblioteke instalirane, a inače se automatski preskaču. U okruženju mjerenja prošlo je 10 provjera, a 2 (Numba i Dask) su preskočene.

## Zaključak

Polazna Python petlja je spora jer se svaka od pet miliona iteracija izvršava kroz interpreter, uz dva poziva `random()`; profiler pokazuje da je upravo to usko grlo. Vektorizacija pomoću NumPy-ja prebacuje petlju u kompajlirani kod i daje ubrzanje od 8 do 12 puta uz statistički isti rezultat. Ubrzanje je veće za manje ulaze (19,5 puta za 100 000 tačaka) i opada kako n raste (9,2 puta za 5 miliona), vjerovatno jer veći nizovi ne staju u keš memoriju procesora. Numba i Dask rješenja su implementirana u kodu, a njihova mjerenja se dobijaju pokretanjem skripti u okruženju sa tim bibliotekama i više jezgara.

## Upotreba AI alata

- **Alat:** Claude (Anthropic).
- **Kako sam ga koristio:** priložio sam slajdove nedjelja 7 i 8 i uz asistenta pripremio rješenje Mini projekta 4: kod (`pi_metode.py`, `benchmark.py`, `dask_skaliranje.py`), testove i nacrt ovog izvještaja. Mjerenja u izvještaju izvršena su u okruženju asistenta (Linux, jedno jezgro).
- **Provjere:** testovi (10 prošlo, 2 preskočena zbog Numbe i Dask-a), da svaka verzija daje procjenu blizu broja pi, profilisanje polazne funkcije i poređenje vremena za više veličina ulaza.
- **Upotrijebljeni upiti:**
  1. Priložio sam slajdove nedjelja 7 i 8 i pitao koje obaveze i projekti postoje.
  2. Tražio sam da se pripremi Mini projekat 4 (profilisanje, ubrzanje najmanje 5 puta i Dask skaliranje) i da mi se prikaže kako projekat radi.
