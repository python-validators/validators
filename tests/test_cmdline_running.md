
## Using card as a example: 

```
pytest ./tests/card_test.py -v
```

### Check Code coverage:

```
coverage run --branch --source=validators.card -m pytest ./tests/card_test.py
coverage report -m
```

Need to change the source to be the appropriate validator in the folder

Will need to install pytest and coverage in order to run this code.

## Mutation testing

Uses mutmut 2.5.1 (mutmut 3 skips decorated functions, and every validator uses @validator). Run on Linux, macOS, or WSL.

```
pip install -e . pytest "mutmut==2.5.1"
mutmut run
mutmut results
```

Settings are in `setup.cfg`.
