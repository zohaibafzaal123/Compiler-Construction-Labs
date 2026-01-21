from __future__ import annotations


class SymbolNode:
    """AVL node storing one symbol table entry."""

    def __init__(self, identifier: str, data_type: str, scope: str, line_no: int):
        self.identifier = identifier
        self.data_type = data_type
        self.scope = scope
        self.line_no = line_no

        self.left: SymbolNode | None = None
        self.right: SymbolNode | None = None
        self.height = 1  # leaf height

    def display(self) -> None:
        """Print this symbol record."""
        print(f"\n{'=' * 50}")
        print(f"Identifier Name: {self.identifier}")
        print(f"Data Type: {self.data_type}")
        print(f"Scope: {self.scope}")
        print(f"Line Number: {self.line_no}")
        print(f"{'=' * 50}")


class SymbolTable:
    """Symbol table implemented as an AVL tree keyed by identifier."""

    def __init__(self):
        self.root: SymbolNode | None = None

    # ---------- AVL helpers ---------- #
    def _height(self, node: SymbolNode | None) -> int:
        return node.height if node else 0

    def _balance(self, node: SymbolNode | None) -> int:
        return self._height(node.left) - self._height(node.right) if node else 0

    def _update_height(self, node: SymbolNode) -> None:
        node.height = 1 + max(self._height(node.left), self._height(node.right))

    def _right_rotate(self, y: SymbolNode) -> SymbolNode:
        x = y.left
        t2 = x.right

        x.right = y
        y.left = t2

        self._update_height(y)
        self._update_height(x)
        return x

    def _left_rotate(self, x: SymbolNode) -> SymbolNode:
        y = x.right
        t2 = y.left

        y.left = x
        x.right = t2

        self._update_height(x)
        self._update_height(y)
        return y

    def _rebalance(self, node: SymbolNode, key: str) -> SymbolNode:
        """Rebalance node after insertion/deletion."""
        balance = self._balance(node)

        # Left-heavy
        if balance > 1:
            if key < node.left.identifier:  # Left-Left
                return self._right_rotate(node)
            # Left-Right
            node.left = self._left_rotate(node.left)
            return self._right_rotate(node)

        # Right-heavy
        if balance < -1:
            if key > node.right.identifier:  # Right-Right
                return self._left_rotate(node)
            # Right-Left
            node.right = self._right_rotate(node.right)
            return self._left_rotate(node)

        return node

    # ---------- Core operations ---------- #
    def insert(self, identifier: str, data_type: str, scope: str, line_no: int) -> bool:
        """Insert or update a symbol entry."""
        self.root = self._insert(self.root, identifier, data_type, scope, line_no)
        return True

    def _insert(
        self,
        node: SymbolNode | None,
        identifier: str,
        data_type: str,
        scope: str,
        line_no: int,
    ) -> SymbolNode:
        if not node:
            print(f"✓ '{identifier}' inserted successfully")
            return SymbolNode(identifier, data_type, scope, line_no)

        if identifier < node.identifier:
            node.left = self._insert(node.left, identifier, data_type, scope, line_no)
        elif identifier > node.identifier:
            node.right = self._insert(node.right, identifier, data_type, scope, line_no)
        else:
            # Duplicate: update record in-place
            print(f"⚠ '{identifier}' already exists. Updating information...")
            node.data_type = data_type
            node.scope = scope
            node.line_no = line_no
            return node

        self._update_height(node)
        return self._rebalance(node, identifier)

    def search(self, identifier: str) -> SymbolNode | None:
        """Return node for identifier, or None if not found."""
        return self._search(self.root, identifier)

    def _search(self, node: SymbolNode | None, identifier: str) -> SymbolNode | None:
        if not node:
            return None
        if identifier == node.identifier:
            return node
        if identifier < node.identifier:
            return self._search(node.left, identifier)
        return self._search(node.right, identifier)

    def modify(self, identifier: str, data_type: str, scope: str, line_no: int) -> bool:
        """Modify existing symbol record."""
        node = self.search(identifier)
        if not node:
            print(f"✗ '{identifier}' not found")
            return False

        node.data_type = data_type
        node.scope = scope
        node.line_no = line_no
        print(f"✓ '{identifier}' modified successfully")
        return True

    def delete(self, identifier: str) -> None:
        """Delete an identifier from the symbol table."""
        self.root = self._delete(self.root, identifier)

    def _delete(self, node: SymbolNode | None, identifier: str) -> SymbolNode | None:
        if not node:
            print(f"✗ '{identifier}' not found")
            return None

        if identifier < node.identifier:
            node.left = self._delete(node.left, identifier)
        elif identifier > node.identifier:
            node.right = self._delete(node.right, identifier)
        else:
            print(f"✓ '{identifier}' deleted successfully")

            # 0 or 1 child
            if not node.left:
                return node.right
            if not node.right:
                return node.left

            # 2 children: replace with inorder successor
            successor = self._min_value_node(node.right)
            node.identifier = successor.identifier
            node.data_type = successor.data_type
            node.scope = successor.scope
            node.line_no = successor.line_no
            node.right = self._delete(node.right, successor.identifier)

        if not node:
            return None

        self._update_height(node)

        # Deletion rebalancing depends on subtree balances, not the deleted key.
        balance = self._balance(node)

        # Left-heavy
        if balance > 1:
            if self._balance(node.left) >= 0:
                return self._right_rotate(node)  # Left-Left
            node.left = self._left_rotate(node.left)  # Left-Right
            return self._right_rotate(node)

        # Right-heavy
        if balance < -1:
            if self._balance(node.right) <= 0:
                return self._left_rotate(node)  # Right-Right
            node.right = self._right_rotate(node.right)  # Right-Left
            return self._left_rotate(node)

        return node

    def _min_value_node(self, node: SymbolNode) -> SymbolNode:
        current = node
        while current.left:
            current = current.left
        return current

    # ---------- Display ---------- #
    def display_all(self) -> None:
        """Print symbol table in sorted order (inorder traversal)."""
        print(f"\n{'=' * 50}")
        print("SYMBOL TABLE CONTENTS (Sorted by Identifier)")
        print(f"{'=' * 50}")

        if not self.root:
            print("Symbol table is empty")
        else:
            self._inorder_display(self.root)

        print(f"{'=' * 50}\n")

    def _inorder_display(self, node: SymbolNode | None) -> None:
        if not node:
            return
        self._inorder_display(node.left)
        print(f"{node.identifier:15} | {node.data_type:10} | {node.scope:10} | Line: {node.line_no}")
        self._inorder_display(node.right)


