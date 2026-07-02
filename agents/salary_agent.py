import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from utils.helpers import get_logger

logger = get_logger("SalaryAgent")

class SalaryAgent:
    """Agent that trains a regression model to estimate candidate market value based on stack & experience."""
    def __init__(self):
        self.model = LinearRegression()
        self._train_model()

    def _train_model(self):
        """Generates synthetic salary records and trains a LinearRegression model."""
        np.random.seed(42)
        n_samples = 300
        
        # Features: 
        # 1. Years of experience (0 to 10)
        # 2. System Design capability (0 or 1)
        # 3. AI / LLM Engineering capability (0 or 1)
        # 4. Big Tech target multiplier (0 or 1)
        experience = np.random.randint(0, 11, n_samples)
        sys_design = np.random.choice([0, 1], n_samples, p=[0.6, 0.4])
        ai_ml = np.random.choice([0, 1], n_samples, p=[0.7, 0.3])
        big_tech = np.random.choice([0, 1], n_samples, p=[0.8, 0.2])
        
        # Target: Salary in thousands of dollars (USD)
        # Base: $85k, Experience: +$8k/year, SysDesign: +$15k, AI/ML: +$22k, BigTech: +$35k, with noise
        noise = np.random.normal(0, 5, n_samples)
        salary = 85 + (experience * 8) + (sys_design * 15) + (ai_ml * 22) + (big_tech * 35) + noise
        
        # Train model
        self.X = pd.DataFrame({
            "experience": experience,
            "system_design": sys_design,
            "ai_ml": ai_ml,
            "big_tech": big_tech
        })
        self.y = salary
        self.model.fit(self.X, self.y)
        logger.info("Salary predictive model trained successfully.")

    def predict_salary(self, experience_years: int, skills: list, target_company: str) -> dict:
        """Predicts estimated salary and calculates features contribution weights."""
        has_sys_design = 1 if any("design" in s.lower() or "architecture" in s.lower() for s in skills) else 0
        has_ai_ml = 1 if any(t in "".join(skills).lower() for t in ["ml", "ai", "pytorch", "tensorflow", "generative", "llm", "langchain"]) else 0
        is_big_tech = 1 if target_company.lower() in ["google", "microsoft", "meta", "openai", "anthropic", "netflix", "apple", "amazon"] else 0
        
        input_data = pd.DataFrame([{
            "experience": experience_years,
            "system_design": has_sys_design,
            "ai_ml": has_ai_ml,
            "big_tech": is_big_tech
        }])
        
        pred_k = self.model.predict(input_data)[0]
        predicted_salary = int(pred_k * 1000)
        
        # Calculate impact metrics
        coefs = self.model.coef_
        intercept = self.model.intercept_
        
        impact = {
            "Base Salary": int(intercept * 1000),
            "Experience Contribution": int(experience_years * coefs[0] * 1000),
            "System Design Value": int(has_sys_design * coefs[1] * 1000),
            "AI/ML Engineering Value": int(has_ai_ml * coefs[2] * 1000),
            "Big Tech Premium": int(is_big_tech * coefs[3] * 1000)
        }
        
        return {
            "predicted_salary": predicted_salary,
            "salary_range": f"${predicted_salary - 10000:,} - ${predicted_salary + 10000:,}",
            "impact_breakdown": impact,
            "coefficients": {
                "experience_per_year": int(coefs[0] * 1000),
                "system_design_skills": int(coefs[1] * 1000),
                "ai_ml_skills": int(coefs[2] * 1000),
                "big_tech_bonus": int(coefs[3] * 1000)
            }
        }
