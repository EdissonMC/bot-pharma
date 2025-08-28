"""
External API integration services for pharmacy data management.

This module handles all external API communications for pharmacy data retrieval,
prescription volume calculations, and business insights generation. Provides
robust error handling and data enrichment capabilities for the chatbot system.

Author: Pharmacy Chatbot System
Version: 1.0
"""
import requests
from config.config import Config

class PharmacyAPI:
    """
    Comprehensive pharmacy data integration and enrichment service.
    
    Manages communication with external pharmacy databases, calculates
    derived metrics like prescription volumes, and generates business
    insights for improved customer interactions.
    
    Features:
    - Phone-based pharmacy lookup
    - Prescription volume calculation from transaction data
    - Pharmacy specialization detection
    - Robust error handling for API failures
    
    Attributes:
        base_url (str): Base URL for pharmacy API endpoints
        
    Example:
        >>> api = PharmacyAPI()
        >>> pharmacy = api.get_pharmacy_by_phone("+1-555-123-4567")
        >>> print(f"Found: {pharmacy['name']} - {pharmacy['rx_volume']} rx/month")
    """
    
    def __init__(self):
        """
        Initialize the pharmacy API client with configuration settings.
        
        Sets up the base URL and any required authentication parameters
        for communicating with the external pharmacy database.
        """
        self.base_url = Config.PHARMACY_API_URL

    def get_pharmacy_by_phone(self, phone_number: str) -> dict:
        """
        Retrieve comprehensive pharmacy data by phone number lookup.
        
        Performs phone-based pharmacy lookup with automatic data enrichment
        including prescription volume calculation and business insights generation.
        Handles API failures gracefully with appropriate error logging.
        
        Args:
            phone_number (str): Phone number to search for in pharmacy database
            
        Returns:
            dict|None: Complete pharmacy data with enriched metrics, or None if not found
            
        Example:
            >>> api = PharmacyAPI()
            >>> pharmacy = api.get_pharmacy_by_phone("+1-555-123-4567")
            >>> if pharmacy:
            ...     print(f"Found {pharmacy['name']} with {pharmacy['rx_volume']} rx/month")
            >>> else:
            ...     print("Pharmacy not found")
        """
        try:
            response = requests.get(f"{self.base_url}")
            pharmacies = response.json()
            
            # Find pharmacy with matching phone number
            for pharmacy in pharmacies:
                if pharmacy.get("phone") == phone_number:
                    #print(f"Found pharmacy: {pharmacy}")
                    
                    # Calculate and add rx_volume to the pharmacy data
                    pharmacy["rx_volume"] = self.calculate_rx_volume(pharmacy)
                    
                    # Add pharmacy insights
                    pharmacy["insights"] = self.get_pharmacy_insights(pharmacy)
                    
                    return pharmacy
            return None
            
        except requests.RequestException as e:
            print(f"Error fetching pharmacy data: {e}")
            return None

    
    def calculate_rx_volume(self, pharmacy_data: dict) -> str:
        """
        Calculate estimated monthly prescription volume from transaction data.
        
        Analyzes prescription transaction history to estimate monthly volume.
        Uses intelligent algorithms to extrapolate from available data points
        and provide realistic volume estimates for business planning.
        
        Args:
            pharmacy_data (dict): Raw pharmacy data containing prescription records
            
        Returns:
            str: Estimated monthly prescription volume as string
            
        Example:
            >>> pharmacy_data = {"prescriptions": [{"drug": "Metformin", "count": 25}]}
            >>> volume = api.calculate_rx_volume(pharmacy_data)
            >>> print(f"Estimated volume: {volume}")  # "100"
        """
        try:
            prescriptions = pharmacy_data.get("prescriptions", [])
            if not prescriptions:
                return "Unknown"
            
            # Sum all prescription counts
            total_count = sum(prescription.get("count", 0) for prescription in prescriptions)
            
            # Assume the data represents weekly counts, multiply by 4 for monthly
            monthly_volume = total_count * 4
            
            # Format the number with commas for readability
            return f"{monthly_volume:,}"
            
        except Exception as e:
            print(f"Error calculating rx_volume: {e}")
            return "Unknown"


    def get_pharmacy_insights(self, pharmacy_data: dict) -> dict:
        """
        Generate insights about the pharmacy based on prescription data
        """
        try:
            prescriptions = pharmacy_data.get("prescriptions", [])
            if not prescriptions:
                return {
                    "top_medications": [],
                    "volume_category": "Unknown",
                    "specialization": "General"
                }
            
            # Sort medications by count
            sorted_meds = sorted(prescriptions, key=lambda x: x.get("count", 0), reverse=True)
            top_medications = [med.get("drug", "Unknown") for med in sorted_meds[:3]]
            
            # Calculate total volume
            total_volume = sum(med.get("count", 0) for med in prescriptions) * 4  # Monthly estimate
            
            # Determine volume category
            if total_volume >= 5000:
                volume_category = "High Volume"
            elif total_volume >= 1000:
                volume_category = "Medium Volume"
            else:
                volume_category = "Small Volume"
            
            # Determine specialization based on top medications
            specialization = self._determine_specialization(top_medications)
            
            return {
                "top_medications": top_medications,
                "volume_category": volume_category,
                "specialization": specialization,
                "total_monthly_volume": total_volume
            }
            
        except Exception as e:
            print(f"Error generating pharmacy insights: {e}")
            return {
                "top_medications": [],
                "volume_category": "Unknown",
                "specialization": "General"
            }

    def _determine_specialization(self, top_medications: list) -> str:
        """
        Determine pharmacy specialization based on top medications
        """
        diabetes_meds = ["Metformin", "Insulin", "Glipizide"]
        cardio_meds = ["Lisinopril", "Atorvastatin", "Metoprolol"]
        gastro_meds = ["Omeprazole", "Pantoprazole", "Lansoprazole"]
        
        if any(med in diabetes_meds for med in top_medications):
            return "Diabetes Care"
        elif any(med in cardio_meds for med in top_medications):
            return "Cardiovascular Care"
        elif any(med in gastro_meds for med in top_medications):
            return "Gastroenterology"
        else:
            return "General Practice"
