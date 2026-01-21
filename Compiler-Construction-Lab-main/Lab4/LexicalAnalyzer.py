# LexicalAnalyzer.py
"""
Threaded Lexical Analyzer using a Double-Buffer model.
------------------------------------------------------
Reads a Pascal-like input file and writes recognized tokens
(line by line) into an output file.

Usage:
    python lexer.py input.pas output.txt

Each output line format:
    TOKEN_TYPE    lexeme    line:col
"""

import sys
import threading

BUFFER_CAPACITY = 20  # bytes per buffer

# ---------------- Token Definitions ---------------- #
KEYWORDS = {
    "program", "var", "begin", "end", "function", "procedure", "array", "of",
    "integer", "real", "if", "then", "else", "while", "do", "return",
    "const", "div", "mod", "and", "or", "not", "for", "to", "downto"
}

OPERATORS = {"+", "-", "*", "/", "=", "<", ">", "<=", ">=", "<>", ":=", ":"}
DELIMITERS = {";", ",", ".", "(", ")", "[", "]"}


# ==================================================== #
#               DOUBLE BUFFER IMPLEMENTATION           #
# ==================================================== #
class BufferedReader:
    """Two-buffer reader with a background producer thread."""

    def __init__(self, file_path: str):
        self.file_path = file_path
        self.file = open(file_path, "rb")

        self.buffers = [bytearray(), bytearray()]
        self.has_data = [False, False]  # indicates a buffer contains unread data
        self.conditions = [threading.Condition(), threading.Condition()]

        self.read_index = 0
        self.write_index = 0
        self.cursor = 0

        self.eof = False
        self.closed = False

        threading.Thread(target=self._load_data, daemon=True).start()

    def _load_data(self) -> None:
        """Producer thread: fills buffers alternately until EOF."""
        while True:
            idx = self.write_index
            cond = self.conditions[idx]

            with cond:
                while self.has_data[idx]:
                    cond.wait()

                chunk = self.file.read(BUFFER_CAPACITY)
                if not chunk:
                    self.eof = True
                    cond.notify_all()
                    break

                self.buffers[idx] = bytearray(chunk)
                self.has_data[idx] = True
                cond.notify_all()

            self.write_index = 1 - self.write_index

        self.file.close()
        self.closed = True

        # Wake up any waiting consumer
        for cond in self.conditions:
            with cond:
                cond.notify_all()

    def get_char(self) -> str:
        """Return next character; returns '' on EOF."""
        while True:
            idx = self.read_index
            cond = self.conditions[idx]

            with cond:
                while not self.has_data[idx]:
                    if self.eof:
                        other = 1 - idx
                        with self.conditions[other]:
                            if not self.has_data[other]:
                                return ""
                    cond.wait(timeout=0.1)

                buf = self.buffers[idx]

                # Buffer fully consumed: mark as empty and switch
                if self.cursor >= len(buf):
                    self.has_data[idx] = False
                    cond.notify_all()
                    self.cursor = 0
                    self.read_index = 1 - self.read_index
                    continue

                byte_value = buf[self.cursor]
                self.cursor += 1
                return chr(byte_value)

    def unread_char(self) -> bool:
        """Step one character back (best-effort across buffer boundary)."""
        if self.cursor > 0:
            self.cursor -= 1
            return True

        prev = 1 - self.read_index
        with self.conditions[prev]:
            if self.has_data[prev] and self.buffers[prev]:
                self.read_index = prev
                self.cursor = len(self.buffers[prev]) - 1
                return True

        return False


