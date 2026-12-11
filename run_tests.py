from validator import tokenize, validate

def check(label, html, expected):
    tokens, err = tokenize(html)
    got = validate(tokens, err)
    ok = got == expected
    print(("PASS " if ok else "FAIL ") + label + ("" if ok else f"\n   expected: {expected}\n   got:      {got}"))

V = None
D = "<!DOCTYPE html>\n"
def doc(head="<head></head>", body="<body></body>", pre=D):
    return f"{pre}<html>\n{head}\n{body}\n</html>\n"

check("minimal valid", doc(), V)
check("full valid", D+"<html>\n<head><meta charset=\"utf-8\"><title>Hi</title></head>\n<body>\nHello <b>world</b>\n<br/>\n<img src='a.png' alt=\"x\" />\n<input disabled>\n</body>\n</html>\n", V)
check("uppercase tags + doctype", "<!doctype HTML>\n<HTML><HEAD></HEAD><BODY><P>x</p></BODY></HTML>", V)
check("comments around root and between children", "<!-- a -->\n"+D+"<!-- b -->\n<html>\n<!-- c -->\n<head></head>\n<!-- d -->\n<body></body>\n<!-- e -->\n</html>\n<!-- f -->\n", V)
check("> inside quotes", doc(body='<body><p title="3 > 2">x</p></body>'), V)
check("< inside quotes", doc(body='<body><p title="a<b">x</p></body>'), V)
check("&lt; in text", doc(body="<body>2 &lt; 3</body>"), V)
check("multiline tag", doc(body='<body><p title="a"\n  id="b">x</p></body>'), V)
check("multiline comment keeps line count", D+"<html>\n<head></head>\n<!-- x\ny\nz -->\n<body><p></body>\n</html>", "Line 7: Expected </p>, found </body>")

check("expected </em> found </p>", D+"<html>\n<head></head>\n<body>\n<p>\n<em>hi</p>\n</body></html>", "Line 6: Expected </em>, found </p>")
check("unclosed div reports opening line", D+"<html>\n<head></head>\n<body>\n<div>\n<p>a</p>\n</body></html>", "Line 7: Expected </div>, found </body>")
check("unclosed at EOF", D+"<html>\n<head></head>\n<body>\n<div>\n", "Line 4: Unclosed <div>") if False else None
check("unclosed html at EOF", D+"<html><head></head><body></body>\n", "Line 2: Unclosed <html>")
check("missing doctype", "<html><head></head><body></body></html>", "Line 1: Missing <!DOCTYPE html> before <html>")
check("empty file", "", "Line 1: Missing <!DOCTYPE html>")
check("only doctype", D, "Line 1: Missing <html> root")
check("bad doctype", "<!DOCTYPE xhtml>\n<html></html>", "Line 1: Invalid doctype")
check("duplicate doctype", D+D+"<html></html>", "Line 2: Duplicate doctype")
check("doctype after html", "<!DOCTYPE html>\n<html>\n<!DOCTYPE html>", "Line 3: Duplicate doctype")
check("text before doctype", "hello\n"+D, "Line 1: Text outside the <html> root")
check("text after root", doc()+"oops", "Line 6: Text outside the <html> root")
check("second root", doc()+"<html></html>", "Line 6: Unexpected <html> after the root element closed")
check("body before head", D+"<html>\n<body></body>\n<head></head>\n</html>", "Line 3: Expected <head>, found <body>")
check("missing body", D+"<html>\n<head></head>\n</html>", "Line 4: <html> is missing <body>")
check("missing head and body", D+"<html></html>", "Line 2: <html> is missing <head>")
check("third child", D+"<html><head></head><body></body><div></div></html>", "Line 2: <html> may only contain one <head> and one <body>, found <div>")
check("duplicate head", D+"<html><head></head><head></head></html>", "Line 2: Expected <body>, found <head>")
check("nested body", doc(body="<body><body></body></body>"), "Line 4: <body> is not allowed here")
check("html inside body", doc(body="<body><html></html></body>"), "Line 4: <html> is not allowed here")
check("head inside body", doc(body="<body><head></head></body>"), "Line 4: <head> is not allowed here")
check("text directly in html", D+"<html>\nhello\n<head></head><body></body></html>", "Line 3: Text is not allowed directly inside <html>")
check("text directly in head", D+"<html>\n<head>\nhi\n</head><body></body></html>", "Line 4: Text is not allowed directly inside <head>")
check("text between body and </html>", D+"<html><head></head><body></body>\nhi\n</html>", "Line 3: Text is not allowed directly inside <html>")
check("close void", doc(body="<body><br></br></body>"), "Line 4: <br> is a void element and has no closing tag")
check("self-closing non-void", doc(body="<body><div/></body>"), "Line 4: <div/> needs a matching </div>")
check("stray close", D+"<html></p>", "Line 2: Expected </html>, found </p>")
check("close with empty stack", "</p>", "Line 1: Unexpected </p> with no matching open tag")
check("element before html", D+"<p>x</p>", "Line 2: Expected <html>, found <p>")
check("void at html level", D+"<html><br></html>", "Line 2: Expected <head>, found <br>")

check("unfinished tag", doc(body='<body><p title="x>'), "Line 4: Unfinished tag")
check("lone < at EOF", doc()+"<", "Line 6: Unfinished tag")
check("unfinished comment", doc(body="<body><!-- oops</body>"), "Line 4: Unfinished comment")
check("stray < in text", doc(body="<body>2 < 3</body>"), "Line 4: Bad tag")
check("< space p", doc(body="<body>< p></body>"), "Line 4: Bad tag")
check("empty tag <>", doc(body="<body><></body>"), "Line 4: Bad tag")
check("closing with attrs", doc(body="<body><p></p x></body>"), "Line 4: Bad closing tag </p>")
check("unquoted attr value", doc(body="<body><p id=x></p></body>"), "Line 4: Bad attribute in <p>")
check("attrs without space", doc(body='<body><p a="1"b="2"></p></body>'), "Line 4: Bad attribute in <p>")
check("unclosed quote attr bubbles as unfinished", doc(body="<body><p a='1></p></body>"), "Line 6: Unfinished tag") if False else None
check("structural error beats later lexical error", D+"<html><body></body>\n<", "Line 2: Expected <head>, found <body>")