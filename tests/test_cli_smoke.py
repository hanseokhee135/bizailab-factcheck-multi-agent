from typer.testing import CliRunner

from factcheck_mas.cli import app


def test_run_and_dump_schema_smoke() -> None:
    runner = CliRunner()
    result_run = runner.invoke(app, ["run", "The sky is blue"])
    assert result_run.exit_code == 0
    assert "final_label" in result_run.stdout

    result_schema = runner.invoke(app, ["dump-schema"])
    assert result_schema.exit_code == 0
    assert "additionalProperties" in result_schema.stdout
