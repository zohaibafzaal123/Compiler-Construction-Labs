#include <iostream>
#include <stack>
#include <string>
#include <sstream>

using namespace std;

bool is_operator(const string& op)
{
    return (op == "+" || op == "-" || op == "*" || op == "/");
}

// Apply operator to two operands (returns 0 for division by zero)
double apply_operator(const string& op, double left, double right)
{
    if (op == "+") return left + right;
    if (op == "-") return left - right;
    if (op == "*") return left * right;
    if (op == "/") return (right == 0 ? 0 : left / right);
    return 0;
}

// Tokens like brackets/commas do not affect evaluation
bool is_useless_token(const string& token)
{
    return (token == "(" || token == ")" ||
            token == "[" || token == "]" ||
            token == "{" || token == "}" ||
            token == "," || token.empty());
}

// Pop from stack safely; returns 0 if stack is empty
double pop_or_zero(stack<double>& value_stack)
{
    if (value_stack.empty()) return 0;
    double value = value_stack.top();
    value_stack.pop();
    return value;
}

double evaluate_prefix_value(const string& expression)
{
    stack<double> value_stack;
    stack<string> token_stack;

    // Tokenize input (space-separated) and store for right-to-left processing
    stringstream ss(expression);
    for (string token; ss >> token; )
        token_stack.push(token);

    while (!token_stack.empty())
    {
        string current = token_stack.top();
        token_stack.pop();

        if (is_useless_token(current))
            continue;

        if (is_operator(current))
        {
            // In prefix evaluation (right-to-left), first pop is left operand, second is right operand
            double left = pop_or_zero(value_stack);
            double right = pop_or_zero(value_stack);
            value_stack.push(apply_operator(current, left, right));
            continue;
        }

        // Parse and push numeric token
        try
        {
            value_stack.push(stod(current));
        }
        catch (const invalid_argument&)
        {
            // Ignore invalid tokens
        }
    }

    return value_stack.empty() ? 0 : value_stack.top();
}

int main()
{
    string input;
    cout << "Enter prefix expression (tokens separated by space): ";
    getline(cin, input);

    cout << "Result: " << evaluate_prefix_value(input) << endl;
    return 0;
}
