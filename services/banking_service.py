import random
from datetime import datetime
from services.razorpay_service import RazorpayService

class BankingService:
    def __init__(self):
        self.razorpay = RazorpayService()
        
        # Mock database - Real app would use PostgreSQL/MongoDB
        self.accounts = {
            "USER001": {
                "name": "Kuna Harish",
                "phone": "9876543210",
                "balance": 25000,
                "account_number": "1234567890",
                "ifsc": "SBIN0001234",
                "email": "harish@example.com",
                "transactions": []
            },
            "USER002": {
                "name": "Test User",
                "phone": "9876543211",
                "balance": 15000,
                "account_number": "0987654321",
                "ifsc": "SBIN0001234",
                "email": "test@example.com",
                "transactions": []
            }
        }
    
    def get_balance(self, user_id):
        """Get account balance"""
        account = self.accounts.get(user_id)
        if account:
            return {
                "success": True,
                "balance": account['balance'],
                "account_number": account['account_number'],
                "name": account['name'],
                "ifsc": account['ifsc']
            }
        return {"success": False, "error": "खाता नहीं मिला (Account not found)"}
    
    def transfer_money(self, from_user, to_account, amount):
        """Transfer money using Razorpay"""
        account = self.accounts.get(from_user)
        
        if not account:
            return {"success": False, "error": "खाता नहीं मिला"}
        
        if account['balance'] < amount:
            return {"success": False, "error": "पर्याप्त शेष नहीं है (Insufficient balance)"}
        
        # Create Razorpay order for tracking
        receipt_id = f"TXN{random.randint(100000, 999999)}"
        razorpay_order = self.razorpay.create_order(amount, receipt_id)
        
        if not razorpay_order['success']:
            return {"success": False, "error": "Payment gateway error"}
        
        # Process transfer
        account['balance'] -= amount
        transaction_id = receipt_id
        
        transaction = {
            "id": transaction_id,
            "razorpay_order_id": razorpay_order.get('order_id'),
            "type": "transfer",
            "amount": amount,
            "to": to_account,
            "timestamp": datetime.now().isoformat(),
            "status": "success",
            "description": f"Transfer to {to_account}"
        }
        
        account['transactions'].append(transaction)
        
        return {
            "success": True,
            "transaction_id": transaction_id,
            "razorpay_order_id": razorpay_order.get('order_id'),
            "new_balance": account['balance'],
            "amount": amount,
            "to_account": to_account
        }
    
    def pay_bill(self, user_id, bill_type, amount, bill_number=""):
        """Pay utility bill using Razorpay"""
        account = self.accounts.get(user_id)
        
        if not account:
            return {"success": False, "error": "खाता नहीं मिला"}
        
        if account['balance'] < amount:
            return {"success": False, "error": "पर्याप्त शेष नहीं है"}
        
        # Create payment link for bill
        description = f"{bill_type} bill payment"
        payment_link = self.razorpay.create_payment_link(
            amount,
            description,
            account['phone'],
            account['name']
        )
        
        if not payment_link['success']:
            return {"success": False, "error": "Payment link creation failed"}
        
        # Process bill payment
        account['balance'] -= amount
        transaction_id = f"BILL{random.randint(100000, 999999)}"
        
        transaction = {
            "id": transaction_id,
            "payment_link_id": payment_link.get('payment_link_id'),
            "payment_url": payment_link.get('short_url'),
            "type": "bill_payment",
            "bill_type": bill_type,
            "bill_number": bill_number,
            "amount": amount,
            "timestamp": datetime.now().isoformat(),
            "status": "success",
            "description": f"{bill_type} bill payment"
        }
        
        account['transactions'].append(transaction)
        
        return {
            "success": True,
            "transaction_id": transaction_id,
            "payment_link": payment_link.get('short_url'),
            "new_balance": account['balance'],
            "bill_type": bill_type,
            "amount": amount
        }
    
    def get_transactions(self, user_id, limit=10):
        """Get recent transactions"""
        account = self.accounts.get(user_id)
        if account:
            transactions = account['transactions'][-limit:]
            return {
                "success": True,
                "transactions": transactions,
                "count": len(transactions)
            }
        return {"success": False, "error": "खाता नहीं मिला"}
    
    def get_user_info(self, user_id):
        """Get user account information"""
        account = self.accounts.get(user_id)
        if account:
            return {
                "success": True,
                "user": {
                    "name": account['name'],
                    "phone": account['phone'],
                    "email": account['email'],
                    "account_number": account['account_number'],
                    "ifsc": account['ifsc'],
                    "balance": account['balance']
                }
            }
        return {"success": False, "error": "खाता नहीं मिला"}
