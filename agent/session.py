from schemas.message import Message, Role


class ChatSession:

    def __init__(self):
        self.history: list[Message] = []


    def add_message(
        self,
        message: Message
    ):
        self.history.append(message)
