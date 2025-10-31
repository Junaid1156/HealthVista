import google.generativeai as genai

genai.configure(api_key="AIzaSyBNjk5S45Cr4bOcV-PDN3p66TimVD0ospU")

model = genai.GenerativeModel("gemini-2.5-flash")
response = model.generate_content("Write a 2-line poem about AI.")
print(response.text)
