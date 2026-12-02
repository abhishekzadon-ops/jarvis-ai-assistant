import datetime
import time
import brain
import router
import voice
import ears
import memory_db
import wake

memory_db.init_db()

def build_system_prompt() -> dict:
    """Inject live date/time and permanent SQLite facts into Jarvis's prompt."""
    now = datetime.datetime.now().strftime("%A, %B %d, %Y at %I:%M %p")
    facts = memory_db.get_all_facts()
    facts_text = ", ".join(f"{k}: {v}" for k, v in facts.items()) or "none yet"
    return {
        "role": "system",
        "content": (
            "You are Jarvis, a concise personal AI assistant running on Windows 11. "
            f"Current local date and time: {now}. "
            f"Known facts about the user: {facts_text}. "
            "Use these facts directly when asked. Keep replies to 1-2 short sentences."
        ),
    }

history = []

print("Jarvis v1.1 (Hands-Free Wake Word + Hybrid Agent) is online.")
mode_choice = input("Choose mode — [1] Hands-Free ('Hey Jarvis') or [2] Type/Enter: ").strip()
hands_free = (mode_choice == "1")

if hands_free:
    voice.speak("Hands-free mode active. Say Hey Jarvis anytime.")

while True:
    t0 = time.perf_counter()
    if hands_free:
        wake.wait_for_wake_word(debug=False)
        t0 = time.perf_counter()  # Start timer right after wake beep
        user_input = ears.listen(seconds=4)
        print(f"You (voice): {user_input}")
    else:
        typed = input("\n[ENTER to speak, or type]: ").strip()
        if typed == "":
            user_input = ears.listen(seconds=4)
            print(f"You (voice): {user_input}")
        else:
            user_input = typed
    t_ears = time.perf_counter() - t0

    if not user_input:
        continue
    if any(word in user_input.lower() for word in ("exit", "quit", "shut down")):
        print("Jarvis: Shutting down. Goodbye!")
        voice.speak("Shutting down. Goodbye!")
        break

    memory_db.log_message("user", user_input)

    t1 = time.perf_counter()
    fast_reply = router.try_fast_command(user_input)
    if fast_reply is not None:
        print("  [Layer 1: Fast Router]")
        reply = fast_reply
    else:
        history.append({"role": "user", "content": user_input})
        reply, mode = brain.think([build_system_prompt()] + history[-6:])
        print(f"  [Layer 2: {mode}]")
        history.append({"role": "assistant", "content": reply})
    t_brain = time.perf_counter() - t1

    memory_db.log_message("assistant", reply)
    print(f"Jarvis: {reply}")

    t2 = time.perf_counter()
    voice.speak(reply)
    t_voice = time.perf_counter() - t2

    print(f"  [Timing -> Ears: {t_ears:.1f}s | Brain: {t_brain:.1f}s | Voice: {t_voice:.1f}s]")