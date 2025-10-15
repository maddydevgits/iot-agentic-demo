import os
import requests
import pickle
import numpy as np
from sklearn.neighbors import KNeighborsClassifier

from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_openai import ChatOpenAI
from langchain.tools import tool
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder


# -------------------------------
# STEP 1: Train KNN Model
# -------------------------------

def train_knn_model():
    # Example sensor dataset: [Temperature, GasLevel], Label: 0 = Safe, 1 = Danger
    X = np.array([[28, 400], [36, 800], [40, 1000], [25, 300], [30, 450]])
    y = np.array([0, 1, 1, 0, 0])

    knn = KNeighborsClassifier(n_neighbors=3)
    knn.fit(X, y)

    with open("knn_model.pkl", "wb") as f:
        pickle.dump(knn, f)

# Train model once (or comment out if already trained)
train_knn_model()

# -------------------------------
# STEP 2: Define LangChain Tools
# -------------------------------

# Load trained KNN model
with open("knn_model.pkl", "rb") as f:
    knn_model = pickle.load(f)

@tool
def predict_safety(data: str) -> str:
    """
    Predicts safety using temperature and gas level.
    Input format: "temp,gas" (e.g., "35,900")
    Returns 'Safe' or 'Danger'.
    """
    # Clean the input string by removing quotes and extra whitespace
    clean_data = data.strip().strip("'\"")
    temp, gas = map(float, clean_data.split(","))
    pred = knn_model.predict([[temp, gas]])[0]
    return "Safe" if pred == 0 else "Danger"

@tool
def send_alert(message: str) -> str:
    """
    Dummy alert tool. In real-world use, this could be SMS, Email, Telegram, etc.
    """
    print("⚠️ ALERT SENT:", message)
    return f"ALERT SENT: {message}"

# -------------------------------
# STEP 3: Create LangChain Agent
# -------------------------------

os.environ["OPENAI_API_KEY"] = ""  # Replace with your key
llm = ChatOpenAI(model="gpt-4")  # Or use "gpt-3.5-turbo" if needed

tools = [predict_safety, send_alert]

# Create prompt template
prompt = ChatPromptTemplate.from_messages([
    ("system", """You are a helpful AI assistant that can predict safety conditions and send alerts.
    
You have access to tools to:
1. Predict safety based on temperature and gas levels
2. Send alerts when dangerous conditions are detected

Always use the predict_safety tool first to assess the situation, then send an alert if needed."""),
    ("human", "{input}"),
    MessagesPlaceholder(variable_name="agent_scratchpad"),
])

agent = create_tool_calling_agent(llm=llm, tools=tools, prompt=prompt)
agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)


# -------------------------------
# STEP 4: Fetch Live Sensor Data
# -------------------------------

def fetch_sensor_data():
    url = "https://api.thingspeak.com/channels/YOUR_CHANNEL_ID/feeds.json?results=1"  # Replace
    try:
        res = requests.get(url).json()
        feed = res['feeds'][0]
        temp = float(feed['field1'])
        gas = int(feed['field2'])
        return temp, gas
    except:
        return 36.5, 950  # fallback demo values

# -------------------------------
# STEP 5: Run Agent
# -------------------------------

def run_agent_on_sensor_data():
    temp, gas = fetch_sensor_data()
    input_str = f"{temp},{gas}"

    prompt = f"""
    Use the predict_safety tool to assess room safety using this input: '{input_str}'.
    If the prediction is 'Danger', use the send_alert tool to notify.
    Also explain why this action was needed based on the values:
    Temperature = {temp}°C and Gas Level = {gas}.
    """

    result = agent_executor.invoke({"input": prompt})
    print("\n🤖 AGENT OUTPUT:\n", result)

if __name__ == "__main__":
    run_agent_on_sensor_data()