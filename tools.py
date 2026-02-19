import math

def calculate_emi(principal: float, annual_interest_rate: float, years: int):
    try:
        monthly_rate = annual_interest_rate / (12 * 100)
        months = years * 12

        emi = principal * monthly_rate * math.pow(1 + monthly_rate, months) / (math.pow(1 + monthly_rate, months) - 1)
        total_payment = emi * months
        total_interest = total_payment - principal

        return {
            "emi": round(emi, 2),
            "total_payment": round(total_payment, 2),
            "total_interest": round(total_interest, 2),
            "months": months
        }

    except Exception as e:
        return {"error": str(e)}
