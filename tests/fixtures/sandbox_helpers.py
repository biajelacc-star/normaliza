"""Funções executadas no processo isolado durante os testes de limites.
Precisam estar num módulo importável para o método spawn."""
import time


def add(a, b):
    return a + b


def sleep_forever():
    time.sleep(3600)


def eat_memory():
    blocks = []
    while True:
        blocks.append(bytearray(64 * 1024 * 1024))


def burn_cpu():
    x = 0
    while True:
        x += 1


def reject_upload():
    from security.upload_validation import UploadRejected

    raise UploadRejected("too_large", "mensagem original")


def reject_correction():
    from correction_engine.apply import CorrectionRejected

    raise CorrectionRejected("recusada", {"checks": [{"name": "x", "ok": False}]})


def big_result():
    return b"x" * (40 * 1024 * 1024)
