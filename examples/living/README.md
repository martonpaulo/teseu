# Sprout, the living example

A made-up product that grows in public: it records when each plant was watered and says which ones need water today. Each step of its growth is one commit, so `git log -p -- examples/living` shows that no file moved (rule 7).

| Place | Files |
| :--- | :--- |
| Core | [`core/plants.py`](core/plants.py), [`core/rain.py`](core/rain.py) |
| Store and its stand-in | [`edges/json_store.py`](edges/json_store.py), [`edges/memory_store.py`](edges/memory_store.py), one sample of each version in [`samples/json/`](samples/json/) |
| Outside service and its stand-in | [`edges/forecast.py`](edges/forecast.py), [`edges/forecast_standin.py`](edges/forecast_standin.py) |
| Forms | The command, [`forms/command.py`](forms/command.py), and the page, [`forms/page.py`](forms/page.py) |
| Record | [`RECORD.md`](RECORD.md) |

Run it from this folder:

```sh
python3 -m forms.command --folder /tmp/garden add Fern 3
python3 -m forms.command --folder /tmp/garden thirsty
python3 -m forms.page --folder /tmp/garden /tmp/garden/today.html
python3 -m unittest discover -s tests -t .
```

The checks of [`../python/tool/`](../python/tool/) run on it as they run on Lend:

```sh
PYTHONPATH=../python python3 -m tool.frozen_check .
PYTHONPATH=../python python3 -m tool.budget
git diff --relative --name-status -M HEAD~1 -- . | PYTHONPATH=../python python3 -m tool.growth_check RECORD.md
```

These files are made to be copied, under [MIT-0](../LICENSE): copy their shape, not their names.