# ==================================================== #
#                     LEXER CLASS                      #
# ==================================================== #
class LexicalAnalyzer:
    """State-based lexical analyzer for Pascal-like syntax."""

    def __init__(self, infile: str, outfile: str):
        self.reader = BufferedReader(infile)
        self.outfile = outfile
        self.line = 1
        self.column = 0

    def _next_char(self) -> str:
        """Consume one character and update (line, column)."""
        ch = self.reader.get_char()
        if ch == "":
            return ""

        if ch == "\n":
            self.line += 1
            self.column = 0
        else:
            self.column += 1

        return ch

    def _peek_char(self) -> str:
        """Look ahead one character without consuming it."""
        ch = self._next_char()
        if ch == "":
            return ""

        self.reader.unread_char()
        if ch == "\n":
            self.line -= 1
        else:
            self.column = max(0, self.column - 1)

        return ch

    def _emit(self, token_type: str, lexeme: str, line: int, col: int, writer) -> None:
        """Write a single token record to output."""
        writer.write(f"{token_type}\t{lexeme}\t{line}:{col}\n")

    def _skip_brace_comment(self) -> None:
        """Skip {...} comment."""
        while True:
            ch = self._next_char()
            if ch == "" or ch == "}":
                return

    def _skip_paren_comment(self) -> None:
        """Skip (* ... *) comment."""
        prev = ""
        while True:
            ch = self._next_char()
            if ch == "":
                return
            if prev == "*" and ch == ")":
                return
            prev = ch

    def analyze(self) -> None:
        """Tokenize the input stream and write results to output."""
        with open(self.outfile, "w", encoding="utf-8") as writer:
            while True:
                ch = self._next_char()

                if ch == "":
                    self._emit("EOF", "<EOF>", self.line, self.column, writer)
                    break

                if ch.isspace():
                    continue

                start_line, start_col = self.line, self.column

                # Comments
                if ch == "{":
                    self._skip_brace_comment()
                    continue
                if ch == "(" and self._peek_char() == "*":
                    self._next_char()  # consume '*'
                    self._skip_paren_comment()
                    continue

                # Strings (Pascal-style, with '' escape)
                if ch == "'":
                    lexeme = "'"
                    while True:
                        c = self._next_char()
                        if c == "":
                            break
                        lexeme += c
                        if c == "'":
                            if self._peek_char() == "'":  # escaped quote
                                self._next_char()
                                lexeme += "'"
                                continue
                            break
                    self._emit("STRING", lexeme, start_line, start_col, writer)
                    continue

                # Identifiers / Keywords
                if ch.isalpha():
                    word = ch
                    while True:
                        p = self._peek_char()
                        if p.isalnum() or p == "_":
                            word += self._next_char()
                        else:
                            break
                    token_type = "KEYWORD" if word.lower() in KEYWORDS else "ID"
                    self._emit(token_type, word, start_line, start_col, writer)
                    continue

                # Numbers (integer only; extend here for real numbers)
                if ch.isdigit():
                    number = ch
                    while self._peek_char().isdigit():
                        number += self._next_char()
                    self._emit("NUM", number, start_line, start_col, writer)
                    continue

                # Two-character operators / delimiters
                next_char = self._peek_char()
                pair = ch + next_char
                if pair in {"<=", ">=", "<>", ":=", ".."}:
                    self._next_char()  # consume second char
                    token = "DELIM" if pair == ".." else "OP"
                    self._emit(token, pair, start_line, start_col, writer)
                    continue

                # Single-character operators / delimiters
                if ch in OPERATORS:
                    self._emit("OP", ch, start_line, start_col, writer)
                    continue
                if ch in DELIMITERS:
                    self._emit("DELIM", ch, start_line, start_col, writer)
                    continue

                self._emit("UNKNOWN", ch, start_line, start_col, writer)


# ==================================================== #
#                    MAIN PROGRAM                      #
# ==================================================== #
def main() -> None:
    if len(sys.argv) < 3:
        print("Usage: python lexer.py inputfileName outputfileName")
        return

    infile, outfile = sys.argv[1], sys.argv[2]
    lexer = LexicalAnalyzer(infile, outfile)
    lexer.analyze()
    print(f"Lexical analysis complete. Tokens written to {outfile}")


if __name__ == "__main__":
    main()
