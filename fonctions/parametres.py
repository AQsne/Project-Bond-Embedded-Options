"""Hypothèses communes au notebook Ho–Lee et au notebook CRR."""

DATE = "2026-11-30"
NOMINAL = 100
COUPON = 4
MATURITE = 5
PAS_PAR_AN = 48
N_PAS = MATURITE * PAS_PAR_AN
h = 1 / PAS_PAR_AN

STRIKES = (95, 100, 105)
VOLATILITES_TAUX = (50, 100, 150)
CALENDRIERS = ((3,), (3, 4))
TYPES = ("callable", "puttable")

S0_CONVERTIBLE = 100
RATIOS_CONVERSION = (0.8, 1.0, 1.2)
VOLATILITES_ACTION = (0.15, 0.20, 0.30)
