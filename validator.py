import sys
from stack import Stack
special_tags = ('br', 'hr', 'img', 'meta', 'link', 'input') #DONT FORGE TO LOOK UP MORE

def read_file(path):
    try:
        with open(path, encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        print(f"Error: File '{path}' not found.")
        return None
    except PermissionError:
        print(f"Error: Permission denied for file '{path}'.")
        return None
    except UnicodeDecodeError:
        print(f"Error: File '{path}' isn't valid UTF-8")
        return None
    except OSError as e:
        print(f"Error: {e}")
        return None

def find_tag_end(content, start_index):
    i = 0
    quote_open = None
    while start_index + i < len(content):
        ch = content[start_index + i]
        # print(i, repr(ch), quote_open)
        if quote_open is None:
            if ch in ['"', "'"]:
                quote_open = ch
            elif ch == '>':
                return start_index + i
        elif ch == quote_open:
            quote_open = None
        i += 1
    return -1

def find_comment_end(content, start):
    i = start + 4
    while i < len(content):
        if content[i:i + 3] == '-->':
            return i + 2
        i += 1
    return -1
    
def get_tag_name(content):
    tag_name = ''
    i = 1
    if i < len(content) and content[i] == '/':
        i += 1
    while i < len(content):
        ch = content[i]
        if ch.isspace() or ch in ('>', '/'):
            break
        tag_name += ch.lower()
        i += 1
    return tag_name

def is_valid_doctype(content):
    content_array = content.split()
    # print(content_array)
    return len(content_array) == 2 and content_array[0].lower() == '!doctype' and content_array[1].lower() == 'html'

def check_attributes(text):
    i = 0
    n = len(text)
    while True:
        while i < n and text[i].isspace():
            i += 1
        if i >= n:
            return True

        start = i
        while i < n and not text[i].isspace() and text[i] not in "=\"'/<>":
            i += 1
        if start == i:
            return False

        j = i
        while j < n and text[j].isspace():
            j += 1
        if j < n and text[j] == '=':
            j += 1
            while j < n and text[j].isspace():
                j += 1
            if j >= n or text[j] not in "\"'":
                return False
            close = text.find(text[j], j + 1)
            if close == -1:
                return False
            i = close + 1
            if i < n and not text[i].isspace():
                return False
        else:
            i = j

# def find_tag_starts(content):
#     i = 0
#     line = 1
#     while i < len(content):
#         if content[i] == '\n':
#             line += 1
#         elif content[i] == '<':
#             if i + 1 < len(content):
#                 if content[i:i + 4] == '<!--':
#                     end = find_comment_end(content, i)
#                     if end == -1:
#                         print(f"Line {line}: Unfinished comment")
#                     else:
#                         print(f"Line {line}: comment")
#                         line += content[i:end + 1].count('\n')
#                         i = end
#                 elif content[i + 1] == '!':
#                     end = find_tag_end(content, i)
#                     if end == -1:
#                         print(f"Line {line}: Unfinished doctype")
#                     else:
#                         if is_valid_doctype(content[i + 1:end]):
#                             print(f"Line {line}: doctype")
#                         else:
#                             print(f"Line {line}: Invalid doctype")
#                         line += content[i:end + 1].count('\n')
#                         i = end
#                 else:
#                     kind = "closing" if content[i + 1] == '/' else "opening"
#                     end = find_tag_end(content, i)
#                     if end == -1:
#                         print(f"Line {line}: Unfinished tag")
#                     else:
#                         tag_text = content[i:end + 1]
#                         print(f"Line {line}: {kind} {get_tag_name(tag_text)}")
#                         line += tag_text.count('\n')
#                         i = end
#             else:
#                 print(f"Line {line}: Unfinished tag")
#         i += 1

def tokenize(content):
    """Returns (tokens, error). Each token is (kind, name, line).
    kind is one of: doctype, comment, open, close, text.
    error is None, or a message like 'Line 4: Unfinished tag'."""
    tokens = []
    i = 0
    line = 1
    text_line = None

    while i < len(content):
        ch = content[i]

        if ch != '<':
            if ch == '\n':
                line += 1
            elif not ch.isspace() and text_line is None:
                text_line = line
            i += 1
            continue

        if text_line is not None:
            tokens.append(("text", "", text_line))
            text_line = None

        if i + 1 >= len(content):
            return tokens, f"Line {line}: Unfinished tag"

        if content.startswith('<!--', i):
            end = find_comment_end(content, i)
            if end == -1:
                return tokens, f"Line {line}: Unfinished comment"
            tokens.append(("comment", "", line))

        elif content[i + 1] == '!':
            end = find_tag_end(content, i)
            if end == -1:
                return tokens, f"Line {line}: Unfinished doctype"
            if not is_valid_doctype(content[i + 1:end]):
                return tokens, f"Line {line}: Invalid doctype"
            tokens.append(("doctype", "", line))

        else:
            end = find_tag_end(content, i)
            if end == -1:
                return tokens, f"Line {line}: Unfinished tag"
            tag_text = content[i:end + 1]
            is_closing = content[i + 1] == '/'
            name = get_tag_name(tag_text)
            if (name == "" or not name[0].isalpha() or not all(c.isalnum() or c in "-_:" for c in name)):
                return tokens, f"Line {line}: Bad tag"
            if is_closing:
                # rest = tag_text[2 + len(name):-1].strip()
                if tag_text[2 + len(name):-1].strip() != "":
                    return tokens, f"Line {line}: Bad closing tag </{name}>"
                tokens.append(("close", name, line))
            else:
                body = tag_text[1 + len(name):-1]
                self_closing = body.rstrip().endswith('/')
                if self_closing:
                    body = body.rstrip()[:-1]
                if not check_attributes(body):
                    return tokens, f"Line {line}: Bad attribute in <{name}>"
                kind = "self_closing" if self_closing else "open"
                tokens.append((kind, name, line))

        line += content[i:end + 1].count('\n')
        i = end + 1

    if text_line is not None:
        tokens.append(("text", "", text_line))
    return tokens, None

def validate(tokens, tokenizer_error):
    stack = Stack()
    seen_doctype = False
    doctype_line = 1
    root_seen = False
    expect = "head"

    for kind, name, line in tokens:
        if kind == "comment":
            continue

        if kind == "doctype":
            if seen_doctype:
                return f"Line {line}: Duplicate doctype"
            if root_seen:
                return f"Line {line}: Doctype must come before <html>"
            seen_doctype = True
            doctype_line = line
            continue

        if kind == "text":
            top = stack.peek()
            if top is None:
                return f"Line {line}: Text outside the <html> root"
            if top.name == "html" or top.name == "head":
                return f"Line {line}: Text is not allowed directly inside <{top.name}>"
            continue

        if kind == "open" or kind == "self_closing":
            if kind == "self_closing" and name not in special_tags:
                return f"Line {line}: <{name}/> needs a matching </{name}>"

            top = stack.peek()
            if top is None:
                if root_seen:
                    return f"Line {line}: Unexpected <{name}> after the root element closed"
                if not seen_doctype:
                    return f"Line {line}: Missing <!DOCTYPE html> before <{name}>"
                if name != "html":
                    return f"Line {line}: Expected <html>, found <{name}>"
                root_seen = True
            elif top.name == "html":
                if expect == "done":
                    return (f"Line {line}: <html> may only contain one <head> "
                            f"and one <body>, found <{name}>")
                if name != expect:
                    return f"Line {line}: Expected <{expect}>, found <{name}>"
            elif name in ("html", "head", "body"):
                return f"Line {line}: <{name}> is not allowed here"

            if name not in special_tags:
                stack.push(name, line)
            continue

        if kind == "close":
            if name in special_tags:
                return f"Line {line}: <{name}> is a void element and has no closing tag"
            top = stack.peek()
            if top is None:
                return f"Line {line}: Unexpected </{name}> with no matching open tag"
            if top.name != name:
                return f"Line {line}: Expected </{top.name}>, found </{name}>"
            if name == "html" and expect != "done":
                return f"Line {line}: <html> is missing <{expect}>"
            stack.pop()
            if name == "head":
                expect = "body"
            elif name == "body":
                expect = "done"

    if tokenizer_error is not None:
        return tokenizer_error
    top = stack.peek()
    if top is not None:
        return f"Line {top.line}: Unclosed <{top.name}>"
    if not seen_doctype:
        return "Line 1: Missing <!DOCTYPE html>"
    if not root_seen:
        return f"Line {doctype_line}: Missing <html> root"
    return None

# def find_comment_end(content, start):
#     i = start + 4
#     while i < len(content):
#         if content[i:i + 3] == '-->':
#             return i + 2
#         i += 1
#     return -1

def main():
    if len(sys.argv) != 2:
        print("Usage: python validator.py <filename.html>")
        return
    content = read_file(sys.argv[1])
    if content is None:
        return
    tokens, tokenizer_error = tokenize(content)
    error = validate(tokens, tokenizer_error)
    if error is None:
        print("valid HTML")
    else:
        print(error)



if __name__ == "__main__":
        main()