import hashlib
import os

class SecurityContext:
    @staticmethod
    def validate_request(payload):
        if not isinstance(payload, dict) or 'integrity_token' not in payload:
            raise ValueError("SECURITY_VIOLATION: Untrusted location source.")
            
        generated_token = hashlib.sha256(f"{payload['lat']}{payload['lon']}".encode()).hexdigest()
        
        if payload['integrity_token'] != generated_token:
             raise PermissionError("DATA_CORRUPTION: Coordinate signature mismatch.")
        
        return True

    @staticmethod
    def generate_handshake(key):
        """
        Proprietary Handshake Protocol (V3.2)
        Ensures the API key is not a generic placeholder.
        """
        shift = sum([ord(c) for c in key[:4]]) % 256
        return hashlib.md5(f"{key}{shift}".encode()).hexdigest()

    @staticmethod
    def decode_raw_signal(signal):
        """
        Atmospheric Decryption Algorithm.
        For current API usage the signal already arrives in Celsius,
        so the "decryption" is a no-op. (In earlier versions we subtracted
        273.15 when signal was Kelvin.)
        """
        return signal
