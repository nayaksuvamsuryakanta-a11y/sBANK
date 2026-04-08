"""
bank_core.py
Backend logic for Bank Account Simulation.
Handles authentication, transactions, interest, persistence, and exports.
"""
import json
import os
import csv
from datetime import datetime


class BankSystem:
    def __init__(self, data_file="bank_data.json"):
        self.data_file = data_file
        self.accounts = {}
        self._load_data()

    def _load_data(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as f:
                    self.accounts = json.load(f)
            except json.JSONDecodeError:
                self._create_default_accounts()
        else:
            self._create_default_accounts()

    def _create_default_accounts(self):
        self.accounts = {
            "1001": {"pin": "1111", "name": "Alice Smith", "type": "Savings", "balance": 5000.00, "transactions": []},
            "1002": {"pin": "2222", "name": "Bob Johnson", "type": "Current", "balance": 10000.00, "transactions": []},
            "1003": {"pin": "3333", "name": "Charlie Davis", "type": "Savings", "balance": 2500.00, "transactions": []}
        }
        self._save_data()

    def _save_data(self):
        with open(self.data_file, 'w') as f:
            json.dump(self.accounts, f, indent=4)

    def authenticate(self, acc_num: str, pin: str) -> dict:
        acc_num = str(acc_num).strip()
        pin = str(pin).strip()
        if acc_num not in self.accounts:
            raise ValueError("Account not found. Please check your number.")
        if self.accounts[acc_num]["pin"] != pin:
            raise ValueError("Incorrect PIN. Access denied.")
        return self.accounts[acc_num]

    def _log_transaction(self, acc_num: str, txn_type: str, amount: float, details: str = ""):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.accounts[acc_num]["transactions"].append({
            "type": txn_type,
            "amount": round(float(amount), 2),
            "timestamp": timestamp,
            "details": details
        })

    def deposit(self, acc_num: str, amount: float):
        amount = float(amount)
        if amount <= 0:
            raise ValueError("Deposit amount must be positive.")
        self.accounts[acc_num]["balance"] += amount
        self._log_transaction(acc_num, "Deposit", amount, "Cash/Online deposit")
        self._save_data()

    def withdraw(self, acc_num: str, amount: float):
        amount = float(amount)
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive.")
        if self.accounts[acc_num]["balance"] < amount:
            raise ValueError("Insufficient balance for withdrawal.")
        self.accounts[acc_num]["balance"] -= amount
        self._log_transaction(acc_num, "Withdraw", amount, "ATM/Counter withdrawal")
        self._save_data()

    def transfer(self, from_acc: str, to_acc: str, amount: float):
        amount = float(amount)
        to_acc = str(to_acc).strip()
        if to_acc not in self.accounts:
            raise ValueError("Recipient account does not exist.")
        if amount <= 0:
            raise ValueError("Transfer amount must be positive.")
        if self.accounts[from_acc]["balance"] < amount:
            raise ValueError("Insufficient balance for transfer.")
        if from_acc == to_acc:
            raise ValueError("Cannot transfer to the same account.")

        self.accounts[from_acc]["balance"] -= amount
        self._log_transaction(from_acc, "Transfer Out", amount, f"To {to_acc}")
        self.accounts[to_acc]["balance"] += amount
        self._log_transaction(to_acc, "Transfer In", amount, f"From {from_acc}")
        self._save_data()

    def calculate_interest(self, acc_num: str) -> float:
        acc = self.accounts[acc_num]
        rate = 0.05 if acc["type"] == "Savings" else 0.02
        interest = acc["balance"] * rate
        acc["balance"] += interest
        self._log_transaction(acc_num, "Interest Credit", interest, f"Annual {rate * 100}% interest")
        self._save_data()
        return interest

    def get_history(self, acc_num: str) -> list:
        return self.accounts[acc_num].get("transactions", [])

    def export_history(self, acc_num: str, filename: str = "transactions.csv"):
        history = self.get_history(acc_num)
        if not history:
            raise ValueError("No transaction history available.")
        with open(filename, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=["type", "amount", "timestamp", "details"])
            writer.writeheader()
            writer.writerows(history)