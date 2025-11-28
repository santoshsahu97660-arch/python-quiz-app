import streamlit as st
import time
import random
import pandas as pd
from io import BytesIO
from datetime import datetime
import smtplib
from email.mime.text import MIMEText

import gspread
from oauth2client.service_account import ServiceAccountCredentials

# PDF (optional)
try:
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import letter
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False

# --------------------------------------------------
# PAGE CONFIG + BASIC THEME
# --------------------------------------------------
st.set_page_config(
    page_title="Python MCQ Quiz",
    page_icon="🧠",
    layout="centered"
)

CUSTOM_CSS = """
<style>
    .main { background-color: #0f172a; color: #e5e7eb; }
    .block-container { padding-top: 1rem; padding-bottom: 1rem; }
    h1, h2, h3 { color: #38bdf8 !important; }
    .question-card { background: #020617; padding: 1rem 1.2rem; border-radius: 0.8rem; border: 1px solid #1e293b; }
    .summary-card { background: #020617; padding: 1rem 1.2rem; border-radius: 0.8rem; border: 1px solid #1f2937; }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# --------------------------------------------------
# GOOGLE SHEET SAVE
# --------------------------------------------------
def save_to_google_sheet(name, number, score, total_questions, correct, wrong, not_attempted):
    try:
        scope = ["https://www.googleapis.com/auth/spreadsheets",
                 "https://www.googleapis.com/auth/drive"]
        creds = ServiceAccountCredentials.from_json_keyfile_dict(
            st.secrets["google_credentials"], scope
        )
        client = gspread.authorize(creds)
        sheet = client.open("Quiz_Results").sheet1
        sheet.append_row([
            name, number, score, total_questions, correct, wrong,
            not_attempted, datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ])
        st.success("☁ Result uploaded to Google Sheet.")
    except Exception as e:
        st.warning(f"Google Sheet upload failed: {e}")

# --------------------------------------------------
# EMAIL SEND
# --------------------------------------------------
def send_email_result(to_email, name, score, total, correct, wrong, not_attempted):
    try:
        user = st.secrets["email"]["user"]
        password = st.secrets["email"]["password"]
    except:
        st.warning("Email not configured properly.")
        return

    body = f"""Hello {name},

Your quiz result:

Score: {score} / {total}
Correct: {correct}
Wrong: {wrong}
Not Attempted: {not_attempted}

