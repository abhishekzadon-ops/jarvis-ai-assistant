def handle(text: str):
    """Example plugin: responds to 'good morning' or 'good night'."""
    t = text.lower()
    if "good morning" in t:
        return "Good morning Abhishek! Systems are ready for the day."
    if "good night" in t:
        return "Good night Abhishek! Remember to rest well."
    return None