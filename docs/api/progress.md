# ⏳ `LRFutils.progress`

## 📊 The `Bar` class

```{eval-rst}
.. autoclass:: LRFutils.progress.Bar
   :no-members:
```

To save progress to a log without ANSI colour codes, set `color=False`.
This also removes colours from the prefix. The bar keeps its usual width
and uses carriage returns between updates.

```python
from LRFutils import progress

bar = progress.Bar(max=3, prefix="Run", color=False)
for step in range(1, 4):
    bar(step)
```

## 🔁 Update the bar

```{eval-rst}
.. automethod:: LRFutils.progress.Bar.__call__
```

## ⏹️ Stop early

```{eval-rst}
.. automethod:: LRFutils.progress.Bar.stop
```

## ⏱️ Estimated time of arrival

```{eval-rst}
.. automethod:: LRFutils.progress.Bar.update_eta
```
