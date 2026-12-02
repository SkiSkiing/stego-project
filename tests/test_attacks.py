"""Checks that each demo attack runs and breaks the hidden message."""
import numpy as np
import pytest
from PIL import Image

from stego import attacks, embed, extract


@pytest.mark.parametrize("name", list(attacks.ATTACKS))
def test_attack_breaks_message(tmp_path, name):
    src = tmp_path / "a.png"
    Image.fromarray(np.random.randint(0, 256, (80, 80, 3), dtype=np.uint8)).save(src)
    hidden = embed.embed_in_image(src, "secret demo message", tmp_path / "h.png")
    assert extract.extract_from_image(hidden) == "secret demo message"
    out = attacks.attack_file(hidden, name, tmp_path / name)
    assert Image.open(out).size == (80, 80)
    try:
        assert extract.extract_from_image(out) != "secret demo message"
    except ValueError:
        pass  # message destroyed, which is the expected result
