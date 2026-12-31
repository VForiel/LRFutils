from LRFutils import color, progress


def test_bar_without_color_preserves_the_display(capsys, monkeypatch):
    monkeypatch.setattr(progress, "time", lambda: 0)

    def run(**kwargs):
        bar = progress.Bar(max=4, width=60, prefix=color.red("run"), **kwargs)
        bar(0)
        bar(1, prefix=color.bold + "step" + color.stop)
        bar(4)
        return capsys.readouterr().out

    default = run()
    plain = run(color=False)
    assert "\x1b[" in default
    assert "\x1b" not in plain
    assert plain == color.clear(default)
    assert all(len(line) == 60 for line in plain.splitlines())


def test_bar_without_color_can_stop_early(capsys):
    bar = progress.Bar(max=4, color=False)
    bar(1)
    bar.stop()
    out = capsys.readouterr().out
    assert "\x1b" not in out
    assert out.endswith("\n")
    assert "25% 1/4" in out.splitlines()[-1]
