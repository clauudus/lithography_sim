import matplotlib

matplotlib.use("Agg")

from litho_sim.cli import main  # noqa: E402


def test_cli_saves_picture(tmp_path):
    out = tmp_path / "wafer.png"
    code = main(["--pattern", "circle", "--size", "15", "--save", str(out), "--no-show"])
    assert code == 0
    assert out.stat().st_size > 0


def test_cli_reports_errors_instead_of_crashing(capsys):
    code = main(["--pattern", "square", "--size", "500", "--no-show"])
    assert code == 1
    assert "does not fit" in capsys.readouterr().err


def test_cli_asks_interactively_when_arguments_are_missing(monkeypatch, tmp_path):
    answers = iter(["Triangle", "20"])
    monkeypatch.setattr("builtins.input", lambda _prompt="": next(answers))
    out = tmp_path / "t.png"
    assert main(["--save", str(out), "--no-show"]) == 0
    assert out.exists()
