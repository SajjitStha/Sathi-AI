import asyncio
from random import randint
from PIL import Image
import requests
from dotenv import get_key
import os
from time import sleep
import pyttsx3  # Import pyttsx3 for text-to-speech

# Initialize pyttsx3 engine for speech
engine = pyttsx3.init()

# Function to make Jarvis speak
def speak(text):
    engine.say(text)
    engine.runAndWait()

def open_images(prompt):
    folder_path = r"Data"
    prompt = prompt.replace(" ", "_")

    Files = [f"{prompt}{i}.png" for i in range(1, 5)]  # Changed file extension to .png

    for png_file in Files:
        image_path = os.path.join(folder_path, png_file)
        
        # Check if image file exists and is not empty
        if os.path.exists(image_path) and os.path.getsize(image_path) > 0:
            try:
                img = Image.open(image_path)
                print(f"Opening image: {image_path}")
                img.show()
                sleep(1)
            except IOError:
                print(f"Unable to open {image_path}")
        else:
            print(f"Image file {image_path} does not exist or is empty.")

# Use correct API URL for stable-diffusion
API_URL = "https://api-inference.huggingface.co/models/stabilityai/stable-diffusion-3.5-large"
headers = {"Authorization": f"Bearer {get_key('.env', 'HuggingFaceAPIKey')}"}

async def query(payload):
    try:
        response = await asyncio.to_thread(requests.post, API_URL, headers=headers, json=payload)
        
        # Check if the response is actually an image, not an HTML page
        if response.headers["Content-Type"].startswith("image"):
            print(f"API request successful. Content-Type: {response.headers['Content-Type']}")
            return response.content
        else:
            print(f"Received non-image response: {response.text[:200]}")
            return None
    except Exception as e:
        print(f"Error during API request: {e}")
        return None

async def generate_images(prompt: str):
    tasks = []

    for _ in range(4):
        payload = {
            "inputs": f"{prompt}, quality=4K, sharpness-maximum, Ultra High details, high resolution, seed={randint(0, 1000000)}",
        }
        task = asyncio.create_task(query(payload))
        tasks.append(task)

    image_bytes_list = await asyncio.gather(*tasks)

    for i, image_bytes in enumerate(image_bytes_list):
        if image_bytes:  # Ensure the image_bytes is not None
            with open(fr"Data\{prompt.replace(' ', '_')}{i + 1}.png", "wb") as f:
                f.write(image_bytes)
                print(f"Saved image: {prompt.replace(' ', '_')}{i + 1}.png")
        else:
            print(f"Failed to generate image {i + 1} for prompt: {prompt}")

def GenerateImages(prompt: str):
    # Notify user that image generation is starting
    speak("Please wait, generating image...")

    asyncio.run(generate_images(prompt))
    open_images(prompt)

    # Notify user that image generation is complete
    speak("Here is the image you asked for.")

while True:
    try:
        # Open and read the data from ImageGeneration.data
        with open(r"Frontend\Files\ImageGeneration.data", "r") as f:
            Data: str = f.read()

        # Log the data for debugging purposes
        print(f"Read data from ImageGeneration.data: {Data.strip()}")

        # Split the data into prompt and status
        Prompt, Status = Data.split(",")

        # Check if the status is 'True' to start image generation
        if Status == "True":
            print("Generating Images ...")
            ImageStatus = GenerateImages(prompt=Prompt)

            # Update the ImageGeneration.data file to indicate image generation is complete
            with open(r"Frontend\Files\ImageGeneration.data", "w") as f:
                f.write("False,False")
                print("Updated ImageGeneration.data: False,False")
                break  # Exit the loop after generating the images
        else:
            print("Waiting for status to be 'True'...")
            sleep(1)  # Wait before checking again

    except Exception as e:
        # Print any error that occurs and wait before retrying
        print(f"Error: {e}")
        sleep(1)
