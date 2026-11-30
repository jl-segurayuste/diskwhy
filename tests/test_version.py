import pytest

from diskwhy import __version__
from diskwhy.cli import main


def test_version(capsys):
    with pytest.raises(SystemExit) as exc:
        main(["--version"])
    assert exc.value.code == 0
    assert capsys.readouterr().out.strip() == f"diskwhy {__version__}"
