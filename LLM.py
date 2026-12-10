import os
import json
# to access environment variable
from dotenv import load_dotenv #to load variables in .env file
from google import genai #to access tools to communicate with gemini
load_dotenv() #to load the api key
#to connect gemini api key 
client=genai.Client( api_key=os.getenv("GEMINI_API_KEY"))
#to choose the model 
model="gemini-3.5-flash-lite"
#define a function to send a prompt
def ask_ai(prompt):
    response=client.models.generate_content(model=model,contents=prompt)
    return response.text
#to create json response function
def ask_ai_json(prompt):
    response=client.models.generate_content(model=model,contents=prompt,config={"response_mime_type":"application/json"})
    return json.loads(response.text)