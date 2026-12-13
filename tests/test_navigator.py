"""OntologyNavigator: class-name matching, exact (strict) or by substring."""
import pytest

from ieee7007.evm import Evm
from ieee7007.types import IEEE7007Classes


@pytest.fixture
def evm():
    # NormViolation is a substring of NormViolationIncident; neither subclasses the other.
    e = Evm()
    e.new_individual(IEEE7007Classes.evmNormViolation, "violation")
    e.new_individual(IEEE7007Classes.evmNormViolationIncident, "incident")
    return e


def names(individuals):
    return sorted(i.name for i in individuals)


def test_class_by_name_matches_substrings_unless_strict(evm):
    assert sorted(c.name for c in evm.nav.get_class_by_name("NormViolation")) == [
        "NormViolation", "NormViolationIncident"]
    assert [c.name for c in evm.nav.get_class_by_name("NormViolation", strict=True)] == [
        "NormViolation"]


def test_individuals_by_class_name_match_substrings_by_default(evm):
    found = evm.nav.get_individuals_of_a_class_by_class_name("NormViolation")
    assert names(found) == ["incident", "violation"]


def test_individuals_by_class_name_strict_matches_the_exact_class(evm):
    found = evm.nav.get_individuals_of_a_class_by_class_name("NormViolation", strict=True)
    assert names(found) == ["violation"]
