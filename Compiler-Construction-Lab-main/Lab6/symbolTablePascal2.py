import re


class SymbolNode:
    """AVL tree node containing one symbol table entry."""

    def __init__(self, identifier, data_type, scope, line_no):
        self.identifier = identifier
        self.data_type = data_type
        self.scope = scope
        self.line_no = line_no

        self.left = None
        self.right = None
        self.height = 1

    def display(self):
        """Display this symbol entry."""
        print(f"\n{'=' * 50}")
        print(f"Identifier Name: {self.identifier}")
        print(f"Data Type: {self.data_type}")
        print(f"Scope: {self.scope}")
        print(f"Line Number: {self.line_no}")
        print(f"{'=' * 50}")


class SymbolTable:
    """AVL Tree based Symbol Table (key: identifier)."""

    def __init__(self):
        self.root = None

    # ---------- AVL helpers ---------- #
    def get_height(self, node):
        """Return node height (0 for None)."""
        return node.height if node else 0

    def get_balance(self, node):
        """Return balance factor = left height - right height."""
        return self.get_height(node.left) - self.get_height(node.right) if node else 0

    def _update_height(self, node):
        """Recompute height based on children."""
        node.height = 1 + max(self.get_height(node.left), self.get_height(node.right))

    def right_rotate(self, y):
        """Right rotation used by AVL balancing."""
        x = y.left
        t2 = x.right

        x.right = y
        y.left = t2

        self._update_height(y)
        self._update_height(x)

        return x

    def left_rotate(self, x):
        """Left rotation used by AVL balancing."""
        y = x.right
        t2 = y.left

        y.left = x
        x.right = t2

        self._update_height(x)
        self._update_height(y)

        return y

    def _rebalance(self, node, key):
        """Rebalance AVL node after insertion."""
        balance = self.get_balance(node)

        # Left heavy
        if balance > 1:
            if key < node.left.identifier:  # Left-Left
                return self.right_rotate(node)
            # Left-Right
            node.left = self.left_rotate(node.left)
            return self.right_rotate(node)

        # Right heavy
        if balance < -1:
            if key > node.right.identifier:  # Right-Right
                return self.left_rotate(node)
            # Right-Left
            node.right = self.right_rotate(node.right)
            return self.left_rotate(node)

        return node

    # ---------- Core operations ---------- #
    def insert(self, identifier, data_type, scope, line_no):
        """Insert a symbol; duplicates keep the first declaration."""
        self.root = self._insert_helper(self.root, identifier, data_type, scope, line_no)
        return True

    def _insert_helper(self, node, identifier, data_type, scope, line_no):
        """BST insert + AVL balancing."""
        if not node:
            return SymbolNode(identifier, data_type, scope, line_no)

        if identifier < node.identifier:
            node.left = self._insert_helper(node.left, identifier, data_type, scope, line_no)
        elif identifier > node.identifier:
            node.right = self._insert_helper(node.right, identifier, data_type, scope, line_no)
        else:
            # Duplicate identifier: keep first declaration
            return node

        self._update_height(node)
        return self._rebalance(node, identifier)

    def search(self, identifier):
        """Search for an identifier in the symbol table."""
        return self._search_helper(self.root, identifier)

    def _search_helper(self, node, identifier):
        """Recursive BST search."""
        if not node:
            return None
        if identifier == node.identifier:
            return node
        if identifier < node.identifier:
            return self._search_helper(node.left, identifier)
        return self._search_helper(node.right, identifier)

    def delete(self, identifier):
        """Delete an identifier from the symbol table."""
        self.root = self._delete_helper(self.root, identifier)

    def _delete_helper(self, node, identifier):
        """BST delete + AVL balancing."""
        if not node:
            print(f"✗ '{identifier}' not found")
            return None

        if identifier < node.identifier:
            node.left = self._delete_helper(node.left, identifier)
        elif identifier > node.identifier:
            node.right = self._delete_helper(node.right, identifier)
        else:
            print(f"✓ '{identifier}' deleted successfully")

            # 0 or 1 child
            if not node.left:
                return node.right
            if not node.right:
                return node.left

            # 2 children: replace with inorder successor
            temp = self._get_min_value_node(node.right)
            node.identifier = temp.identifier
            node.data_type = temp.data_type
            node.scope = temp.scope
            node.line_no = temp.line_no
            node.right = self._delete_helper(node.right, temp.identifier)

        if not node:
            return None

        self._update_height(node)
        balance = self.get_balance(node)

        # Left heavy
        if balance > 1:
            if self.get_balance(node.left) >= 0:
                return self.right_rotate(node)  # Left-Left
            node.left = self.left_rotate(node.left)  # Left-Right
            return self.right_rotate(node)

        # Right heavy
        if balance < -1:
            if self.get_balance(node.right) <= 0:
                return self.left_rotate(node)  # Right-Right
            node.right = self.right_rotate(node.right)  # Right-Left
            return self.left_rotate(node)

        return node

    def _get_min_value_node(self, node):
        """Return the node with the smallest key in this subtree."""
        current = node
        while current.left:
            current = current.left
        return current

    def display_all(self):
        """Display all symbols (inorder traversal)."""
        print(f"\n{'=' * 50}")
        print("SYMBOL TABLE CONTENTS (Sorted by Identifier)")
        print(f"{'=' * 50}")

        if not self.root:
            print("Symbol table is empty")
        else:
            print(f"{'Identifier':<15} | {'Type':<12} | {'Scope':<10} | Line")
            print("-" * 50)
            self._inorder_display(self.root)

        print(f"{'=' * 50}\n")

    def _inorder_display(self, node):
        """Inorder traversal to display symbols in sorted order."""
        if not node:
            return
        self._inorder_display(node.left)
        print(f"{node.identifier:<15} | {node.data_type:<12} | {node.scope:<10} | {node.line_no}")
        self._inorder_display(node.right)


