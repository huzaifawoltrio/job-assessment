"""
Risk Calculator for Patient Health Assessment.

Calculates risk scores based on:
- Blood Pressure (0-4 points)
- Temperature (0-2 points)  
- Age (0-2 points)

Total Risk Score = BP Score + Temp Score + Age Score

Edge Cases Handled:
- Null, None, empty strings, whitespace-only values
- Non-numeric strings (e.g., "INVALID", "N/A", "TEMP_ERROR")
- Partial BP values (e.g., "150/", "/90", "120")
- Written-out numbers (e.g., "fifty-three")
- Mixed case and extra whitespace
- Negative or unrealistic values
"""
import re


class RiskCalculator:
    """
    Calculates patient risk scores based on vital signs and demographics.
    
    Scoring Rules:
    - Blood Pressure: Normal(1), Elevated(2), Stage1(3), Stage2(4), Invalid(0)
    - Temperature: Normal(0), Low Fever(1), High Fever(2), Invalid(0)
    - Age: Under 40(1), 40-65(1), Over 65(2), Invalid(0)
    """

    # =========================================================================
    # HELPER METHODS FOR EDGE CASE HANDLING
    # =========================================================================

    @staticmethod
    def _is_empty_or_null(value):
        """
        Check if a value is null, None, empty, or whitespace-only.
        
        Handles:
        - None
        - Empty string ""
        - Whitespace-only "   "
        - String "null", "none", "undefined" (case-insensitive)
        """
        if value is None:
            return True
        
        if isinstance(value, str):
            stripped = value.strip().lower()
            if stripped == '' or stripped in ('null', 'none', 'undefined', 'nan'):
                return True
        
        return False

    @staticmethod
    def _safe_parse_number(value):
        """
        Safely parse a value to a float, handling various edge cases.
        
        Returns:
            float value if valid, None if invalid
        
        Handles:
        - Numeric types (int, float)
        - Numeric strings ("120", "98.6")
        - Strings with whitespace ("  120  ")
        - Invalid strings ("INVALID", "N/A", "fifty-three")
        - Empty/null values
        """
        # Handle null/empty
        if RiskCalculator._is_empty_or_null(value):
            return None
        
        # Already a number
        if isinstance(value, (int, float)):
            # Check for NaN
            if value != value:  # NaN check
                return None
            return float(value)
        
        # Try to parse string
        if isinstance(value, str):
            try:
                return float(value.strip())
            except (ValueError, TypeError):
                return None
        
        return None

    # =========================================================================
    # BLOOD PRESSURE SCORING
    # =========================================================================

    @staticmethod
    def parse_blood_pressure(bp_string):
        """
        Parse blood pressure string into systolic and diastolic values.
        
        Args:
            bp_string: String like "120/80" or potentially malformed data
        
        Returns:
            tuple (systolic, diastolic) or (None, None) if invalid
        
        Edge Cases Handled:
            "120/80"           -> (120.0, 80.0)  # Valid
            " 120 / 80 "       -> (120.0, 80.0)  # Extra whitespace
            "150/"             -> (None, None)   # Missing diastolic
            "/90"              -> (None, None)   # Missing systolic
            "INVALID"          -> (None, None)   # Non-numeric
            "INVALID_BP_FORMAT"-> (None, None)   # Error string
            "N/A"              -> (None, None)   # N/A with slash (tricky!)
            None               -> (None, None)   # Null
            ""                 -> (None, None)   # Empty
            "120"              -> (None, None)   # Missing separator
            "120/80/60"        -> (None, None)   # Too many parts
        """
        # Handle null/empty values
        if RiskCalculator._is_empty_or_null(bp_string):
            return None, None
        
        # Convert to string and strip whitespace
        bp_str = str(bp_string).strip()
        
        # Check for common invalid patterns before splitting
        invalid_patterns = [
            r'^[a-zA-Z_]+$',           # All letters/underscores (e.g., "INVALID", "N/A")
            r'^[a-zA-Z_]+[^/]*$',      # Starts with letters, no valid BP format
            r'INVALID',                 # Contains INVALID
            r'ERROR',                   # Contains ERROR
            r'^N/?A$',                  # N/A or NA
        ]
        
        for pattern in invalid_patterns:
            if re.search(pattern, bp_str, re.IGNORECASE):
                return None, None
        
        # Must contain exactly one '/'
        if bp_str.count('/') != 1:
            return None, None
        
        parts = bp_str.split('/')
        
        # Must have exactly 2 parts
        if len(parts) != 2:
            return None, None
        
        systolic_str, diastolic_str = parts
        
        # Both parts must be non-empty after stripping
        systolic_str = systolic_str.strip()
        diastolic_str = diastolic_str.strip()
        
        if not systolic_str or not diastolic_str:
            return None, None
        
        # Try to convert to numbers
        systolic = RiskCalculator._safe_parse_number(systolic_str)
        diastolic = RiskCalculator._safe_parse_number(diastolic_str)
        
        if systolic is None or diastolic is None:
            return None, None
        
        # Sanity check: BP values should be positive and within reasonable range
        # Systolic typically 70-250, Diastolic typically 40-150
        if systolic <= 0 or diastolic <= 0:
            return None, None
        
        return systolic, diastolic

    @staticmethod
    def calculate_bp_score(bp_string):
        """
        Calculate blood pressure risk score.
        
        Scoring (uses HIGHER risk if systolic/diastolic fall in different categories):
        - Normal (Systolic <120 AND Diastolic <80): 1 point
        - Elevated (Systolic 120-129 AND Diastolic <80): 2 points
        - Stage 1 (Systolic 130-139 OR Diastolic 80-89): 3 points
        - Stage 2 (Systolic >=140 OR Diastolic >=90): 4 points
        - Invalid/Missing: 0 points
        
        Args:
            bp_string: Blood pressure string like "120/80"
        
        Returns:
            tuple (score, is_valid) where is_valid indicates data quality
        """
        systolic, diastolic = RiskCalculator.parse_blood_pressure(bp_string)
        
        # Invalid data = 0 points, flag as data quality issue
        if systolic is None or diastolic is None:
            return 0, False
        
        # Stage 2: Systolic >= 140 OR Diastolic >= 90 (highest priority)
        if systolic >= 140 or diastolic >= 90:
            return 4, True
        
        # Stage 1: Systolic 130-139 OR Diastolic 80-89
        if (130 <= systolic <= 139) or (80 <= diastolic <= 89):
            return 3, True
        
        # Elevated: Systolic 120-129 AND Diastolic < 80
        if 120 <= systolic <= 129 and diastolic < 80:
            return 2, True
        
        # Normal: Systolic < 120 AND Diastolic < 80
        if systolic < 120 and diastolic < 80:
            return 1, True
        
        # Fallback for edge cases that don't fit any category
        # This shouldn't happen with valid data, but handle gracefully
        return 0, False

    # =========================================================================
    # TEMPERATURE SCORING
    # =========================================================================

    @staticmethod
    def calculate_temp_score(temperature):
        """
        Calculate temperature risk score.
        
        Scoring:
        - Normal (<=99.5°F): 0 points
        - Low Fever (99.6-100.9°F): 1 point
        - High Fever (>=101.0°F): 2 points
        - Invalid/Missing: 0 points
        
        Args:
            temperature: Temperature value (numeric or string)
        
        Returns:
            tuple (score, is_valid) where is_valid indicates data quality
        
        Edge Cases Handled:
            98.6           -> (0, True)   # Normal numeric
            "98.6"         -> (0, True)   # Normal string
            101.5          -> (2, True)   # High fever
            "TEMP_ERROR"   -> (0, False)  # Error string
            "invalid"      -> (0, False)  # Invalid string
            None           -> (0, False)  # Null
            ""             -> (0, False)  # Empty
            "  99.8  "     -> (1, True)   # Whitespace
        """
        # Parse the temperature value
        temp = RiskCalculator._safe_parse_number(temperature)
        
        # Invalid data = 0 points, flag as data quality issue
        if temp is None:
            return 0, False
        
        # Sanity check: temperature should be in reasonable range (90-110°F)
        # Values outside this range might indicate bad data, but we'll still score them
        
        # High Fever: >= 101.0°F
        if temp >= 101.0:
            return 2, True
        
        # Low Fever: 99.6 - 100.9°F
        if temp >= 99.6:
            return 1, True
        
        # Normal: <= 99.5°F
        return 0, True

    # =========================================================================
    # AGE SCORING
    # =========================================================================

    @staticmethod
    def calculate_age_score(age):
        """
        Calculate age risk score.
        
        Scoring:
        - Under 40 (<40 years): 1 point
        - 40-65 (inclusive): 1 point
        - Over 65 (>65 years): 2 points
        - Invalid/Missing: 0 points
        
        Args:
            age: Age value (numeric or string)
        
        Returns:
            tuple (score, is_valid) where is_valid indicates data quality
        
        Edge Cases Handled:
            45             -> (1, True)   # Middle age numeric
            "45"           -> (1, True)   # Middle age string
            70             -> (2, True)   # Over 65
            "fifty-three"  -> (0, False)  # Written out number
            "unknown"      -> (0, False)  # Unknown string
            None           -> (0, False)  # Null
            ""             -> (0, False)  # Empty
            -5             -> (0, False)  # Negative (invalid)
        """
        # Parse the age value
        age_num = RiskCalculator._safe_parse_number(age)
        
        # Invalid data = 0 points, flag as data quality issue
        if age_num is None:
            return 0, False
        
        # Sanity check: age should be positive and reasonable (0-150)
        if age_num < 0:
            return 0, False
        
        # Over 65: 2 points
        if age_num > 65:
            return 2, True
        
        # Under 40 OR 40-65: 1 point
        # Note: age >= 0 at this point
        return 1, True

    # =========================================================================
    # TOTAL RISK CALCULATION
    # =========================================================================

    @staticmethod
    def calculate_total_risk(patient):
        """
        Calculate total risk score for a patient.
        
        Total Risk = BP Score + Temp Score + Age Score
        
        Args:
            patient: dict with patient data including:
                - patient_id: Patient identifier
                - blood_pressure: string like "120/80"
                - temperature: numeric temperature in °F
                - age: numeric age in years
        
        Returns:
            dict with:
                - patient_id: Patient identifier
                - total_score: Sum of all risk scores
                - bp_score, temp_score, age_score: Individual scores
                - bp_valid, temp_valid, age_valid: Validity flags
                - has_data_quality_issue: True if any data was invalid
                - has_fever: True if temperature >= 99.6°F
                - raw_data: Original values for debugging
        """
        patient_id = patient.get('patient_id', 'UNKNOWN')
        
        # Calculate individual scores with validity flags
        bp_score, bp_valid = RiskCalculator.calculate_bp_score(
            patient.get('blood_pressure')
        )
        temp_score, temp_valid = RiskCalculator.calculate_temp_score(
            patient.get('temperature')
        )
        age_score, age_valid = RiskCalculator.calculate_age_score(
            patient.get('age')
        )
        
        # Total risk is sum of all scores
        total_score = bp_score + temp_score + age_score
        
        # Check for data quality issues (any invalid field)
        has_data_quality_issue = not (bp_valid and temp_valid and age_valid)
        
        # Check for fever (temperature >= 99.6°F)
        # Only flag fever if temperature is valid
        has_fever = False
        if temp_valid:
            temp_value = RiskCalculator._safe_parse_number(patient.get('temperature'))
            if temp_value is not None and temp_value >= 99.6:
                has_fever = True
        
        return {
            'patient_id': patient_id,
            'total_score': total_score,
            'bp_score': bp_score,
            'temp_score': temp_score,
            'age_score': age_score,
            'bp_valid': bp_valid,
            'temp_valid': temp_valid,
            'age_valid': age_valid,
            'has_data_quality_issue': has_data_quality_issue,
            'has_fever': has_fever,
            # Include raw data for debugging
            'raw_data': {
                'blood_pressure': patient.get('blood_pressure'),
                'temperature': patient.get('temperature'),
                'age': patient.get('age')
            }
        }
