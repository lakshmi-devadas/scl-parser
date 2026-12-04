"""Runs the Streamlit app headlessly."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).parent.parent / "app.py")


def test_demo_loads_and_reports_two_errors():
    at = AppTest.from_file(APP, default_timeout=30)
    at.run()
    assert not at.exception
    metrics = {m.label: m.value for m in at.metric}
    assert metrics["IEDs"] == "6"
    assert metrics["Errors"] == "2"
    assert metrics["Subscriptions"] == "17"


def test_turning_demo_off_without_upload_shows_prompt():
    at = AppTest.from_file(APP, default_timeout=30)
    at.run()
    at.toggle[0].set_value(False).run()
    assert not at.exception
    assert any("Upload an SCL file" in i.value for i in at.info)