# ============= LEXICAL ANALYZER ============= #
class LexicalAnalyzer:
    """Lexical Analyzer for a Pascal subset; populates an AVL-based symbol table."""

    KEYWORDS = {
        "program", "var", "begin", "end", "if", "then", "else", "while",
        "do", "for", "to", "downto", "repeat", "until", "procedure",
        "function", "integer", "real", "boolean", "char", "string",
        "true", "false", "not", "and", "or", "div", "mod", "read",
        "write", "readln", "writeln", "const", "type", "array", "of",
    }

    # Precompile regexes used repeatedly (improves readability and avoids recompiling)
    _brace_comment_re = re.compile(r"\{.*?\}")
    _paren_comment_re = re.compile(r"\(\*.*?\*\)")
    _program_re = re.compile(r"program\s+(\w+)", re.IGNORECASE)
    _var_decl_re = re.compile(
        r"^\s*([a-zA-Z_]\w*(?:\s*,\s*[a-zA-Z_]\w*)*)\s*:\s*(\w+)",
        re.IGNORECASE,
    )

    def __init__(self):
        self.symbol_table = SymbolTable()
        self.current_scope = "global"

    def _strip_comments(self, line):
        """Remove Pascal-style comments from a single line."""
        line = self._brace_comment_re.sub("", line)
        line = self._paren_comment_re.sub("", line)
        return line

    def analyze(self, code):
        """Analyze Pascal code and populate the symbol table."""
        print("\n" + "=" * 60)
        print("     LEXICAL ANALYSIS IN PROGRESS")
        print("=" * 60)

        lines = code.strip().split("\n")
        in_var_section = False

        for line_no, raw_line in enumerate(lines, 1):
            line = self._strip_comments(raw_line).strip()
            if not line:
                continue

            line_lower = line.lower()

            # PROGRAM declaration
            if line_lower.startswith("program"):
                match = self._program_re.search(line)
                if match:
                    program_name = match.group(1)
                    self.symbol_table.insert("program", "keyword", "global", line_no)
                    self.symbol_table.insert(program_name, "program_name", "global", line_no)
                    print(f"✓ Program '{program_name}' found at line {line_no}")
                continue

            # VAR section begins
            if line_lower.startswith("var"):
                in_var_section = True
                self.symbol_table.insert("var", "keyword", "global", line_no)
                print(f"✓ Variable declaration section starts at line {line_no}")
                continue

            # BEGIN ends var section, and indicates executable block
            if line_lower.startswith("begin"):
                in_var_section = False
                self.current_scope = "local"
                self.symbol_table.insert("begin", "keyword", "local", line_no)
                print(f"✓ Begin block at line {line_no}")
                continue

            # END statement
            if line_lower.startswith("end"):
                self.symbol_table.insert("end", "keyword", "local", line_no)
                print(f"✓ End statement at line {line_no}")
                continue

            # Variable declarations in VAR section
            if in_var_section:
                match = self._var_decl_re.match(line)
                if not match:
                    continue

                var_names = match.group(1)
                var_type = match.group(2).lower()

                variables = [v.strip() for v in var_names.split(",")]

                # Store standard types as keywords
                if var_type in {"integer", "real", "boolean", "char", "string"}:
                    self.symbol_table.insert(var_type, "keyword", "global", line_no)

                # Variables are local once we are inside the program body in this simplified model
                for var in variables:
                    self.symbol_table.insert(var, var_type, "local", line_no)
                    print(f"✓ Variable '{var}' : {var_type} declared at line {line_no}")

        print("\n✓ Lexical analysis completed!")
        print("✓ Symbols stored in AVL tree-based symbol table")

    def tokenize(self, line):
        """Split a line into tokens (basic Pascal subset)."""
        pattern = r"'[^']*'|:=|<>|<=|>=|\d+\.\d+|\d+|[a-zA-Z_][a-zA-Z0-9_]*|[+\-*/=<>()[\];,.:{}]"
        return re.findall(pattern, line)


