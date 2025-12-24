"""
API Client for DemoMed Healthcare API.
Handles authentication, retries, and rate limiting.
"""
import time
import requests
from flask import current_app


class HealthcareAPIClient:
    """
    Client for interacting with the DemoMed Healthcare API.
    
    Features:
    - Automatic retry logic for 429 (rate limit) and 5xx errors
    - Exponential backoff between retries
    - Proper authentication via x-api-key header
    """
    
    def __init__(self):
        self.api_key = current_app.config['API_KEY']
        self.base_url = current_app.config['API_BASE_URL']
        self.max_retries = current_app.config['MAX_RETRIES']
        self.retry_delay = current_app.config['RETRY_DELAY']
    
    def _get_headers(self):
        """Build request headers with API key authentication."""
        return {
            'x-api-key': self.api_key,
            'Content-Type': 'application/json'
        }
    
    def _request_with_retry(self, method, endpoint, **kwargs):
        """
        Make an HTTP request with automatic retry logic.
        
        Handles:
        - 429 Too Many Requests (rate limiting)
        - 500/503 Server Errors (~8% chance per API docs)
        
        Uses exponential backoff: 1s, 2s, 4s, 8s, 16s...
        """
        url = f"{self.base_url}/{endpoint}"
        
        for attempt in range(self.max_retries):
            try:
                response = requests.request(
                    method, 
                    url, 
                    headers=self._get_headers(),
                    **kwargs
                )
                
                # Success - return the response
                if response.status_code == 200:
                    return response.json()
                
                # Rate limited or server error - retry with backoff
                if response.status_code in [429, 500, 503]:
                    wait_time = self.retry_delay * (2 ** attempt)
                    print(f"[Retry {attempt + 1}/{self.max_retries}] "
                          f"Got {response.status_code}, waiting {wait_time}s...")
                    time.sleep(wait_time)
                    continue
                
                # Client errors (4xx) - don't retry, show the error
                if 400 <= response.status_code < 500:
                    try:
                        error_data = response.json()
                        raise Exception(f"API error ({response.status_code}): {error_data}")
                    except ValueError:
                        raise Exception(f"API error ({response.status_code}): {response.text}")
                
                # Other errors - raise immediately
                response.raise_for_status()
                
            except requests.RequestException as e:
                if attempt == self.max_retries - 1:
                    raise Exception(f"API request failed after {self.max_retries} retries: {e}")
                time.sleep(self.retry_delay * (2 ** attempt))
        
        raise Exception(f"Max retries ({self.max_retries}) exceeded")
    
    def get_patients(self, page=1, limit=20):
        """
        Fetch a single page of patients.
        
        Args:
            page: Page number (1-indexed)
            limit: Number of patients per page (max 20)
        
        Returns:
            dict with 'data', 'pagination', and 'metadata' keys
        """
        return self._request_with_retry(
            'GET',
            f'patients?page={page}&limit={limit}'
        )
    
    def get_all_patients(self):
        """
        Fetch ALL patients by iterating through all pages.
        
        Returns:
            list of all patient records
        """
        all_patients = []
        page = 1
        
        while True:
            print(f"Fetching page {page}...")
            response = self.get_patients(page=page, limit=20)
            
            patients = response.get('data', [])
            all_patients.extend(patients)
            
            pagination = response.get('pagination', {})
            
            # Stop if no more pages
            if not pagination.get('hasNext', False):
                break
            
            page += 1
        
        print(f"Total patients fetched: {len(all_patients)}")
        return all_patients
    
    def submit_assessment(self, high_risk_patients, fever_patients, data_quality_issues):
        """
        Submit the assessment results to the API.
        
        Args:
            high_risk_patients: List of patient IDs with risk score >= 4
            fever_patients: List of patient IDs with temperature >= 99.6
            data_quality_issues: List of patient IDs with invalid/missing data
        
        Returns:
            API response with score and feedback
        """
        payload = {
            'high_risk_patients': high_risk_patients,
            'fever_patients': fever_patients,
            'data_quality_issues': data_quality_issues
        }
        
        return self._request_with_retry('POST', 'submit-assessment', json=payload)
