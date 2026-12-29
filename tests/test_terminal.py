from LRFutils import color, progress, term


def test_clear_removes_color_codes():
    assert color.clear(color.red("error") + " " + color.on_green("ok")) == "error ok"


def test_hline_fills_the_terminal_width():
    assert len(term.hline("-")) == term.term_size


def test_progress_bar_prints_its_state(capsys):
    bar = progress.Bar(max=4, width=60, prefix="run")
    for i in range(5):
        bar(i)
    out = color.clear(capsys.readouterr().out)
    assert "run" in out
    assert "100%" in out
    assert "4/4" in out


def test_progress_bar_can_hide_eta_without_hiding_duration(capsys, monkeypatch):
    monkeypatch.setattr(progress, "time", lambda: 0)
    bar = progress.Bar(max=4, eta=False)
    bar(1)
    out = color.clear(capsys.readouterr().out)
    assert " eta " not in out
    assert "25% 1/4 0:00:00" in out

    bar.stop()
    assert "25% 1/4" in color.clear(capsys.readouterr().out)


def test_progress_bar_stops_at_latest_progress_between_eta_updates(capsys, monkeypatch):
    monkeypatch.setattr(progress, "time", lambda: 0)
    bar = progress.Bar(max=4, show_duration=False)
    bar(1)
    bar(3)
    assert " eta " in color.clear(capsys.readouterr().out)

    bar.stop()
    out = color.clear(capsys.readouterr().out)
    assert "75% 3/4" in out
    assert " eta " not in out
