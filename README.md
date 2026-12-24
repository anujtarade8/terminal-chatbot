# Terminal Chatbot

A chatbot for the Windows terminal that answers questions and carries out tasks, built with Python and the Google Gemini API. Built with help from an AI assistant.

## Features
- Answers general questions and remembers the current conversation
- Lists folders and reads text files
- Runs PowerShell commands after asking for permission
- Organises the Downloads folder, with a preview first

## Setup
1. Install Python and get an API key from https://aistudio.google.com/apikey
2. In CMD, inside the project folder:

```bat
python -m venv venv
venv\Scripts\python -m pip install google-genai
setx GEMINI_API_KEY "your-key-here"
```

3. Open a new CMD window in the project folder and run:

```bat
venv\Scripts\python bot.py
```

## Safety
Read every command before typing `y`. Files the bot reads are sent to Google.
