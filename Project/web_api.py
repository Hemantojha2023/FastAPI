from fastapi import FastAPI, Path, HTTPException, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, computed_field
from typing import Annotated, Literal, Optional
import json

app=FastAPI()

# load data and open in read mode
def load_data():
    with open('patients.json', 'r') as f:
        data=json.load(f)  # convert to dictionary
    return data

def save_data(data1):     # here data1 is the new data that user will enter in patients.json file
    with open('patients.json', 'w') as f:
        json.dump(data1, f, indent=4)   # write a dict and convert it into a json file. indent=4 used for pretty-print

# first endpoint(home)
@app.get('/')
def home():
    return {'message' : 'Patient Management System API'}

# Second end point(about)
@app.get('/about')
def about():
    return {'message' : 'A fully functional api to manage your patient records'}

# 3rd end point to retrieve(view) the data
@app.get('/view')
def view():
    data = load_data()   # to retrieve data first load using function name then return it.
    return data




# Path parameters
@app.get('/view/{patient_id}')   # Since patient_id is dynamic segment of url path so it will be actual id value during run the api
def view_patient(patient_id : str):
    # load all the patients
    data=load_data()
    
    print("Available keys:", list(data.keys()))   # debug
    print("Patient ID requested:", patient_id)
    
    if patient_id in data:
        return data[patient_id]
    return {'error' : 'Patient not found'}    # it is else statement 


# first improvement in path parameters  --> redability 
@app.get('/retrieve/{patient_id}')
def view_patient(patient_id : str = Path(..., title='Retrieving particular resource', description='ID of Patient', example='P001')):
    data=load_data()
    
    if patient_id in data:
        return data[patient_id]
    return {'error' : 'Patient not found'}

# in Path() i used ... three dot it means that it tells that this path parameters patient_id is required. it is a way to mention that required parameter.



# Second improvement HTTP status code + HTTPException
@app.get('/view1/{patient_id}')
def view_patient(patient_id : str=Path(..., description='ID of patient', example='P001')):
    data=load_data()
    if patient_id in data:
        return data[patient_id]
    # It is else statement rather than normal error we implimented HTTP Exception i.e. custom exception
    raise HTTPException(status_code=404, detail='Patient not found') 


# Retrieve(view) data in ascending or descending based some key like height, weight, bmi
# Query parameter --> Sorting, with Query function
@app.get('/sort')
def sort_patients(sort_by : str, order : str):
    # sorting based on weight, height and bmi
    valid_field=['height', 'weight', 'bmi']
    
    if sort_by not in valid_field:
        raise HTTPException(status_code=400, detail=f'Invalid field select from {valid_field}')
    
    if order not in ['asc', 'desc']:
        raise HTTPException(status_code=400, detail='Invalid order select from asc and desc')
    
    data=load_data()
    
    sort_order=True if order=='desc' else False
    
    sorted_data=sorted(data.values(), key=lambda x : x.get(sort_by, 0), reverse=sort_order)
    return sorted_data

# improve Query parameter by using query function
@app.get('/sort1')
def sorting_patient(sort_by : str = Query(..., description='sort on the basis of height, weight or bmi'), 
                    order : str = Query(default='asc', description='sort in ascending or descinding order')):  # kept sort_by as required by using ...
                             # and order parameter is optional, where default value is asc if we wont provide order then return in ascending order
    valid_field=['height', 'weight', 'bmi']
    if sort_by not in valid_field:
        raise HTTPException(status_code=400, detail=f'Invalid field select from {valid_field}')
    
    if order not in ['asc', 'desc']:
        raise HTTPException(status_code=400, detail='Invalid order select from asc and desc')
    
    data=load_data()
    sort_order=True if order=='desc' else False
    sorted_data=sorted(data.values(), key=lambda x : x.get(sort_by, 0), reverse=sort_order)
    return sorted_data


# ******************************************************

# Create Operation --> we use Post request to create new thing

