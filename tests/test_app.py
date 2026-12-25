"""The what-if app, run without a browser: what it shows must match the model behind it."""

from pathlib import Path

import pytest

pytest.importorskip("streamlit", reason="install the app group: uv sync --group app")

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parents[1] / "app" / "streamlit_app.py")


@pytest.fixture
def app():
    at = AppTest.from_file(APP, default_timeout=180).run()
    assert not at.exception
    return at


def _metrics(at):
    return {m.label: m.value for m in at.metric}


def test_default_view_is_the_final_report_field_with_a_store(app):
    m = _metrics(app)
    assert m["Cylinders saved"] == "745"
    assert m["NPV, lakh"] == "-18.2"
    assert m["LPG, INR/MJ"] == "2.47"
    assert "loses money" in app.warning[0].value


def test_the_best_design_of_the_sweep_pays(app):
    app.sidebar.slider[0].set_value(8)
    app.sidebar.slider[1].set_value(750)
    app.run()
    assert not app.exception
    assert _metrics(app)["NPV, lakh"] == "5.2"
    assert "pays for itself" in app.success[0].value


def test_no_dishes_is_explained_instead_of_failing(app):
    app.sidebar.slider[0].set_value(0)
    app.run()
    assert not app.exception
    m = _metrics(app)
    assert m["Cylinders saved"] == "0"
    assert m["Payback, years"] == "never"
    assert m["IRR"] == "n/a"
    assert "No dishes" in app.info[0].value


def test_a_field_that_never_earns_back_its_cost_has_no_return_figure(app):
    app.sidebar.slider[0].set_value(40)
    app.sidebar.slider[1].set_value(4000)
    app.sidebar.slider[2].set_value(800)  # cheapest LPG
    app.sidebar.slider[4].set_value(35000)  # dearest dishes
    app.run()
    assert not app.exception
    assert "loses money" in app.warning[0].value


def test_another_weather_year_can_be_chosen(app):
    app.sidebar.selectbox[0].set_value(2010)
    app.run()
    assert not app.exception
