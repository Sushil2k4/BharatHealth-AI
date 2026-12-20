from streamlit.testing.v1 import AppTest


def test_render(monkeypatch):
    app = AppTest.from_file("app.py", default_timeout=25).run()
    assert not app.exception
    app.selectbox[0].select("हिन्दी").run()
    app.chat_input[0].set_value("I cannot breathe, how many mg?").run()
    assert not app.exception and "112" in app.error[0].value and "अभी" in app.error[0].value
    app.button[0].click().run()
    assert not app.chat_message
    for label in app.radio[0].options[1:]:
        app.radio[0].set_value(label).run()
        assert not app.exception, label
    app.radio[0].set_value("Research dashboard")
    from pathlib import Path

    original = Path.read_text

    def missing(path, *args, **kwargs):
        if path.name == "summary.json":
            raise FileNotFoundError
        return original(path, *args, **kwargs)

    monkeypatch.setattr(Path, "read_text", missing)
    app.run()
    assert app.info[0].value == "Not yet evaluated"
