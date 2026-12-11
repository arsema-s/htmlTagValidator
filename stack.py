from node import Node

class Stack:
    def __init__(self):
        self.top = None

    def is_empty(self):
        return self.top is None

    def push(self, name, line):
        new_item = Node(name, line)
        new_item.next = self.top
        self.top = new_item

    def peek(self):
        if self.is_empty():
            return None
        return self.top

    def pop(self):
        if self.is_empty():
            return None

        popped_item = self.top
        self.top = self.top.next
        popped_item.next = None
        return popped_item


# s = Stack()
# s.push("div", 1)
# print(s.top.name)
# s.push("p", 2)
# print(s.top.name)
# print(s.top.next.name)

#yipee keza do validator.py for tokenization REMINDERS FOR TOMORROW: LALEMERSAT MOKRALEW ALL THE TEST CASES; PROMPT AN LLM FOR THE TEST CASES WEY DEMO; REMOVE THE DEBUGGING PRINTS