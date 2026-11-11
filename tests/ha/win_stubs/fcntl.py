"""Module Unix absent de Windows (verrous de fichiers), que Home Assistant importe au démarrage.

Faux module pour lancer tests/ha sous Windows uniquement (voir README.md).
"""
LOCK_EX = LOCK_NB = LOCK_UN = LOCK_SH = 0


def flock(*a, **k):
    return None


def fcntl(*a, **k):
    return 0


def ioctl(*a, **k):
    return 0