class Patient(BaseModel):
    
    id : Annotated[str, Field(..., description='ID of the patient', examples=['P001'])]
    name : Annotated[str, Field(..., description='Name of Patient')]
    city : Annotated[str, Field(..., description='City where Patient is living')]
    age : Annotated[int, Field(..., gt=0, lt=120, description='Age of the patient')]
    gender : Annotated[Literal['Male', 'Female', 'Others'], Field(..., description='Sex of patient')]
    height : Annotated[float, Field(..., gt=0, description='Height of Patient in meters')]
    weight : Annotated[float, Field(..., gt=0, description='Weight of patient in KG')]
    
    @computed_field
    @property
    def bmi(self) -> float:
        bmi=round(self.weight/(self.height**2), 2)
        return bmi
    
    @computed_field
    @property
    def verdict(self) -> str:
        if self.bmi < 18.5:       # function name i.e bmi and after self._ i.e bmi should be same
            return 'Underweight'
        elif self.bmi < 24.5:
            return 'Normal'
        elif self.bmi < 29.5:
            return 'Risk to Overweight'
        elif self.bmi < 34.5:
            return 'Overweight'
        else:
            return 'Obese'
        

  
@app.post('/create')
def create_patient(patient : Patient):        # function getting the patient object of Patient type
    
    # load existing data
    data=load_data()
    
    # Check the inserting new patient exist in data or not if exist then raise error
    if patient.id in data:
        raise HTTPException(status_code=400, detail='Patient already exist')
    
    # add new patient in the existing database if it not in existing data
    data[patient.id] = patient.model_dump(exclude=['id'])   # since data=load_data() is in dictionary form so convert patient object in dict by using
                                                              # .model_dump()
    
    # save the data
    save_data(data)
    
    # return finally json response
    return JSONResponse(status_code=201, content={'message' : 'patient created successfully'})



# ******************************************

# update operation
class PatientUpdate(BaseModel):
    
    # we are not providing here id because we asking id(patient_id) as the path parameter so it will not be the part of path parameter
    name : Annotated[Optional[str], Field(default=None, description='Name of the patient')]
    city : Annotated[Optional[str], Field(default=None, description='Current city where patient living')]
    age : Annotated[Optional[int], Field(default=None, gt=0, lt=120, description='Age of the patient')]
    gender : Annotated[Optional[Literal['male', 'female', 'others']], Field(default=None, description='Sex of the patient')]
    height : Annotated[Optional[float], Field(default=None, gt=0, description='Height of the patient in meters')]
    weight : Annotated[Optional[float], Field(default=None, gt=0, description='Weight of the patient in kg')]
        
        
@app.put('/edit/{patient_id}')
def update_patient_info(patient_id : str, patient_update : PatientUpdate):
    
    data = load_data()
    
    if patient_id not in data:
        raise HTTPException(status_code=400, detail='Patient not found')
    
    
    # save patient_id from data in existing_patient_info
    existing_patient_info = data[patient_id]  
    
    # make and object of patient_update and convert into dictionary and Only update the fields that were provided in the request
    updated_patient_info = patient_update.model_dump(exclude_unset=True)
    
    # from existing_patient_info the key you want to update provide the value using updated_patient_info
    for key, value in updated_patient_info.items():
        existing_patient_info[key] = value
    
    # recalculate the bmi and verdict without using Patient pydantic model
    if existing_patient_info.get('height') and existing_patient_info.get('weight'):
        height = existing_patient_info['height'] 
        weight = existing_patient_info['weight']
        
        bmi=round(weight/(height**2), 2)
        if bmi < 18.5:       
            verdict = 'Underweight'
        elif bmi < 24.5:
            verdict = 'Normal'
        elif bmi < 29.5:
            verdict = 'Risk to Overweight'
        elif bmi < 34.5:
            verdict = 'Overweight'
        else:
            verdict = 'Obese'
        
        # save updated bmi and verdict
        existing_patient_info['bmi'] = bmi
        existing_patient_info['verdict'] = verdict
        
    
    # add the updated patient_id into the existing patient info
    data[patient_id] = existing_patient_info
    
    # save the updated data into json file
    save_data(data)
    
    return JSONResponse(status_code=200, content={'message' : 'updated successfully'})



# ***********************************************************
# Delete operation

@app.delete('/delete/{patient_id}')
def delete_patient(patient_id : str):
    
    data = load_data()
    
    if patient_id not in data:
        raise HTTPException(status_code=404, detail='Patient not found')
    
    del data[patient_id]
    
    save_data(data)
    return JSONResponse(status_code=200, content={'message' : 'Patient deleted'})
    