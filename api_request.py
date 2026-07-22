from langchain_community.chat_models import ChatPerplexity
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Initialize Perplexity AI model
chat = ChatPerplexity(
    temperature=0,
    pplx_api_key=os.getenv("PPLX_API_KEY"),
    model="sonar-pro"
)

# Define prompt template correctly
prompt = ChatPromptTemplate.from_template("Does ZD Recorder implement role-based access control?")

# Create chain
chain = prompt | chat | StrOutputParser()

# Invoke the chain
response = chain.invoke({})

# Print response
print(response)
