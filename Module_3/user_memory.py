import re


class UserMemory:
    def __init__(self, max_items=20):
        self.memory = []
        self.max_items = max_items

    @staticmethod
    def _clean_answer(answer):
        """Removes nested memory notes and verbose prefixes so stored facts stay crisp."""
        text = str(answer).strip()
        # Strip any appended "(Keeping in mind earlier note on ...)" suffix
        text = re.sub(r"\s*\(Keeping in mind earlier note on .*$", "", text)
        # Keep the core response after "->" if a formatted transcript string was passed
        if "->" in text:
            text = text.split("->", 1)[1].strip()
        return text

    def set_memory(self, question, answer):
        clean_ans = self._clean_answer(answer)
        # Update in place if the exact same question is asked again
        for idx, (q, _) in enumerate(self.memory):
            if q == question:
                self.memory[idx] = (question, clean_ans)
                return
        self.memory.append((question, clean_ans))
        if len(self.memory) > self.max_items:
            self.memory.pop(0)

    def get_memory(self):
        return self.memory

    def recall_relevant(self, current_question):
        """Finds the past (question, answer) with highest keyword overlap, or the latest."""
        if not self.memory:
            return None

        stop_words = {"what", "how", "would", "that", "about", "with", "your", "this", "for", "the", "you"}
        query_tokens = {
            w for w in re.findall(r"[a-zA-Z]+", current_question.lower())
            if len(w) > 2 and w not in stop_words
        }

        best_item = self.memory[-1]
        best_score = 0
        for q, a in self.memory:
            item_tokens = set(re.findall(r"[a-zA-Z]+", f"{q} {a}".lower()))
            overlap = len(query_tokens & item_tokens)
            if overlap > best_score:
                best_score = overlap
                best_item = (q, a)

        return best_item

    def summarize_session(self):
        """Returns a quick overview of turns and recurring user concerns."""
        combined = " ".join(f"{q} {a}".lower() for q, a in self.memory)
        themes = []
        if any(k in combined for k in ("fee", "price", "budget", "cost", "discount")):
            themes.append("pricing_&_fees")
        if any(k in combined for k in ("fast", "speed", "delivery", "slow", "checkout")):
            themes.append("speed_&_convenience")
        if any(k in combined for k in ("fair", "trust", "transparent", "safe")):
            themes.append("fairness_&_trust")

        return {
            "total_turns": len(self.memory),
            "detected_themes": themes or ["general_feedback"],
        }

    def delete_memory(self, question):
        self.memory = [item for item in self.memory if item[0] != question]

    def clear_memory(self):
        self.memory.clear()


if __name__ == "__main__":
    user_memory = UserMemory()
    user_memory.set_memory(
        "What is your required category?", "I am looking for electronics."
    )
    user_memory.set_memory(
        "What is your shopping budget?", "My budget is $500."
    )
    user_memory.set_memory(
        "What is your preferred payment method?", "I prefer UPI or cards."
    )
    user_memory.set_memory(
        "What is your preferred delivery option?", "I prefer home delivery."
    )
    print("Stored memory:", user_memory.get_memory())
    print("Relevant to 'cost':", user_memory.recall_relevant("How much does delivery cost?"))
    print("Session summary:", user_memory.summarize_session())