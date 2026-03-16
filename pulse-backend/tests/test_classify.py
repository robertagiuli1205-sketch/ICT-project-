import pytest

from app.services.classifier import RuleInputs, classify_with_rules


@pytest.mark.parametrize(
    "inputs,expected_class,expected_level",
    [
      (
          RuleInputs(
              involves_software_or_infra=True,
              access_to_internal_network_or_data=True,
              impacts_digital_operations_if_interrupted=True,
              manages_bank_data=True,
              provides_realtime_financial_data=False,
              purely_physical_no_it=False,
              financial_data_involved=True,
          ),
          "ICT",
          "critico",
      ),
      (
          RuleInputs(
              involves_software_or_infra=True,
              access_to_internal_network_or_data=False,
              impacts_digital_operations_if_interrupted=True,
              manages_bank_data=False,
              provides_realtime_financial_data=False,
              purely_physical_no_it=False,
              financial_data_involved=False,
          ),
          "ICT",
          "standard",
      ),
      (
          RuleInputs(
              involves_software_or_infra=False,
              access_to_internal_network_or_data=False,
              impacts_digital_operations_if_interrupted=False,
              manages_bank_data=False,
              provides_realtime_financial_data=False,
              purely_physical_no_it=True,
              financial_data_involved=False,
          ),
          "NON-ICT",
          None,
      ),
    ],
)
def test_classify_with_rules(inputs, expected_class, expected_level):
    classification, level, score = classify_with_rules(inputs)
    assert classification == expected_class
    assert level == expected_level

