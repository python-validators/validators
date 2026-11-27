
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


## For domain: 

Need to run with these commands: 

#### 1. Run tests with caching disabled (covers line 38)
coverage run --branch --source=validators.domain -m pytest ./tests/domain_test.py

#### 2. Run tests with caching enabled (covers line 36 & 39)
PYVLD_CACHE_TLD=True coverage run -a --branch --source=validators.domain -m pytest ./tests/domain_test.py

#### 3. View combined report
coverage report -m

