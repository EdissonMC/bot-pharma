"""
Prescription volume analysis and tailored recommendation system.

This module provides intelligent analysis of pharmacy prescription volumes
to deliver appropriately scaled recommendations and benefits messaging.
Supports both standard and high-volume pharmacy operations with specialized
feature emphasis based on operational scale.

Author: Pharmacy Chatbot System
Version: 1.0
"""
from ..prompt import VOLUME_RESPONSE, HIGH_VOLUME_BENEFITS

class VolumeAnalyzer:
    """
    Intelligent prescription volume analyzer for tailored pharmacy recommendations.
    
    Analyzes pharmacy prescription volumes to provide appropriately scaled
    messaging about Pharmesol benefits. Distinguishes between standard
    and high-volume operations to emphasize relevant features and capabilities.
    
    Volume Thresholds:
    - Standard Volume: < 5,000 prescriptions/month
    - High Volume: >= 5,000 prescriptions/month (enterprise features emphasized)
    
    Example:
        >>> analyzer = VolumeAnalyzer()
        >>> response = analyzer.analyze_volume("8500")
        >>> print("With 8500 prescriptions monthly... concurrent calling capabilities...")
        >>> response = analyzer.analyze_volume("1200") 
        >>> print("With 1200 prescriptions monthly, our solutions can help...")
    """
    
    @staticmethod
    def analyze_volume(rx_volume: str) -> str:
        """
        Generate volume-appropriate recommendations and benefit messaging.
        
        Analyzes the prescription volume to determine appropriate messaging
        scale and feature emphasis. High-volume pharmacies receive additional
        enterprise-focused benefits while standard volume pharmacies get
        efficiency-focused messaging.
        
        Args:
            rx_volume (str): Monthly prescription volume as string (may include commas)
            
        Returns:
            str: Tailored response with volume-appropriate benefits and features
            
        Example:
            >>> VolumeAnalyzer.analyze_volume("8500")
            "With 8500 prescriptions monthly... [enterprise features]"
            >>> VolumeAnalyzer.analyze_volume("1200")
            "With 1200 prescriptions monthly, our solutions can help..."
            
        Note:
            Gracefully handles malformed input by falling back to generic response
        """
        try:
            if rx_volume == "Unknown" or not rx_volume:
                return "Based on your pharmacy's needs, our solutions can help you optimize operations and improve efficiency."
            
            # Clean and parse volume number (handle commas, plus signs)
            volume_num = int(rx_volume.replace(",", "").replace("+", "").strip())
            
            base_response = VOLUME_RESPONSE.format(rx_volume=rx_volume)
            
            # High-volume pharmacies get additional enterprise benefits
            if volume_num >= 5000:
                return base_response + "\n\n" + HIGH_VOLUME_BENEFITS
            else:
                return base_response
                
        except (ValueError, AttributeError):
            # Fallback for invalid input formats
            return VOLUME_RESPONSE.format(rx_volume=rx_volume)
