"""Test validation Failure."""

# standard
import pickle
from typing import Any, Callable

# third-party
import pytest

# local
from validators import ValidationError, between, slug, uuid


@pytest.mark.parametrize("function,value", [(slug, "invalid_"), (uuid, "not-a-uuid")])
def test_false_raise_validation_error_flag(
    function: Callable[..., Any], value: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A false flag returns validation errors instead of raising them."""
    monkeypatch.delenv("RAISE_VALIDATION_ERROR", raising=False)
    result = function(value, r_ve=False)
    assert isinstance(result, ValidationError)
    assert not result


@pytest.mark.parametrize("function,value", [(slug, "invalid_"), (uuid, "not-a-uuid")])
def test_environment_still_enables_raise_validation_error(
    function: Callable[..., Any], value: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The environment option enables raising even when the call flag is false."""
    monkeypatch.setenv("RAISE_VALIDATION_ERROR", "True")
    with pytest.raises(ValidationError):
        function(value, r_ve=False)


@pytest.mark.parametrize("function,value", [(slug, "invalid_"), (uuid, "not-a-uuid")])
def test_true_raise_validation_error_flag(
    function: Callable[..., Any], value: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A true call flag continues to raise validation errors."""
    monkeypatch.delenv("RAISE_VALIDATION_ERROR", raising=False)
    with pytest.raises(ValidationError):
        function(value, r_ve=True)


@pytest.mark.parametrize("r_ve", [False, True])
@pytest.mark.parametrize(
    "function,value,kwargs", [(slug, "invalid_", {}), (between, 5, {"max_val": "a"})]
)
def test_validation_error_survives_pickling(
    function: Callable[..., Any],
    value: Any,
    kwargs: Any,
    r_ve: bool,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A validation error can be pickled, for example to leave a worker process."""
    monkeypatch.delenv("RAISE_VALIDATION_ERROR", raising=False)
    try:
        error = function(value, r_ve=r_ve, **kwargs)
    except ValidationError as raised:
        error = raised
    restored = pickle.loads(pickle.dumps(error))
    assert isinstance(restored, ValidationError)
    assert repr(restored) == repr(error)
    assert restored.func is function


failed_obj_repr = "ValidationError(func=between"


class TestValidationError:
    """Test validation Failure."""

    def setup_method(self):
        """Setup Method."""
        self.is_in_between = between(3, min_val=4, max_val=5)

    def test_boolean_coerce(self):
        """Test Boolean."""
        assert not bool(self.is_in_between)
        assert not self.is_in_between

    def test_repr(self):
        """Test Repr."""
        assert failed_obj_repr in repr(self.is_in_between)

    def test_string(self):
        """Test Repr."""
        assert failed_obj_repr in str(self.is_in_between)

    def test_arguments_as_properties(self):
        """Test argument properties."""
        assert self.is_in_between.__dict__["value"] == 3
        assert self.is_in_between.__dict__["min_val"] == 4
        assert self.is_in_between.__dict__["max_val"] == 5
