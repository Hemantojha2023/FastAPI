from fastapi import FastAPI

app=FastAPI()

# creating first end point as named forward slash /
@app.get('/')
def hello():
    return {'message' : 'Hello World!'}


# creating second end point as named /about
@app.get('/about')
def about():
    return {'message' : 'My name is Hemant Ojha. I am proficient in LangChain'}

'''
Remark:- When we create new endpoints and save the file the it automatically update the api because i used --reload to run the server uvicorn
so uvicorn reload automatically, we do not need restart manually.

1) If we want to get response from api we use .get before route @app and define the end point name in bracket ('/name'). Here in first api 
end point name is /.

2) If we want to sent request to api we use .post before route

3) To create the endpoint( or to define path or url) we use route @app  after than we define function for end point we can write any name

4) To run the file we use the command --->   uvicorn Demo_api.demo_app:app --reload

5) If we want to run by file use command --->   uvicorn demo_app:app --reload --app-dir Demo_api
'''