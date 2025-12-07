import razorpay
from config import Config
import random

class RazorpayService:
    def __init__(self):
        self.client = razorpay.Client(auth=(
            Config.RAZORPAY_KEY_ID,
            Config.RAZORPAY_KEY_SECRET
        ))
    
    def create_payment_link(self, amount, description, customer_phone, customer_name):
        """Create payment link for bill payment"""
        try:
            payment_link = self.client.payment_link.create({
                "amount": amount * 100,  # Convert to paise
                "currency": "INR",
                "description": description,
                "customer": {
                    "name": customer_name,
                    "phone": customer_phone
                },
                "notify": {
                    "sms": True,
                    "email": False
                }
            })
            
            return {
                "success": True,
                "payment_link_id": payment_link['id'],
                "short_url": payment_link['short_url'],
                "amount": amount
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def create_order(self, amount, receipt_id):
        """Create Razorpay order for payment"""
        try:
            order = self.client.order.create({
                "amount": amount * 100,  # Convert to paise
                "currency": "INR",
                "receipt": receipt_id,
                "payment_capture": 1  # Auto capture
            })
            
            return {
                "success": True,
                "order_id": order['id'],
                "amount": amount,
                "currency": "INR"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def verify_payment(self, payment_id, order_id, signature):
        """Verify payment signature"""
        try:
            self.client.utility.verify_payment_signature({
                'razorpay_payment_id': payment_id,
                'razorpay_order_id': order_id,
                'razorpay_signature': signature
            })
            return {"success": True, "verified": True}
        except:
            return {"success": False, "verified": False}
    
    def fetch_payment(self, payment_id):
        """Fetch payment details"""
        try:
            payment = self.client.payment.fetch(payment_id)
            return {
                "success": True,
                "payment": payment
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def create_contact(self, name, phone, email=""):
        """Create contact for payouts"""
        try:
            contact = self.client.contact.create({
                "name": name,
                "contact": phone,
                "email": email,
                "type": "customer"
            })
            return {"success": True, "contact_id": contact['id']}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def create_fund_account(self, contact_id, account_number, ifsc):
        """Create fund account for bank transfers"""
        try:
            fund_account = self.client.fund_account.create({
                "contact_id": contact_id,
                "account_type": "bank_account",
                "bank_account": {
                    "name": "Beneficiary Name",
                    "ifsc": ifsc,
                    "account_number": account_number
                }
            })
            return {"success": True, "fund_account_id": fund_account['id']}
        except Exception as e:
            return {"success": False, "error": str(e)}
