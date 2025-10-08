from fastapi import FastAPI
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, computed_field
from typing import Annotated, Literal
import pandas as pd
import pickle


with open('ML_with_fastapi/model.pkl', 'rb') as f:
    model = pickle.load(f)
    
app=FastAPI()

tier_1_cities = ["Mumbai", "Delhi", "Bangalore", "Chennai", "Kolkata", "Hyderabad", "Pune"]
tier_2_cities = [
    "Jaipur", "Chandigarh", "Indore", "Lucknow", "Patna", "Ranchi", "Visakhapatnam", "Coimbatore",
    "Bhopal", "Nagpur", "Vadodara", "Surat", "Rajkot", "Jodhpur", "Raipur", "Amritsar", "Varanasi",
    "Agra", "Dehradun", "Mysore", "Jabalpur", "Guwahati", "Thiruvananthapuram", "Ludhiana", "Nashik",
    "Allahabad", "Udaipur", "Aurangabad", "Hubli", "Belgaum", "Salem", "Vijayawada", "Tiruchirappalli",
    "Bhavnagar", "Gwalior", "Dhanbad", "Bareilly", "Aligarh", "Gaya", "Kozhikode", "Warangal",
    "Kolhapur", "Bilaspur", "Jalandhar", "Noida", "Guntur", "Asansol", "Siliguri"
]


class UserInput(BaseModel):
    
    age : Annotated[int, Field(..., gt=0, lt=120, description='Age of the user')]
    weight : Annotated[float, Field(..., gt=0, description='Weight of user in KG')]
    height : Annotated[float, Field(..., gt=0, lt=2.5, description='Height of the ')]
    income_lpa : Annotated[float, Field(..., gt=0, description='Income of user in LPA')]
    smoker : Annotated[bool, Field(..., description='Is user a smoker')]
    city : Annotated[str, Field(..., description='City of user that belongs to')]
    occupation : Annotated[Literal['retired', 'freelancer', 'student', 'government_job',
                                   'business_owner', 'unemployed', 'private_job'], Field(..., description='Occupation of the user')]
    
    
    # calculate the bmi, age_group, lifestyle_risk, city_tier
    # bmi
    @computed_field
    @property
    def bmi(self) -> float:
        bmi=round(self.weight/(self.height**2), 2)
        return bmi
    
    # age_group
    @computed_field
    @property
    def age_group(self) -> str:
        if self.age < 25:
            return "young"
        elif self.age < 45:
            return "adult"
        elif self.age < 60:
            return "middle_aged"
        else:
            return "senior"
        
    # lifestyle_risk
    @computed_field
    @property
    def lifestyle_risk(self) -> str:
        if self.smoker and self.bmi > 30:
            return "high"
        elif self.smoker or self.bmi > 27:
            return "medium"
        else:
            return "low"
        
    
    # city_tier
    @computed_field
    @property
    def city_tier(self) -> str:
        if self.city in tier_1_cities:
            return 1
        elif self.city in tier_2_cities:
            return 2
        else:
            return 3
        
        
# create api, since we are sending new data to server so use post 
@app.post('/predict')
def predict_premium(data : UserInput):
    
    input_df=pd.DataFrame([{
        'bmi' : data.bmi,
        'age_group' : data.age_group,
        'lifestyle_risk' : data.lifestyle_risk,
        'city_tier' : data.city_tier,
        'income_lpa' : data.income_lpa,
        'occupation' : data.occupation
    }])
    
    prediction = model.predict(input_df)[0]
    return JSONResponse(status_code=200, content={'predicted_category' : prediction})



# /predict and .predict both are not same /predict is API route name but .predict is the method of ml model that compute output. we can write ant 
# route name. 

'''
Remark:- prediction = model.predict(input_df)[0] where prediction is an array of element of insurance_premium_category i.e. high, medium, 
low so predict will return this any one category for each row so by using [0] it will always for first row. so why use [0]? Because in
API we are sending one user’s data(bmi, age_group, lifestyle_risk, city_tier, income_plan, occupation) at a time for prediction, your input_df 
has just one row. So model.predict(input_df) will return an array of length 1. so to extract the element of 1 length array we used [0], 
bcoz array like array(['High'], dtype=object) so by providing [0] it return 'High' only. we will provide one user info in localhost:8000/docs
'''