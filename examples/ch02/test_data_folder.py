from data_folder import DEFAULT_FOLDER, data_folder


def test_default_when_the_variable_is_not_set():
    assert str(data_folder({})) == DEFAULT_FOLDER


def test_the_variable_overrides_the_default():
    assert (
        str(data_folder({"EXPENSE_DATA_DIR": "shared/expenses"})) == "shared/expenses"
    )


def test_an_empty_value_counts_as_not_set():
    # Without the `or`, an empty variable would give the current folder, ".".
    assert str(data_folder({"EXPENSE_DATA_DIR": ""})) == DEFAULT_FOLDER
