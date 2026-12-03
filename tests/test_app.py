from streamlit.testing.v1 import AppTest

def test_dashboard_smoke():
    app = AppTest.from_file("app.py", default_timeout=60).run()
    assert not app.exception
    assert not app.error
    assert app.metric[0].value == "9,600.00"
