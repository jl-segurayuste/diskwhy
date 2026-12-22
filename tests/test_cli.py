from conftest import make_dir_with_size

from diskwhy.cli import main


def test_scan_arbol_limpio_exit_0(tree, capsys):
    rc = main(["scan", str(tree), "--fail-on", "high"])
    assert rc == 0


def test_scan_con_venv_huerfano_exit_1_con_fail_on_high(tree, capsys):
    make_dir_with_size(tree / "old" / ".venv", 100)
    rc = main(["scan", str(tree), "--fail-on", "high"])
    assert rc == 1


def test_scan_json_produce_json_valido(tree, capsys):
    main(["scan", str(tree), "--json"])
    out = capsys.readouterr().out
    assert '"check_name"' in out


def test_scan_only_reclaimable_dirs(tree, capsys):
    make_dir_with_size(tree / "a" / "node_modules", 100)
    main(["scan", str(tree), "--only", "reclaimable_dirs"])
    out = capsys.readouterr().out
    assert "reclaimable_dirs" in out
    assert "orphaned_envs" not in out


def test_list_checks_incluye_los_cuatro(capsys):
    main(["list-checks"])
    out = capsys.readouterr().out
    assert "reclaimable_dirs" in out
    assert "orphaned_envs" in out
    assert "duplicate_lockfiles" in out
    assert "docker_reclaimable" in out


def test_check_que_revienta_sale_2(tmp_path, monkeypatch, capsys):
    from diskwhy import cli
    from diskwhy.plugin import CheckResult

    monkeypatch.setattr(cli, "run_checks", lambda *a, **k: [
        CheckResult(check_name="roto", summary="El check falló", error="Traceback..."),
    ])
    assert cli.main(["scan", str(tmp_path)]) == 2
    assert "roto" in capsys.readouterr().err


def test_scan_ruta_inexistente_sale_2(tmp_path, capsys):
    ruta = tmp_path / "no-existe"
    assert main(["scan", str(ruta)]) == 2
    assert "no existe" in capsys.readouterr().err


def test_scan_con_un_fichero_sale_2(tmp_path, capsys):
    fichero = tmp_path / "fichero.txt"
    fichero.write_text("x")
    assert main(["scan", str(fichero)]) == 2
    assert "no es un directorio" in capsys.readouterr().err


def test_min_size_y_check_desconocido(tmp_path, capsys):
    from diskwhy.cli import main

    for name, size in (("node_modules", 300_000), ("__pycache__", 10)):
        (tmp_path / name).mkdir()
        (tmp_path / name / "f").write_bytes(b"x" * size)
    assert main(["scan", str(tmp_path), "--only", "reclaimable_dirs", "--min-size", "100KB"]) == 0
    out = capsys.readouterr().out
    assert "node_modules" in out and "__pycache__" not in out and "Recuperable:" in out
    assert main(["scan", str(tmp_path), "--only", "nada"]) == 2


def test_parse_size():
    import argparse

    import pytest

    from diskwhy.fs import parse_size

    assert [parse_size(t) for t in ("10", "1k", "1.5G", "2 MiB")] == [10, 1024, 1610612736, 2097152]
    for bad in ("", "x", "-1", "1XB"):
        with pytest.raises(argparse.ArgumentTypeError):
            parse_size(bad)
