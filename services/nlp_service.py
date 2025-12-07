import re

class NLPService:
    def __init__(self):
        self.intents = {
            'check_balance': [
                'बैलेंस', 'balance', 'शेष', 'खाता', 'account', 
                'balance check', 'बैलेंस चेक', 'खाते में कितना',
                'balance kitna', 'kitna paisa', 'मेरे खाते में'
            ],
            'transfer': [
                'भेजो', 'transfer', 'send', 'पैसे भेज', 'money send',
                'transfer karo', 'भेज दो', 'paisa bhejo', 'payment',
                'पैसा ट्रांसफर', 'money transfer'
            ],
            'pay_bill': [
                'बिल', 'bill', 'भुगतान', 'payment', 'pay',
                'bill pay', 'बिल भरो', 'bijli bill', 'electricity',
                'phone bill', 'water bill', 'बिजली का बिल'
            ],
            'transaction_history': [
                'history', 'transactions', 'लेनदेन', 'इतिहास',
                'transaction history', 'पुराने लेनदेन', 'statement'
            ]
        }
    
    def detect_intent(self, text):
        """Detect user intent from text"""
        text_lower = text.lower()
        
        for intent, keywords in self.intents.items():
            for keyword in keywords:
                if keyword in text_lower:
                    return {
                        "intent": intent,
                        "confidence": 0.9,
                        "text": text
                    }
        
        return {
            "intent": "unknown",
            "confidence": 0.0,
            "text": text
        }
    
    def extract_amount(self, text):
        """Extract amount from text"""
        numbers = re.findall(r'\d+', text)
        if numbers:
            return int(numbers[0])
        return None
    
    def extract_account_number(self, text):
        """Extract account number (10 digits)"""
        account = re.findall(r'\b\d{10}\b', text)
        if account:
            return account[0]
        return None
    
    def extract_bill_type(self, text):
        """Extract bill type"""
        bill_types = {
            'electricity': ['bijli', 'बिजली', 'electricity', 'light'],
            'water': ['pani', 'पानी', 'water'],
            'phone': ['phone', 'फोन', 'mobile', 'मोबाइल'],
            'gas': ['gas', 'गैस', 'lpg']
        }
        
        text_lower = text.lower()
        for bill_type, keywords in bill_types.items():
            for keyword in keywords:
                if keyword in text_lower:
                    return bill_type
        return 'other'
    
    def parse_command(self, text):
        """Parse complete voice command"""
        intent_data = self.detect_intent(text)
        amount = self.extract_amount(text)
        account = self.extract_account_number(text)
        bill_type = self.extract_bill_type(text)
        
        return {
            "intent": intent_data["intent"],
            "amount": amount,
            "account_number": account,
            "bill_type": bill_type,
            "original_text": text,
            "confidence": intent_data["confidence"]
        }
