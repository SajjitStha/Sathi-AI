from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from dotenv import dotenv_values
import os
import mtranslate as mt 

env_vars = dotenv_values(".env")

InputLanguage = env_vars.get("InputLanguage")

HtmlCode = '''<!DOCTYPE html>
<html lang="en">
<head>
    <title>Speech Recognition</title>
</head>
<body>
    <button id="start" onclick="startRecognition()">Start Recognition</button>
    <button id="end" onclick="stopRecognition()">Stop Recognition</button>
    <p id="output"></p>
    <script>
        const output = document.getElementById('output');
        let recognition;

        function startRecognition() {
            recognition = new webkitSpeechRecognition() || new SpeechRecognition();
            recognition.lang = '';
            recognition.continuous = true;

            recognition.onresult = function(event) {
                const transcript = event.results[event.results.length - 1][0].transcript;
                output.textContent += transcript;
            };

            recognition.onend = function() {
                recognition.start();
            };
            recognition.start();
        }

        function stopRecognition() {
            recognition.stop();
            output.innerHTML = "";
        }
    </script>
</body>
</html>'''

HtmlCode = str(HtmlCode).replace("recognition.lang = '';", f"recognition.lang = '{InputLanguage}';")

with open(r"Data\Voice.html", "w") as f:
    f.write(HtmlCode)

current_dir = os.getcwd()

Link = f"{current_dir}/Data/Voice.html"

# Configure Chrome options
chrome_options = Options()
user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/132.0.0.0 Safari/537.36 OPR/117.0.0.0" 
chrome_options.add_argument(f'user-agent={user_agent}')  
chrome_options.add_argument("--disable-gpu") 
chrome_options.add_argument("--use-fake-ui-for-media-stream")  
chrome_options.add_argument("--use-fake-device-for-media-stream")  
chrome_options.add_argument("--disable-software-rasterizer")  # Disable hardware acceleration
chrome_options.add_argument("--disable-notifications")  # Disable notifications

# Allow default permissions for media stream (camera, mic)
prefs = {
    "profile.default_content_setting_values.media_stream_camera": 1,  # Allow camera
    "profile.default_content_setting_values.media_stream_mic": 1,  # Allow microphone
}
chrome_options.add_experimental_option("prefs", prefs)

service = Service(ChromeDriverManager().install())
driver = webdriver.Chrome(service=service, options=chrome_options)


TempDirPath = rf"{current_dir}/Frontend/Files"

# Function to set assistant status
def SetAssistantStatus(Status):
    with open(rf'{TempDirPath}/Status.data', "w", encoding='utf-8') as file:
        file.write(Status)

# Function to modify query format
def QueryModifier(Query):
    new_query = Query.lower().strip()
    query_words = new_query.split()
    question_words = ["how", "what", "who", "where", "when", "why", "which", "whose", "whom", "can you", "what's", "where's", "how's", "can you"]

    if any(word + " " in new_query for word in question_words):
        if query_words[-1][-1] in ['.','?','!']:
            new_query = new_query[:-1] + "?"
        else:
            new_query += "?"
    else:  
        if query_words[-1][-1] in ['.','?','!']: 
            new_query = new_query[:-1] + "."
        else:
            new_query += "." 
    return new_query.capitalize()

# Function to translate text using mtranslate
def UniversalTranslator(Text):
    english_translation = mt.translate(Text, "en", "auto")
    return english_translation.capitalize()

# Function to perform speech recognition
def SpeechRecognition():
    driver.get("file:///" + Link)

    try:
        # Wait for the button to be available and start recognition
        WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.ID, "start"))).click()
    except Exception as e:
        print(f"Error: {e}")
        return ""

    while True:
        try:
            # Fetch the recognized text from the output
            Text = driver.find_element(By.ID, "output").text
            if Text:
                # Stop the recognition once the text is captured
                driver.find_element(By.ID, "end").click()

                # If the input language is English, return the query-modified text
                if InputLanguage.lower() == "en" or "en" in InputLanguage.lower():
                    return QueryModifier(Text)
                else:
                    SetAssistantStatus("Translating...")
                    # Translate the text if it's not in English
                    return QueryModifier(UniversalTranslator(Text))
        except Exception as e:
            pass

if __name__ =="__main__":
    while True:
        Text = SpeechRecognition()
        print(Text)
