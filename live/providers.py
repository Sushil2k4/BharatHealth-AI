"""No external provider code or credentials exist in this runtime."""


def educational(_):
    return False


def configured():
    return None


def disabled(*args):
    raise RuntimeError("External generation disabled")


compose = renderings = disabled
