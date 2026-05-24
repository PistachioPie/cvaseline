from app import next_step, prev_step, initial_selection


def test_next_step_advances():
    assert next_step(1) == 2


def test_next_step_clamps_at_max():
    assert next_step(4) == 4


def test_prev_step_retreats():
    assert prev_step(2) == 1


def test_prev_step_clamps_at_min():
    assert prev_step(1) == 1


# --- initial_selection tests ---

def test_initial_selection_recommended_are_checked():
    result = initial_selection(["EXPERIENCE", "SKILLS", "EDUCATION"], ["EXPERIENCE", "SKILLS"])
    assert result["EXPERIENCE"] is True
    assert result["SKILLS"] is True


def test_initial_selection_others_are_unchecked():
    result = initial_selection(["EXPERIENCE", "SKILLS", "EDUCATION"], ["EXPERIENCE"])
    assert result["EDUCATION"] is False


def test_initial_selection_case_insensitive():
    result = initial_selection(["Experience", "Skills"], ["experience", "SKILLS"])
    assert result["Experience"] is True
    assert result["Skills"] is True


def test_initial_selection_empty_recommendations():
    result = initial_selection(["EXPERIENCE", "SKILLS"], [])
    assert all(v is False for v in result.values())


def test_initial_selection_all_sections_present():
    names = ["EXPERIENCE", "EDUCATION", "SKILLS"]
    result = initial_selection(names, ["SKILLS"])
    assert set(result.keys()) == set(names)