Regards,
Python Quiz App
"""
    msg = MIMEText(body)
    msg["Subject"] = "Your Python Quiz Result"
    msg["From"] = user
    msg["To"] = to_email

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(user, password)
            server.sendmail(user, [to_email], msg.as_string())
        st.success("📧 Result sent via email.")
    except Exception as e:
        st.warning(f"Failed to send email: {e}")

# --------------------------------------------------
# FULL 83 QUESTIONS
# --------------------------------------------------
quiz_data = [
    # 1–10
    {"question": "Which function converts integer to decimal?", "options": ["float()", "Decimal()", "int()", "toDecimal()"], "answer": "Decimal()", "explanation": "Decimal() from decimal module converts integers to high-precision decimals."},
    {"question": "Reverse a string in Python?", "options": ["str[::-1]", "reverse()", "flip()", "reversed(str)"], "answer": "str[::-1]", "explanation": "String slicing [::-1] is the common shorthand for reversing."},
    {"question": "How many vowels are there in 'programming'?", "options": ["2", "3", "4", "5"], "answer": "3", "explanation": "Vowels are o, a, i → 3 vowels."},
    {"question": "Lambda function refers to?", "options": ["Named function", "Anonymous function", "Class method", "Module"], "answer": "Anonymous function", "explanation": "lambda creates small anonymous functions without a name."},
    {"question": "Which function finds largest number in a list?", "options": ["largest()", "max()", "top()", "maximum()"], "answer": "max()", "explanation": "Built-in max() returns highest value from an iterable."},
    {"question": "What is the output of print(type(10))?", "options": ["<class 'str'>", "<class 'float'>", "<class 'int'>", "<class 'complex'>"], "answer": "<class 'int'>", "explanation": "10 is an integer literal so its type is int."},
    {"question": "Which of the following is NOT a keyword in Python?", "options": ["pass", "eval", "raise", "assert"], "answer": "eval", "explanation": "eval is a built-in function, not a keyword."},
    {"question": "Which operator is used for exponentiation in Python?", "options": ["^", "**", "//", "exp()"], "answer": "**", "explanation": "Python uses ** for power, e.g., 2**3 = 8."},
    {"question": "Which of the following is immutable?", "options": ["List", "Dictionary", "String", "Set"], "answer": "String", "explanation": "Strings in Python cannot be changed in place."},
    {"question": "What is the correct file extension for Python files?", "options": [".py", ".pt", ".python", ".p"], "answer": ".py", "explanation": "Python source files normally end with .py."},

    # 11–20
    {"question": "Which keyword is used to define a function in Python?", "options": ["function", "def", "fun", "define"], "answer": "def", "explanation": "Functions are defined using the def keyword."},
    {"question": "Which method removes whitespace from both ends of a string?", "options": ["strip()", "trim()", "remove()", "cut()"], "answer": "strip()", "explanation": "strip() removes leading and trailing whitespace."},
    {"question": "Which function returns the ASCII value of a character?", "options": ["ord()", "ascii()", "char()", "chr()"], "answer": "ord()", "explanation": "ord('A') returns 65."},
    {"question": "Which of the following is a valid variable name?", "options": ["1var", "var_name", "var-name", "var name"], "answer": "var_name", "explanation": "Names cannot start with a digit or contain spaces / hyphens."},
    {"question": "Which statement is used to handle exceptions in Python?", "options": ["try-except", "throw-catch", "handle-error", "exception-block"], "answer": "try-except", "explanation": "Python uses try … except blocks for error handling."},
    {"question": "Which keyword is used to terminate a loop immediately?", "options": ["halt", "stop", "break", "end"], "answer": "break", "explanation": "break exits the nearest loop."},
    {"question": "What is the output of 10 // 3?", "options": ["3.33", "3", "4", "3.0"], "answer": "3", "explanation": "// performs integer (floor) division."},
    {"question": "Which of the following is NOT a core data type in Python?", "options": ["List", "Tuple", "Class", "Dictionary"], "answer": "Class", "explanation": "Class is user-defined, not a built-in core type."},
    {"question": "Which function converts a string into a list of characters?", "options": ["str()", "list()", "tuple()", "split()"], "answer": "list()", "explanation": "list('abc') → ['a','b','c']."},
    {"question": "Which method inserts an item at a specific index in a list?", "options": ["insert()", "append()", "push()", "add()"], "answer": "insert()", "explanation": "insert(index, value) adds at given position."},

    # 21–30
    {"question": "What is the default return value of a lambda function?", "options": ["None", "0", "False", "Depends on expression"], "answer": "Depends on expression", "explanation": "Lambda returns whatever the expression evaluates to."},
    {"question": "What does len([1,2,3,4]) return?", "options": ["4", "3", "Error", "None"], "answer": "4", "explanation": "There are 4 elements in the list."},
    {"question": "What is the correct syntax for an if statement?", "options": ["if():", "if condition", "if condition:", "if condition then:"], "answer": "if condition:", "explanation": "Python requires a colon and an indented block."},
    {"question": "Which converts a string '5' to integer 5?", "options": ["str()", "int()", "float()", "parse()"], "answer": "int()", "explanation": "int('5') returns 5."},
    {"question": "Which module provides mathematical functions like sqrt()?", "options": ["random", "math", "os", "time"], "answer": "math", "explanation": "The math module has many math utilities."},
    {"question": "Which statement skips only the current loop iteration?", "options": ["break", "continue", "stop", "exit"], "answer": "continue", "explanation": "continue jumps to the next iteration of the loop."},
    {"question": "What is the result of print(2 ** 3 ** 2)?", "options": ["512", "64", "16", "256"], "answer": "512", "explanation": "Exponentiation is right-associative: 2 ** (3**2) = 2**9 = 512."},
    {"question": "Which of the following is NOT a built-in data type?", "options": ["int", "list", "tree", "tuple"], "answer": "tree", "explanation": "tree is not a standard built-in type."},
    {"question": "Which list method adds an element at a specific position?", "options": ["append()", "insert()", "push()", "put()"], "answer": "insert()", "explanation": "append() adds at end; insert() at a position."},
    {"question": "Which operator is used to find the remainder?", "options": ["/", "//", "%", "**"], "answer": "%", "explanation": "The modulus operator % gives the remainder."},

    # 31–40
    {"question": "Given x = 'Python', what is x[2]?", "options": ["y", "t", "h", "o"], "answer": "t", "explanation": "Indexing starts at 0 → P(0), y(1), t(2)."},
    {"question": "Which name CANNOT be used as a variable?", "options": ["name", "_value", "for", "age2"], "answer": "for", "explanation": "for is a reserved keyword."},
    {"question": "Which function is used to read input from the user?", "options": ["scan()", "cin()", "input()", "readline()"], "answer": "input()", "explanation": "input() reads a line from standard input."},
    {"question": "What is the correct syntax to define a function myfunc()", "options": ["function myfunc():", "define myfunc():", "def myfunc():", "func myfunc():"], "answer": "def myfunc():", "explanation": "def keyword is used for functions."},
    {"question": "If a function has no return statement, what does it return?", "options": ["0", "False", "None", "Error"], "answer": "None", "explanation": "Every Python function returns None by default if no return."},
    {"question": "What is the output of 'Python' * 2?", "options": ["PythonPython", "Python*2", "Error", "Python Python"], "answer": "PythonPython", "explanation": "String repetition operator * repeats the string."},
    {"question": "Which statement is TRUE about lists?", "options": ["Lists are immutable", "Lists can store different data types", "Lists are unordered", "Lists cannot be changed"], "answer": "Lists can store different data types", "explanation": "Lists are mutable and can hold mixed types."},
    {"question": "Correct syntax of a while loop?", "options": ["while x > 0:", "while(x>0)", "while x > 0", "loop while x > 0:"], "answer": "while x > 0:", "explanation": "Requires colon and indented block."},
    {"question": "Which method removes and returns the last list element?", "options": ["remove()", "pop()", "discard()", "delete()"], "answer": "pop()", "explanation": "pop() by default pops the last item."},
    {"question": "What is the output of print(10 > 5 and 3 < 1)?", "options": ["True", "False", "Error", "None"], "answer": "False", "explanation": "True and False evaluates to False."},

    # 41–50
    {"question": "Which module is used to generate random numbers?", "options": ["math", "system", "random", "numbers"], "answer": "random", "explanation": "The random module provides random functions."},
    {"question": "Which of the following is a tuple?", "options": ["[1,2,3]", "(1,2,3)", "{1,2,3}", "{'a':1}"], "answer": "(1,2,3)", "explanation": "Tuples are written with parentheses."},
    {"question": "What is the type of [1, 2, 3]?", "options": ["tuple", "set", "dict", "list"], "answer": "list", "explanation": "Square brackets create lists."},
    {"question": "What is the purpose of the pass statement?", "options": ["Terminates loop", "Does nothing (placeholder)", "Raises error", "Skips iteration"], "answer": "Does nothing (placeholder)", "explanation": "pass is used where a statement is syntactically required but no action is needed."},
    {"question": "Which keyword is used to define a class?", "options": ["def", "method", "class", "object"], "answer": "class", "explanation": "class keyword starts a class definition."},
    {"question": "What is the result of 4 // 3?", "options": ["1", "1.33", "2", "Error"], "answer": "1", "explanation": "Floor division truncates the decimal part."},
    {"question": "Which symbol is used for single-line comments?", "options": ["<!-- -->", "//", "#", "**"], "answer": "#", "explanation": "Lines starting with # are comments."},
    {"question": "Which data structure stores key–value pairs?", "options": ["List", "Tuple", "Dictionary", "Set"], "answer": "Dictionary", "explanation": "Dictionaries map keys to values."},
    {"question": "How do you open 'file.txt' in read mode?", "options": ["open('file.txt', 'r')", "file.open('r')", "read('file.txt')", "open('file.txt')"], "answer": "open('file.txt', 'r')", "explanation": "Mode 'r' is for reading."},
    {"question": "What does len({'a':1, 'b':2, 'c':3}) return?", "options": ["6", "3", "2", "Error"], "answer": "3", "explanation": "Length of dict is number of keys."},

    # 51–60
    {"question": "Which function returns the data type of a variable?", "options": ["datatype()", "typeof()", "type()", "checktype()"], "answer": "type()", "explanation": "type(x) returns the type object."},
    {"question": "What is None in Python?", "options": ["Zero value", "No value / null", "False", "Error"], "answer": "No value / null", "explanation": "None represents absence of a value."},
    {"question": "Which function converts any object into a string?", "options": ["str()", "string()", "toString()", "text()"], "answer": "str()", "explanation": "str(x) returns a string representation."},
    {"question": "What happens if you divide a number by zero?", "options": ["Returns 0", "Returns None", "ZeroDivisionError", "False"], "answer": "ZeroDivisionError", "explanation": "Division by zero raises this exception."},
    {"question": "Which keyword is used with try to handle exceptions?", "options": ["catch", "except", "finally", "try-except"], "answer": "except", "explanation": "try … except handles exceptions."},
    {"question": "Which keyword returns a value from a function?", "options": ["end", "stop", "return", "break"], "answer": "return", "explanation": "return ends the function and sends a value back."},
    {"question": "Which operator checks object identity?", "options": ["==", "equals", "is", "==="], "answer": "is", "explanation": "is checks whether two references point to the same object."},
    {"question": "How do you convert a list to a tuple?", "options": ["tuple(list)", "list(tuple)", "tolist()", "convert()"], "answer": "tuple(list)", "explanation": "tuple(list_obj) makes a tuple copy."},
    {"question": "Which of the following creates an empty list?", "options": ["()", "{}", "[]", "list{}"], "answer": "[]", "explanation": "[] is an empty list literal."},
    {"question": "Which of the following is mutable?", "options": ["tuple", "string", "list", "integer"], "answer": "list", "explanation": "Lists can be modified after creation."},

    # 61–70
    {"question": "Which OOP concept means one class derives from another?", "options": ["Polymorphism", "Encapsulation", "Inheritance", "Abstraction"], "answer": "Inheritance", "explanation": "Inheritance allows a child class to reuse parent behaviour."},
    {"question": "Which OOP concept hides internal data from outside access?", "options": ["Polymorphism", "Encapsulation", "Abstraction", "Composition"], "answer": "Encapsulation", "explanation": "Encapsulation protects an object's internal state."},
    {"question": "Which operator is used for multiplication?", "options": ["x", "*", "X", "×"], "answer": "*", "explanation": "The * operator multiplies numeric values."},
    {"question": "What does list(range(1,5)) return?", "options": ["[1,2,3,4,5]", "[0,1,2,3,4]", "[1,2,3,4]", "(1,2,3,4)"], "answer": "[1,2,3,4]", "explanation": "range stops before the end value 5."},
    {"question": "What is recursion?", "options": ["Loop inside loop", "Function calling itself", "Function calling another function", "Infinite loop"], "answer": "Function calling itself", "explanation": "Recursion is self-calling functions."},
    {"question": "Compiled Python bytecode files usually have which extension?", "options": [".py", ".pyc", ".pyx", ".pyd"], "answer": ".pyc", "explanation": ".pyc files store compiled bytecode."},
    {"question": "Which command is used to install external Python packages?", "options": ["python install", "pip install", "install package", "pkg add"], "answer": "pip install", "explanation": "pip install package_name installs a package."},
    {"question": "Which built-in function returns the maximum value?", "options": ["high()", "largest()", "max()", "top()"], "answer": "max()", "explanation": "max(iterable) finds the biggest item."},
    {"question": "Which function checks truthiness of a value?", "options": ["check()", "bool()", "true()", "logical()"], "answer": "bool()", "explanation": "bool(x) gives True or False."},
    {"question": "What is the slice of 'Python'[1:4]?", "options": ["Pyt", "yth", "tho", "Pyth"], "answer": "yth", "explanation": "Characters at index 1,2,3 → y,t,h."},

    # 71–83
    {"question": "What does 'python'.upper() return?", "options": ["python", "PYTHON", "Python", "error"], "answer": "PYTHON", "explanation": "upper() converts all characters to uppercase."},
    {"question": "Which is mutable among these?", "options": ["tuple", "string", "list", "int"], "answer": "list", "explanation": "Only list is mutable here."},
    {"question": "Which keyword is used to define class methods (inside a class)?", "options": ["class", "def", "method", "func"], "answer": "def", "explanation": "Methods are also defined using def inside a class."},
    {"question": "Which OOP concept is used when one interface is used by many types?", "options": ["Polymorphism", "Encapsulation", "Inheritance", "Abstraction"], "answer": "Polymorphism", "explanation": "Polymorphism allows same operation with different behaviours."},
    {"question": "Which syntax shows a child class inheriting from Parent?", "options": ["class Child extends Parent:", "class Child(Parent):", "inherit Child Parent", "class Parent(Child):"], "answer": "class Child(Parent):", "explanation": "In Python, child inherits using parentheses."},
    {"question": "What does type(3.14) return?", "options": ["int", "float", "decimal", "complex"], "answer": "float", "explanation": "Floating-point literals are of type float."},
    {"question": "Which keyword represents logical NOT?", "options": ["!", "not", "~", "no"], "answer": "not", "explanation": "Python uses the word not for negation."},
    {"question": "How do you remove all items from a list?", "options": ["list.remove()", "list.clear()", "list.pop()", "del list[0]"], "answer": "list.clear()", "explanation": "clear() empties the list."},
    {"question": "What does len('Python') return?", "options": ["5", "6", "7", "Error"], "answer": "6", "explanation": "The string 'Python' has 6 characters."},
    {"question": "What is the result of print('A' < 'B')?", "options": ["True", "False", "Error", "None"], "answer": "True", "explanation": "ASCII code of 'A' (65) is less than 'B' (66)."},
    {"question": "Which operator is used for addition of two numbers?", "options": ["+", "add", "&", "plus()"], "answer": "+", "explanation": "The + operator performs addition."},
    {"question": "Which character starts a single-line comment in Python?", "options": ["//", "#", "/*", "<!--"], "answer": "#", "explanation": "# comments out the rest of the line."},
    {"question": "What does bool(0) return?", "options": ["True", "False", "None", "Error"], "answer": "False", "explanation": "0 is considered Falsey in Python."},
]

TOTAL_QUESTIONS = len(quiz_data)
NEGATIVE_MARKING = 0.25
TIME_PER_QUESTION_SEC = 60

# --------------------------------------------------
# SESSION INIT
# --------------------------------------------------
if "initialized" not in st.session_state:
    st.session_state.initialized = True
    st.session_state.quiz_started = False
    st.session_state.quiz_finished = False
    st.session_state.current_index = 0
    st.session_state.answers = {}
    st.session_state.selected_indices = []
    st.session_state.start_time = None
    st.session_state.total_time = 0
    st.session_state.name = ""
    st.session_state.number = ""

# --------------------------------------------------
# SIDEBAR SETTINGS
# --------------------------------------------------
st.sidebar.title("🔐 Login & Settings")
st.session_state.name = st.sidebar.text_input("Your Name")
st.session_state.number = st.sidebar.text_input("Roll / ID")

mode = st.sidebar.radio("Mode", ["Test (Timer + Negative)", "Practice"])
q_count = st.sidebar.radio("Number of Questions", [10, 20, 50, TOTAL_QUESTIONS])

if st.sidebar.button("🚀 Start Quiz"):
    if not st.session_state.name or not st.session_state.number:
        st.sidebar.error("Enter Name and ID")
    else:
        st.session_state.quiz_started = True
        st.session_state.quiz_finished = False
        if "Test" in mode:
            st.session_state.selected_indices = random.sample(range(TOTAL_QUESTIONS), q_count)
            st.session_state.start_time = time.time()
            st.session_state.total_time = TIME_PER_QUESTION_SEC * q_count
        else:
            st.session_state.selected_indices = list(range(TOTAL_QUESTIONS))

# --------------------------------------------------
# MAIN SECTION
# --------------------------------------------------
st.title("🧠 Python MCQ Quiz")

if not st.session_state.quiz_started:
    st.stop()

selected_indices = st.session_state.selected_indices

if st.session_state.quiz_finished:
    score = sum(1 for i in selected_indices if st.session_state.answers.get(i) == quiz_data[i]["answer"])
    st.subheader(f"🎉 Quiz Completed — Score: {score}/{len(selected_indices)}")
    email = st.text_input("Enter Email")
    if st.button("Send Email"):
        send_email_result(email, st.session_state.name, score, len(selected_indices), score, 0, 0)
    save_to_google_sheet(st.session_state.name, st.session_state.number, score, len(selected_indices), score, 0, 0)
    st.balloons()
    st.stop()

# ⭐ Now show questions
current_index = st.session_state.current_index
q = quiz_data[selected_indices[current_index]]

st.write(f"### Question {current_index + 1}/{len(selected_indices)}")
st.markdown(f"<div class='question-card'>{q['question']}</div>", unsafe_allow_html=True)

selected = st.radio("Select Answer:", ["Not answered"] + q["options"])
st.session_state.answers[selected_indices[current_index]] = selected

col1, col2, col3 = st.columns(3)
if col1.button("⬅ Previous") and current_index > 0:
    st.session_state.current_index -= 1
    st.rerun()
if col2.button("Next ➡") and current_index < len(selected_indices) - 1:
    st.session_state.current_index += 1
    st.rerun()
if col3.button("Submit Quiz"):
    st.session_state.quiz_finished = True
    st.rerun()
