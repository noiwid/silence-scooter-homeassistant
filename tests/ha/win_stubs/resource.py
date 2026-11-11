"""Module Unix absent de Windows (limites du processus), que Home Assistant importe au démarrage.

Faux module pour lancer tests/ha sous Windows uniquement (voir README.md).
"""
RLIMIT_NOFILE = 7
RLIM_INFINITY = -1


def getrlimit(*a):
    return (65536, 65536)


def setrlimit(*a):
    return None