# ============= MAIN PROGRAM ============= #
def read_pascal_code():
    """Read multi-line Pascal code from stdin until END_CODE."""
    print("\nPaste your Pascal code below.")
    print("Type 'END_CODE' on a new line when finished:")
    print("-" * 60)

    code_lines = []
    while True:
        try:
            line = input()
        except EOFError:
            break
        if line.strip() == "END_CODE":
            break
        code_lines.append(line)

    return "\n".join(code_lines)


def main():
    """Main program."""
    print("\n" + "=" * 60)
    print("     PASCAL LEXICAL ANALYZER")
    print("     Symbol Table Implementation using AVL Tree")
    print("=" * 60)

    pascal_code = read_pascal_code()
    if not pascal_code.strip():
        print("\n✗ No code provided. Exiting.")
        return

    analyzer = LexicalAnalyzer()
    analyzer.analyze(pascal_code)
    analyzer.symbol_table.display_all()

    while True:
        print("\n" + "=" * 60)
        print("     ADDITIONAL OPERATIONS")
        print("=" * 60)
        print("1. Search for a symbol")
        print("2. Delete a symbol")
        print("3. Display symbol table again")
        print("4. Analyze new code")
        print("5. Exit")
        print("=" * 60)

        choice = input("\nEnter your choice (1-5): ").strip()

        if choice == "1":
            identifier = input("Enter identifier to search: ").strip()
            result = analyzer.symbol_table.search(identifier)
            if result:
                print(f"\n✓ Found '{identifier}':")
                result.display()
            else:
                print(f"\n✗ '{identifier}' not found")

        elif choice == "2":
            identifier = input("Enter identifier to delete: ").strip()
            analyzer.symbol_table.delete(identifier)

        elif choice == "3":
            analyzer.symbol_table.display_all()

        elif choice == "4":
            pascal_code = read_pascal_code()
            if not pascal_code.strip():
                print("\n✗ No code provided. Returning to menu.")
                continue
            analyzer = LexicalAnalyzer()
            analyzer.analyze(pascal_code)
            analyzer.symbol_table.display_all()

        elif choice == "5":
            print("\n" + "=" * 60)
            print("Thank you for using the Pascal Lexical Analyzer!")
            print("=" * 60 + "\n")
            break

        else:
            print("\n✗ Invalid choice")


if __name__ == "__main__":
    main()
