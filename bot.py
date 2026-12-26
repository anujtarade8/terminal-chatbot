import os
import subprocess

from google import genai
from google.genai import types


# ---------- Tools: the things the bot is able to do ----------

def list_files(folder: str = ".") -> str:
    """List the files and folders inside a folder."""
    try:
        return "\n".join(os.listdir(folder)) or "(empty)"
    except OSError as error:
        return f"Error: {error}"


def read_file(path: str) -> str:
    """Read a text file."""
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()[:5000]
    except (OSError, UnicodeDecodeError) as error:
        return f"Error: {error}"


def run_command(command: str) -> str:
    """Run a Windows PowerShell command and return its output."""
    print(f"\nThe bot wants to run:\n  {command}")
    if input("Allow? (y/n): ").strip().lower() != "y":
        return "The user refused to run this command."
    try:
        result = subprocess.run(
            ["powershell", "-NoProfile", "-Command", command],
            capture_output=True, text=True, errors="replace", timeout=60,
        )
    except subprocess.TimeoutExpired:
        return "The command took too long and was stopped."
    return (result.stdout + result.stderr)[:5000] or "Done (no output)."


def organise_downloads() -> str:
    """Sort the files in the Downloads folder into folders by type."""
    folder = os.path.join(os.path.expanduser("~"), "Downloads")
    types_map = {
        "Images": (".jpg", ".jpeg", ".png", ".gif", ".webp"),
        "Documents": (".pdf", ".docx", ".txt", ".pptx", ".xlsx"),
        "Videos": (".mp4", ".mkv", ".mov"),
        "Music": (".mp3", ".wav"),
        "Archives": (".zip", ".rar", ".7z"),
        "Installers": (".exe", ".msi"),
    }
    moves = []
    for name in os.listdir(folder):
        source = os.path.join(folder, name)
        if not os.path.isfile(source):
            continue
        extension = os.path.splitext(name)[1].lower()
        for category, extensions in types_map.items():
            if extension in extensions:
                target = os.path.join(folder, category, name)
                if not os.path.exists(target):  # never overwrite
                    moves.append((source, target, category))
    if not moves:
        return "Nothing to organise."

    print()
    for source, _, category in moves:
        print(f"  {os.path.basename(source)}  ->  {category}")
    if input(f"Move these {len(moves)} files? (y/n): ").strip().lower() != "y":
        return "The user cancelled. Nothing was moved."

    moved = 0
    for source, target, _ in moves:
        try:
            os.makedirs(os.path.dirname(target), exist_ok=True)
            os.rename(source, target)
            moved += 1
        except OSError as error:
            print(f"  Skipped {os.path.basename(source)}: {error}")
    return f"Moved {moved} of {len(moves)} files."


# ---------- The chat ----------

client = genai.Client()  # reads GEMINI_API_KEY from Windows

chat = client.chats.create(
    model="gemini-3.1-flash-lite",
    config=types.GenerateContentConfig(
        system_instruction=(
            "You are a helpful assistant in a Windows terminal. "
            "Answer any question directly and briefly. "
            "Use the tools only when the task needs this computer."
        ),
        tools=[list_files, read_file, run_command, organise_downloads],
    ),
)

print("Bot ready. Type 'exit' to quit.")
while True:
    text = input("\nYou: ").strip()
    if text.lower() == "exit":
        break
    if not text:
        continue
    try:
        print("Bot: ", end="", flush=True)
        for chunk in chat.send_message_stream(text):
            print(chunk.text or "", end="", flush=True)
        print()
    except Exception as error:
        print("Error:", error)

print("Goodbye!")
print("You can also run this script with the GEMINI_API_KEY environment variable set to your API key.")
print("Example: GEMINI_API_KEY=your_api_key python bot.py")
print("Or set the GEMINI_API_KEY in Windows environment variables.")