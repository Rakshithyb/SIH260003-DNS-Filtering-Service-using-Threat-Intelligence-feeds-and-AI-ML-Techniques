import pytest
from app.services.ml_engine import extract_features, calculate_dga_probability

def test_normal_domain_not_dga():
    features = extract_features("google.com")
    prob, reasons = calculate_dga_probability(features)
    assert prob < 20.0
    assert len(reasons) == 0

def test_dga_high_consonants():
    # Lots of consonants
    features = extract_features("ksjfhwkjfhwe.com")
    prob, reasons = calculate_dga_probability(features)
    assert prob > 40.0
    assert any("consonant sequence" in r for r in reasons)
    assert any("consonant-to-vowel ratio" in r for r in reasons)

def test_dga_high_entropy():
    # High entropy strings often appear as DGA
    features = extract_features("q3x9-zm72p-l1w8k.net")
    prob, reasons = calculate_dga_probability(features)
    # Entropy should be high
    assert prob > 30.0
    assert any("entropy" in r for r in reasons)

def test_long_algorithmic_domain():
    features = extract_features("thisisaverylongdomainnamebutnotnecessarilydgaalthoughlong.com")
    prob, reasons = calculate_dga_probability(features)
    assert prob >= 15.0 # Just length
    assert any("Unusually long" in r for r in reasons)
