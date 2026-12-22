import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core import rsa_module  # noqa: E402  (import after sys.path fix)


@pytest.fixture(scope="session")
def keypair():
    """One 2048-bit key pair shared by all RSA tests (generation takes ~0.1-1 s)."""
    return rsa_module.generate_keypair(2048)


@pytest.fixture(scope="session")
def protected_keypair():
    return rsa_module.generate_keypair(2048, passphrase="s3cret-pass")