# ============= DEMONSTRATION ============= #
def main() -> None:
    """Demonstrate symbol table operations."""
    print("\n" + "=" * 60)
    print("     SYMBOL TABLE - AVL TREE IMPLEMENTATION")
    print("     Pascal Subset Lexical Analyzer")
    print("=" * 60)

    st = SymbolTable()

    print("\n--- INSERTION OPERATIONS ---")
    st.insert("program", "keyword", "global", 1)
    st.insert("begin", "keyword", "global", 2)
    st.insert("end", "keyword", "global", 3)
    st.insert("counter", "integer", "local", 5)
    st.insert("sum", "integer", "local", 6)
    st.insert("average", "real", "local", 7)
    st.insert("flag", "boolean", "local", 8)

    st.display_all()

    print("\n--- SEARCH OPERATIONS ---")
    result = st.search("counter")
    if result:
        print("✓ Found 'counter':")
        result.display()
    else:
        print("✗ 'counter' not found")

    result = st.search("xyz")
    if result:
        print("✓ Found 'xyz':")
        result.display()
    else:
        print("✗ 'xyz' not found in symbol table")

    print("\n--- MODIFY OPERATION ---")
    st.modify("counter", "real", "global", 10)

    result = st.search("counter")
    if result:
        print("✓ Updated 'counter':")
        result.display()

    print("\n--- DELETE OPERATION ---")
    st.delete("flag")
    st.delete("notexist")

    st.display_all()

    print("\n--- ADDITIONAL PASCAL TOKENS ---")
    st.insert("if", "keyword", "global", 12)
    st.insert("then", "keyword", "global", 12)
    st.insert("else", "keyword", "global", 13)
    st.insert("while", "keyword", "global", 15)
    st.insert("do", "keyword", "global", 15)

    st.display_all()


if __name__ == "__main__":
    main()
