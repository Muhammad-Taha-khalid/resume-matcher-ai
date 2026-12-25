from matcher.taxonomy.normalizer import extract_skills


def test_empty_string_returns_empty_result():
    assert extract_skills("") == {"canonical_skills": [], "raw_matched_aliases": {}}


def test_whitespace_only_returns_empty_result():
    assert extract_skills("   \n\t") == {"canonical_skills": [], "raw_matched_aliases": {}}


def test_python_aliases_normalize_to_one_skill():
    result = extract_skills("Python, python3 and PYTHON")
    assert result["canonical_skills"] == ["python"]
    assert result["raw_matched_aliases"]["python"] == ["PYTHON", "Python", "python3"]


def test_nodejs_punctuation_and_aliases():
    result = extract_skills("Node.js, NodeJS and node js")
    assert result["canonical_skills"] == ["nodejs"]
    assert set(result["raw_matched_aliases"]["nodejs"]) == {"Node.js", "NodeJS", "node js"}


def test_vue_three_aliases():
    result = extract_skills("Vue3, Vue 3 and Vue.js")
    assert result["canonical_skills"] == ["vue"]


def test_scikit_learn_aliases():
    result = extract_skills("sklearn, scikit-learn and Scikit Learn")
    assert result["canonical_skills"] == ["scikit-learn"]


def test_cpp_is_matched():
    assert extract_skills("C++ developer")["canonical_skills"] == ["cpp"]


def test_csharp_is_matched():
    assert extract_skills("Experience with C# and c sharp")["canonical_skills"] == ["csharp"]


def test_dotnet_is_matched():
    assert extract_skills(".NET Core and dotnet services")["canonical_skills"] == ["dotnet"]


def test_go_does_not_match_google_or_good():
    result = extract_skills("Google Sheets and good leadership")
    assert "go" not in result["canonical_skills"]


def test_go_standalone_alias_is_matched():
    assert extract_skills("Backend services written in Go")["canonical_skills"] == ["go"]


def test_c_does_not_match_cpp_or_csharp():
    result = extract_skills("C++ and C# projects")
    assert "c" not in result["canonical_skills"]
    assert set(result["canonical_skills"]) == {"cpp", "csharp"}


def test_c_standalone_is_matched():
    assert extract_skills("C programming and embedded C")["canonical_skills"] == ["c"]


def test_r_does_not_match_react():
    result = extract_skills("React and React Native development")
    assert "r" not in result["canonical_skills"]
    assert "react" in result["canonical_skills"]


def test_r_language_is_matched():
    assert extract_skills("R language and RStudio")["canonical_skills"] == ["r"]


def test_ai_does_not_match_inside_email():
    result = extract_skills("Please email the details after training")
    assert "ai" not in result["canonical_skills"]


def test_ai_phrase_is_matched():
    assert extract_skills("Artificial Intelligence projects")["canonical_skills"] == ["ai"]


def test_multiple_skills_are_sorted_and_unique():
    result = extract_skills("Python, Docker, Python, FastAPI, docker")
    assert result["canonical_skills"] == ["docker", "fastapi", "python"]


def test_raw_aliases_preserve_original_casing():
    result = extract_skills("PYTHON and Node.Js")
    assert result["raw_matched_aliases"]["python"] == ["PYTHON"]
    assert result["raw_matched_aliases"]["nodejs"] == ["Node.Js"]


def test_alias_inside_larger_word_is_not_matched():
    result = extract_skills("notpython, myjavascriptframework, xnode.jsx")
    assert result["canonical_skills"] == []


def test_common_resume_text_does_not_create_short_token_matches():
    result = extract_skills("Good teamwork, Google Analytics, React, email and paid search")
    assert not {"go", "c", "r", "ai"}.intersection(result["canonical_skills"])


def test_case_insensitive_matching():
    result = extract_skills("PYTORCH, TENSORFLOW, POSTGRESQL")
    assert result["canonical_skills"] == ["postgresql", "pytorch", "tensorflow"]


def test_taxonomy_returns_raw_aliases_per_canonical_skill():
    result = extract_skills("Python3 with sklearn")
    assert result["raw_matched_aliases"] == {
        "python": ["Python3"],
        "scikit-learn": ["sklearn"],
    }


def test_non_string_input_raises_type_error():
    try:
        extract_skills(None)  # type: ignore[arg-type]
    except TypeError as exc:
        assert "text must be a string" in str(exc)
    else:
        raise AssertionError("Expected TypeError for non-string input")
