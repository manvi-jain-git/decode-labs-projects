"""
Rule-Based Chatbot
==================
Responds to predefined user inputs using if-else logic.
Skills: Control flow, decision-making logic, basic AI concepts
"""

def get_response(user_input):
    """Return a response based on the user's input."""
    
    # Normalize input: lowercase and strip whitespace
    text = user_input.lower().strip()

    # ── Greetings ──────────────────────────────────────────────
    if text in ["hi", "hello", "hey", "howdy", "hiya", "sup"]:
        return "Hello! 👋 Great to meet you. How can I help you today?"

    elif "good morning" in text:
        return "Good morning! ☀️ Hope your day is off to a great start!"

    elif "good night" in text or "goodnight" in text:
        return "Good night! 🌙 Sweet dreams!"

    # ── How are you ────────────────────────────────────────────
    elif "how are you" in text or "how r u" in text or "how's it going" in text:
        return "I'm doing great, thanks for asking! 😊 I'm just a bot, but I love chatting."

    elif "what's up" in text or "whats up" in text:
        return "Not much, just here waiting to chat with you! 💬"

    # ── Bot identity ────────────────────────────────────────────
    elif "your name" in text or "who are you" in text:
        return "I'm RuBot 🤖 — your friendly rule-based chatbot!"

    elif "are you a bot" in text or "are you human" in text or "are you real" in text:
        return "I'm a bot! 🤖 Built with pure Python if-else logic. No AI magic here!"

    elif "who made you" in text or "who created you" in text or "who built you" in text:
        return "I was crafted with Python and a lot of if-else statements! 🐍"

    # ── Help ────────────────────────────────────────────────────
    elif text in ["help", "?", "commands", "what can you do"]:
        return (
            "Here's what I understand:\n"
            "  • Greetings       → hi, hello, good morning, good night\n"
            "  • About me        → who are you, your name, are you a bot\n"
            "  • Feelings        → how are you, what's up\n"
            "  • Small talk      → tell me a joke, fun fact, what time is it\n"
            "  • Math            → type  add 5 3  |  sub 10 4  |  mul 6 7  |  div 8 2\n"
            "  • Mood            → i'm happy, i'm sad, i'm bored\n"
            "  • Exit            → bye, quit, exit"
        )

    # ── Small talk ──────────────────────────────────────────────
    elif "joke" in text:
        return "Why don't scientists trust atoms? Because they make up everything! 😂"

    elif "fun fact" in text or "tell me something" in text:
        return "Fun fact: Honey never spoils. Archaeologists found 3000-year-old honey in Egyptian tombs! 🍯"

    elif "what time is it" in text or "current time" in text:
        from datetime import datetime
        now = datetime.now().strftime("%I:%M %p")
        return f"The current time is {now} ⏰"

    elif "what's today" in text or "today's date" in text or "what date" in text:
        from datetime import datetime
        today = datetime.now().strftime("%A, %B %d, %Y")
        return f"Today is {today} 📅"

    # ── Mood responses ──────────────────────────────────────────
    elif "i'm happy" in text or "i am happy" in text or "feeling great" in text:
        return "That's wonderful! 😄 Happiness is contagious — you've brightened my circuits!"

    elif "i'm sad" in text or "i am sad" in text or "feeling sad" in text:
        return "I'm sorry to hear that 😢 Remember: tough times don't last. You've got this! 💪"

    elif "i'm bored" in text or "i am bored" in text:
        return "Boredom? Try learning something new today! Ask me for a fun fact 🧠"

    elif "i'm angry" in text or "i am angry" in text or "i'm frustrated" in text:
        return "Take a deep breath. 🌬️ Everything will be okay. Want to talk about it?"

    # ── Simple Math ─────────────────────────────────────────────
    elif text.startswith("add "):
        return do_math(text, "add")

    elif text.startswith("sub "):
        return do_math(text, "sub")

    elif text.startswith("mul "):
        return do_math(text, "mul")

    elif text.startswith("div "):
        return do_math(text, "div")

    # ── Thank you ───────────────────────────────────────────────
    elif "thank" in text or "thanks" in text or "ty" in text:
        return "You're welcome! 😊 Always happy to help."

    # ── Compliments ─────────────────────────────────────────────
    elif "you're great" in text or "you are great" in text or "good bot" in text:
        return "Aww, thank you! You just made a bot blush 🤖❤️"

    # ── Farewell / Exit ─────────────────────────────────────────
    elif text in ["bye", "goodbye", "exit", "quit", "q", "see you", "later", "cya"]:
        return "EXIT"   # special signal to break the loop

    # ── Default / Unknown ───────────────────────────────────────
    else:
        return (
            "Hmm, I didn't quite get that 🤔\n"
            "Type 'help' to see what I can understand!"
        )


def do_math(text, operation):
    """Handle simple arithmetic commands like 'add 5 3'."""
    try:
        parts = text.split()          # e.g. ["add", "5", "3"]
        a = float(parts[1])
        b = float(parts[2])

        if operation == "add":
            result = a + b
            symbol = "+"
        elif operation == "sub":
            result = a - b
            symbol = "-"
        elif operation == "mul":
            result = a * b
            symbol = "×"
        elif operation == "div":
            if b == 0:
                return "❌ Can't divide by zero!"
            result = a / b
            symbol = "÷"

        # Show as int if result is a whole number
        result_str = int(result) if result == int(result) else result
        return f"🔢 {a} {symbol} {b} = {result_str}"

    except (IndexError, ValueError):
        return "❌ Usage: add 5 3  |  sub 10 4  |  mul 6 7  |  div 8 2"


def main():
    """Main loop — keeps the chatbot running until the user exits."""

    print("=" * 45)
    print("        🤖  Welcome to RuBot!  🤖")
    print("  A simple rule-based Python chatbot")
    print("  Type 'help' for commands | 'bye' to exit")
    print("=" * 45)
    print()

    while True:                                  # ← continuous loop
        try:
            user_input = input("You   : ").strip()
        except (EOFError, KeyboardInterrupt):    # handle Ctrl+C / Ctrl+D
            print("\nRuBot : Goodbye! 👋")
            break

        if not user_input:                       # ignore empty input
            print("RuBot : (Please type something!)\n")
            continue

        response = get_response(user_input)      # ← if-else decision tree

        if response == "EXIT":                   # user said bye / quit
            print("RuBot : Goodbye! It was great chatting 👋\n")
            break

        print(f"RuBot : {response}\n")


# ── Entry point ─────────────────────────────────────────────────
if __name__ == "__main__":
    main()