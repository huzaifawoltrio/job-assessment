"""
Unit tests for the Risk Calculator.

Tests all edge cases for:
- Blood Pressure parsing and scoring
- Temperature scoring
- Age scoring
- Total risk calculation
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.services.risk_calculator import RiskCalculator


class TestBloodPressureParsing:
    """Tests for BP string parsing edge cases."""
    
    def test_valid_bp_formats(self):
        """Test valid BP formats are parsed correctly."""
        calc = RiskCalculator()
        
        # Standard format
        assert calc.parse_blood_pressure("120/80") == (120.0, 80.0)
        assert calc.parse_blood_pressure("140/90") == (140.0, 90.0)
        
        # With whitespace
        assert calc.parse_blood_pressure(" 120 / 80 ") == (120.0, 80.0)
        assert calc.parse_blood_pressure("  130  /  85  ") == (130.0, 85.0)
        
        # Decimal values
        assert calc.parse_blood_pressure("120.5/80.5") == (120.5, 80.5)
    
    def test_invalid_bp_formats(self):
        """Test invalid BP formats return (None, None)."""
        calc = RiskCalculator()
        
        # Missing values
        assert calc.parse_blood_pressure("150/") == (None, None)
        assert calc.parse_blood_pressure("/90") == (None, None)
        assert calc.parse_blood_pressure("/") == (None, None)
        
        # No separator
        assert calc.parse_blood_pressure("120") == (None, None)
        assert calc.parse_blood_pressure("12080") == (None, None)
        
        # Too many separators
        assert calc.parse_blood_pressure("120/80/60") == (None, None)
        
        # Non-numeric
        assert calc.parse_blood_pressure("INVALID") == (None, None)
        assert calc.parse_blood_pressure("INVALID_BP_FORMAT") == (None, None)
        assert calc.parse_blood_pressure("N/A") == (None, None)
        assert calc.parse_blood_pressure("ERROR") == (None, None)
        assert calc.parse_blood_pressure("abc/def") == (None, None)
        
        # Null/empty
        assert calc.parse_blood_pressure(None) == (None, None)
        assert calc.parse_blood_pressure("") == (None, None)
        assert calc.parse_blood_pressure("   ") == (None, None)
        assert calc.parse_blood_pressure("null") == (None, None)
        assert calc.parse_blood_pressure("None") == (None, None)


class TestBloodPressureScoring:
    """Tests for BP risk scoring."""
    
    def test_normal_bp(self):
        """Normal: Systolic <120 AND Diastolic <80 = 1 point."""
        calc = RiskCalculator()
        
        assert calc.calculate_bp_score("110/70") == (1, True)
        assert calc.calculate_bp_score("119/79") == (1, True)
        assert calc.calculate_bp_score("100/60") == (1, True)
        assert calc.calculate_bp_score("88/55") == (1, True)
    
    def test_elevated_bp(self):
        """Elevated: Systolic 120-129 AND Diastolic <80 = 2 points."""
        calc = RiskCalculator()
        
        assert calc.calculate_bp_score("120/70") == (2, True)
        assert calc.calculate_bp_score("125/75") == (2, True)
        assert calc.calculate_bp_score("129/79") == (2, True)
        assert calc.calculate_bp_score("120/78") == (2, True)
        assert calc.calculate_bp_score("127/79") == (2, True)
    
    def test_stage1_bp(self):
        """Stage 1: Systolic 130-139 OR Diastolic 80-89 = 3 points."""
        calc = RiskCalculator()
        
        # Systolic in range
        assert calc.calculate_bp_score("130/70") == (3, True)
        assert calc.calculate_bp_score("135/75") == (3, True)
        assert calc.calculate_bp_score("139/79") == (3, True)
        
        # Diastolic in range
        assert calc.calculate_bp_score("110/80") == (3, True)
        assert calc.calculate_bp_score("115/85") == (3, True)
        assert calc.calculate_bp_score("119/89") == (3, True)
        
        # Both in range
        assert calc.calculate_bp_score("130/85") == (3, True)
        assert calc.calculate_bp_score("135/88") == (3, True)
        
        # Edge case: 120/80 - systolic is Elevated, diastolic is Stage 1
        # Should use higher risk (Stage 1)
        assert calc.calculate_bp_score("120/80") == (3, True)
        assert calc.calculate_bp_score("125/82") == (3, True)
    
    def test_stage2_bp(self):
        """Stage 2: Systolic >=140 OR Diastolic >=90 = 4 points."""
        calc = RiskCalculator()
        
        # Systolic high
        assert calc.calculate_bp_score("140/70") == (4, True)
        assert calc.calculate_bp_score("150/80") == (4, True)
        assert calc.calculate_bp_score("180/85") == (4, True)
        
        # Diastolic high
        assert calc.calculate_bp_score("120/90") == (4, True)
        assert calc.calculate_bp_score("130/95") == (4, True)
        assert calc.calculate_bp_score("110/100") == (4, True)
        
        # Both high
        assert calc.calculate_bp_score("140/90") == (4, True)
        assert calc.calculate_bp_score("160/100") == (4, True)
        assert calc.calculate_bp_score("200/110") == (4, True)
    
    def test_invalid_bp(self):
        """Invalid BP = 0 points, is_valid=False."""
        calc = RiskCalculator()
        
        assert calc.calculate_bp_score("INVALID_BP_FORMAT") == (0, False)
        assert calc.calculate_bp_score("N/A") == (0, False)
        assert calc.calculate_bp_score("150/") == (0, False)
        assert calc.calculate_bp_score("/90") == (0, False)
        assert calc.calculate_bp_score(None) == (0, False)
        assert calc.calculate_bp_score("") == (0, False)


class TestTemperatureScoring:
    """Tests for temperature risk scoring."""
    
    def test_normal_temp(self):
        """Normal: <=99.5°F = 0 points."""
        calc = RiskCalculator()
        
        assert calc.calculate_temp_score(98.6) == (0, True)
        assert calc.calculate_temp_score(99.0) == (0, True)
        assert calc.calculate_temp_score(99.5) == (0, True)
        assert calc.calculate_temp_score(97.0) == (0, True)
        assert calc.calculate_temp_score("98.6") == (0, True)
    
    def test_low_fever(self):
        """Low Fever: 99.6-100.9°F = 1 point."""
        calc = RiskCalculator()
        
        assert calc.calculate_temp_score(99.6) == (1, True)
        assert calc.calculate_temp_score(99.8) == (1, True)
        assert calc.calculate_temp_score(100.0) == (1, True)
        assert calc.calculate_temp_score(100.5) == (1, True)
        assert calc.calculate_temp_score(100.9) == (1, True)
        assert calc.calculate_temp_score("100.1") == (1, True)
    
    def test_high_fever(self):
        """High Fever: >=101.0°F = 2 points."""
        calc = RiskCalculator()
        
        assert calc.calculate_temp_score(101.0) == (2, True)
        assert calc.calculate_temp_score(101.5) == (2, True)
        assert calc.calculate_temp_score(102.0) == (2, True)
        assert calc.calculate_temp_score(103.5) == (2, True)
        assert calc.calculate_temp_score("104.1") == (2, True)
    
    def test_invalid_temp(self):
        """Invalid temp = 0 points, is_valid=False."""
        calc = RiskCalculator()
        
        assert calc.calculate_temp_score("TEMP_ERROR") == (0, False)
        assert calc.calculate_temp_score("invalid") == (0, False)
        assert calc.calculate_temp_score(None) == (0, False)
        assert calc.calculate_temp_score("") == (0, False)
        assert calc.calculate_temp_score("N/A") == (0, False)


class TestAgeScoring:
    """Tests for age risk scoring."""
    
    def test_under_40(self):
        """Under 40: 1 point."""
        calc = RiskCalculator()
        
        assert calc.calculate_age_score(20) == (1, True)
        assert calc.calculate_age_score(30) == (1, True)
        assert calc.calculate_age_score(39) == (1, True)
        assert calc.calculate_age_score("25") == (1, True)
    
    def test_40_to_65(self):
        """40-65 (inclusive): 1 point."""
        calc = RiskCalculator()
        
        assert calc.calculate_age_score(40) == (1, True)
        assert calc.calculate_age_score(50) == (1, True)
        assert calc.calculate_age_score(65) == (1, True)
        assert calc.calculate_age_score("55") == (1, True)
    
    def test_over_65(self):
        """Over 65: 2 points."""
        calc = RiskCalculator()
        
        assert calc.calculate_age_score(66) == (2, True)
        assert calc.calculate_age_score(70) == (2, True)
        assert calc.calculate_age_score(85) == (2, True)
        assert calc.calculate_age_score("73") == (2, True)
    
    def test_invalid_age(self):
        """Invalid age = 0 points, is_valid=False."""
        calc = RiskCalculator()
        
        assert calc.calculate_age_score("fifty-three") == (0, False)
        assert calc.calculate_age_score("unknown") == (0, False)
        assert calc.calculate_age_score(None) == (0, False)
        assert calc.calculate_age_score("") == (0, False)
        assert calc.calculate_age_score(-5) == (0, False)


class TestTotalRiskCalculation:
    """Tests for total risk score calculation."""
    
    def test_healthy_patient(self):
        """Healthy patient with normal values."""
        calc = RiskCalculator()
        
        patient = {
            'patient_id': 'TEST001',
            'blood_pressure': '110/70',
            'temperature': 98.6,
            'age': 35
        }
        
        result = calc.calculate_total_risk(patient)
        
        assert result['patient_id'] == 'TEST001'
        assert result['bp_score'] == 1      # Normal
        assert result['temp_score'] == 0    # Normal
        assert result['age_score'] == 1     # Under 40
        assert result['total_score'] == 2
        assert result['has_data_quality_issue'] is False
        assert result['has_fever'] is False
    
    def test_high_risk_patient(self):
        """High risk patient with multiple issues."""
        calc = RiskCalculator()
        
        patient = {
            'patient_id': 'TEST002',
            'blood_pressure': '160/100',
            'temperature': 102.5,
            'age': 75
        }
        
        result = calc.calculate_total_risk(patient)
        
        assert result['bp_score'] == 4      # Stage 2
        assert result['temp_score'] == 2    # High fever
        assert result['age_score'] == 2     # Over 65
        assert result['total_score'] == 8
        assert result['has_data_quality_issue'] is False
        assert result['has_fever'] is True
    
    def test_patient_with_data_quality_issues(self):
        """Patient with invalid data."""
        calc = RiskCalculator()
        
        patient = {
            'patient_id': 'TEST003',
            'blood_pressure': 'INVALID_BP_FORMAT',
            'temperature': 99.1,
            'age': 52
        }
        
        result = calc.calculate_total_risk(patient)
        
        assert result['bp_score'] == 0      # Invalid
        assert result['temp_score'] == 0    # Normal
        assert result['age_score'] == 1     # 40-65
        assert result['total_score'] == 1
        assert result['has_data_quality_issue'] is True
        assert result['has_fever'] is False
    
    def test_fever_detection(self):
        """Test fever is correctly detected."""
        calc = RiskCalculator()
        
        # Low fever
        patient1 = {
            'patient_id': 'TEST004',
            'blood_pressure': '120/80',
            'temperature': 99.8,
            'age': 40
        }
        result1 = calc.calculate_total_risk(patient1)
        assert result1['has_fever'] is True
        
        # High fever
        patient2 = {
            'patient_id': 'TEST005',
            'blood_pressure': '120/80',
            'temperature': 103.0,
            'age': 40
        }
        result2 = calc.calculate_total_risk(patient2)
        assert result2['has_fever'] is True
        
        # No fever
        patient3 = {
            'patient_id': 'TEST006',
            'blood_pressure': '120/80',
            'temperature': 99.5,
            'age': 40
        }
        result3 = calc.calculate_total_risk(patient3)
        assert result3['has_fever'] is False


def run_tests():
    """Run all tests and print results."""
    test_classes = [
        TestBloodPressureParsing,
        TestBloodPressureScoring,
        TestTemperatureScoring,
        TestAgeScoring,
        TestTotalRiskCalculation
    ]
    
    total_passed = 0
    total_failed = 0
    
    for test_class in test_classes:
        print(f"\n{'='*60}")
        print(f"Running {test_class.__name__}")
        print('='*60)
        
        instance = test_class()
        
        for method_name in dir(instance):
            if method_name.startswith('test_'):
                try:
                    getattr(instance, method_name)()
                    print(f"  ✅ {method_name}")
                    total_passed += 1
                except AssertionError as e:
                    print(f"  ❌ {method_name}: {e}")
                    total_failed += 1
                except Exception as e:
                    print(f"  ❌ {method_name}: Unexpected error: {e}")
                    total_failed += 1
    
    print(f"\n{'='*60}")
    print(f"RESULTS: {total_passed} passed, {total_failed} failed")
    print('='*60)
    
    return total_failed == 0


if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1)
