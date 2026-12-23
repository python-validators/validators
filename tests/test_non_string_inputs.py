import pytest

import validators
from validators import ValidationError


@pytest.mark.parametrize("validator", [validators.email, validators.hostname, validators.uuid, validators.cron])
@pytest.mark.parametrize("value", [1, 1.5, object(), ["x"]])
def test_non_string_truthy_inputs_return_validation_error(validator, value):
    result = validator(value)
    assert isinstance(result, ValidationError)
