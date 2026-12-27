
import streamlit as st
import sympy as sp
import ast
import numpy as np
import matplotlib.pyplot as plt

st.set_page_config(
    page_title="Smart Math Solver",
    page_icon="🧮",
    layout="centered"
)

# LOAD BLACK AND GOLD THEME
with open("style.css", encoding="utf-8") as f:
    st.markdown(
        f"<style>{f.read()}</style>",
        unsafe_allow_html=True
    )

# INITIALIZE HISTORY
if "history" not in st.session_state:
    st.session_state.history = []


# ==================================================
# HELPER FUNCTIONS
# ==================================================

def parse_matrix(raw):
    data = ast.literal_eval(raw)

    if not isinstance(data, list) or not data:
        raise ValueError("Enter a valid matrix.")

    if not all(isinstance(row, list) for row in data):
        raise ValueError("Matrix must contain rows.")

    if not data[0]:
        raise ValueError("Matrix cannot be empty.")

    if any(len(row) != len(data[0]) for row in data):
        raise ValueError("All rows must have equal columns.")

    for row in data:
        for value in row:
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError("Enter only numerical values.")

    return sp.Matrix(data)


def save_history(problem, answer, answer_latex, steps):
    st.session_state.history.insert(
        0,
        {
            "problem": problem,
            "answer": answer,
            "answer_latex": answer_latex,
            "steps": steps
        }
    )


def display_steps(steps):
    for heading, content in steps:
        st.write(f"**{heading}**")
        st.latex(content)


def make_expression(expression, variable):
    if not variable.isidentifier():
        raise ValueError("Enter a valid variable name.")

    symbol = sp.Symbol(variable)
    result = sp.sympify(
        expression,
        locals={variable: symbol}
    )
    return symbol, result


# ==================================================
# APP HEADING
# ==================================================

st.title("🧮 Smart Math Solver")
st.subheader("Your Personal Mathematics Assistant")
st.write("Choose a mathematics topic to get started.")

mode = st.selectbox(
    "Select Calculator",
    [
        "Equation & Expression Solver",
        "Matrices & Determinants",
        "Differentiation",
        "Integration",
        "Graph Plotting",
        "Example Questions"
    ]
)


# ==================================================
# MODULE 1: EQUATIONS AND EXPRESSIONS
# ==================================================

if mode == "Equation & Expression Solver":

    st.write("### Mathematical Problem Solver")

    problem = st.text_input(
        "Enter your problem:",
        placeholder="Example: 2*x + 5 = 15"
    )

    if st.button("Solve Now 🚀", key="normal_solve"):

        if problem.strip():

            try:
                steps = []

                if "=" in problem:
                    left, right = problem.split("=", 1)
                    lhs = sp.sympify(left)
                    rhs = sp.sympify(right)
                    equation = sp.Eq(lhs, rhs)

                    steps.append((
                        "Step 1: Given Equation",
                        sp.latex(equation)
                    ))

                    difference = sp.expand(lhs - rhs)

                    steps.append((
                        "Step 2: Bring all terms to one side",
                        sp.latex(difference) + " = 0"
                    ))

                    variables = list(lhs.free_symbols | rhs.free_symbols)

                    if len(variables) == 1:
                        x = variables[0]
                        poly = sp.Poly(difference, x)
                        degree = poly.degree()

                        if degree == 1:
                            coefficient = poly.coeff_monomial(x)
                            constant = poly.coeff_monomial(1)
                            answer = sp.simplify(-constant / coefficient)

                            steps.append((
                                "Step 3: Move the constant",
                                sp.latex(coefficient*x)
                                + " = " + sp.latex(-constant)
                            ))

                            steps.append((
                                "Step 4: Divide by the coefficient",
                                sp.latex(x) + " = " + sp.latex(answer)
                            ))

                            solution = f"{x} = {answer}"

                        else:
                            solutions = sp.solve(equation, x)
                            steps.append((
                                "Step 3: Solve the equation",
                                sp.latex(solutions)
                            ))
                            solution = str(solutions)

                    else:
                        solutions = sp.solve(equation)
                        steps.append((
                            "Step 3: Solve the equation",
                            sp.latex(solutions)
                        ))
                        solution = str(solutions)

                else:
                    expression = sp.sympify(problem)
                    simplified = sp.simplify(expression)
                    expanded = sp.expand(simplified)

                    steps.extend([
                        ("Step 1: Given Expression", sp.latex(expression)),
                        ("Step 2: Simplification", sp.latex(simplified)),
                        ("Step 3: Expansion", sp.latex(expanded))
                    ])

                    solution = str(expanded)

                st.success("Solution generated successfully!")
                display_steps(steps)

                st.write("### Final Answer")
                st.success(solution)

                save_history(problem, solution, None, steps)

            except Exception:
                st.error("Invalid expression! Please try again.")

        else:
            st.warning("Please enter a mathematical problem.")


# ==================================================
# MODULE 2: MATRICES AND DETERMINANTS
# ==================================================

elif mode == "Matrices & Determinants":

    st.write("### Matrix Calculator")

    st.info("Example matrix: [[1, 2], [3, 4]]")

    operation = st.selectbox(
        "Select Matrix Operation",
        [
            "Determinant",
            "Inverse",
            "Transpose",
            "Rank",
            "Trace",
            "Addition (A + B)",
            "Subtraction (A - B)",
            "Multiplication (A × B)"
        ]
    )

    matrix_a_input = st.text_area(
        "Enter Matrix A:",
        value="[[1, 2], [3, 4]]",
        height=90
    )

    binary_operations = [
        "Addition (A + B)",
        "Subtraction (A - B)",
        "Multiplication (A × B)"
    ]

    matrix_b_input = ""

    if operation in binary_operations:
        matrix_b_input = st.text_area(
            "Enter Matrix B:",
            value="[[5, 6], [7, 8]]",
            height=90
        )

    if st.button("Calculate Matrix 🚀", key="matrix_solve"):

        try:
            A = parse_matrix(matrix_a_input)
            steps = [("Step 1: Given Matrix A", sp.latex(A))]
            result = None

            if operation == "Determinant":
                if A.rows != A.cols:
                    raise ValueError("Determinant requires a square matrix.")

                result = A.det()
                steps.append((
                    "Step 2: Calculate determinant",
                    r"\det(A) = " + sp.latex(result)
                ))

                if A.shape == (2, 2):
                    a, b = A[0, 0], A[0, 1]
                    c, d = A[1, 0], A[1, 1]
                    steps.append((
                        "Step 3: Apply ad - bc",
                        sp.latex(a) + r"\times" + sp.latex(d)
                        + " - " + sp.latex(b) + r"\times" + sp.latex(c)
                    ))

            elif operation == "Inverse":
                if A.rows != A.cols:
                    raise ValueError("Inverse requires a square matrix.")
                if A.det() == 0:
                    raise ValueError("Inverse does not exist because determinant is zero.")

                steps.append((
                    "Step 2: Calculate determinant",
                    r"\det(A) = " + sp.latex(A.det())
                ))
                result = A.inv()
                steps.append(("Step 3: Calculate inverse", sp.latex(result)))

            elif operation == "Transpose":
                result = A.T
                steps.append((
                    "Step 2: Interchange rows and columns",
                    sp.latex(result)
                ))

            elif operation == "Rank":
                result = A.rank()
                steps.append((
                    "Step 2: Calculate matrix rank",
                    r"\operatorname{Rank}(A) = " + sp.latex(result)
                ))

            elif operation == "Trace":
                if A.rows != A.cols:
                    raise ValueError("Trace requires a square matrix.")
                result = A.trace()
                steps.append((
                    "Step 2: Add diagonal elements",
                    r"\operatorname{Trace}(A) = " + sp.latex(result)
                ))

            else:
                B = parse_matrix(matrix_b_input)
                steps.append(("Step 2: Given Matrix B", sp.latex(B)))

                if operation == "Addition (A + B)":
                    if A.shape != B.shape:
                        raise ValueError("Both matrices must have the same dimensions.")
                    result = A + B
                    steps.append(("Step 3: Add corresponding elements", sp.latex(result)))

                elif operation == "Subtraction (A - B)":
                    if A.shape != B.shape:
                        raise ValueError("Both matrices must have the same dimensions.")
                    result = A - B
                    steps.append(("Step 3: Subtract corresponding elements", sp.latex(result)))

                else:
                    if A.cols != B.rows:
                        raise ValueError("Columns of A must equal rows of B.")
                    result = A * B
                    steps.append(("Step 3: Multiply rows and columns", sp.latex(result)))

            st.success("Matrix calculation completed!")
            st.write("### Step-by-Step Solution")
            display_steps(steps)

            st.write("### Final Answer")
            if isinstance(result, sp.MatrixBase):
                st.latex(sp.latex(result))
            else:
                st.success(str(result))

            save_history(
                operation + " | A = " + matrix_a_input
                + (" | B = " + matrix_b_input if operation in binary_operations else ""),
                str(result),
                sp.latex(result),
                steps
            )

        except Exception as error:
            st.error(str(error))


# ==================================================
# MODULE 3: DIFFERENTIATION
# ==================================================

elif mode == "Differentiation":

    st.write("### Differentiation Calculator")

    expression_input = st.text_input(
        "Enter the expression:",
        placeholder="Example: x**2 + 3*x"
    )

    variable_name = st.text_input(
        "Differentiation variable:",
        value="x"
    )

    order = st.selectbox(
        "Select Derivative Order",
        [1, 2, 3, 4, 5]
    )

    if st.button("Differentiate 🚀", key="differentiate"):

        try:
            if not expression_input.strip():
                raise ValueError("Please enter an expression.")

            x, expression = make_expression(expression_input, variable_name)

            steps = [
                ("Step 1: Given Expression", sp.latex(expression)),
                (
                    "Step 2: Apply Differentiation",
                    r"\frac{d}{d" + variable_name + r"}"
                    + r"\left(" + sp.latex(expression) + r"\right)"
                )
            ]

            result = expression

            for i in range(1, order + 1):
                result = sp.diff(result, x)
                steps.append((
                    f"Step {i + 2}: Derivative {i}",
                    sp.latex(result)
                ))

            st.success("Differentiation completed successfully!")
            st.write("### Step-by-Step Solution")
            display_steps(steps)

            st.write("### Final Answer")
            st.latex(sp.latex(result))

            save_history(
                f"Derivative of {expression_input} (Order {order})",
                str(result),
                sp.latex(result),
                steps
            )

        except Exception as error:
            st.error(f"Unable to differentiate: {error}")


# ==================================================
# MODULE 4: INTEGRATION
# ==================================================

elif mode == "Integration":

    st.write("### Integration Calculator")

    expression_input = st.text_input(
        "Enter the expression:",
        placeholder="Example: x**2 + 3*x"
    )

    variable_name = st.text_input(
        "Integration variable:",
        value="x"
    )

    integration_type = st.radio(
        "Select Integration Type",
        ["Indefinite Integration", "Definite Integration"]
    )

    if integration_type == "Definite Integration":
        col1, col2 = st.columns(2)

        with col1:
            lower_limit = st.text_input("Lower Limit", value="0")

        with col2:
            upper_limit = st.text_input("Upper Limit", value="2")

    if st.button("Integrate 🚀", key="integrate"):

        try:
            if not expression_input.strip():
                raise ValueError("Please enter an expression.")

            x, expression = make_expression(expression_input, variable_name)

            steps = [
                ("Step 1: Given Expression", sp.latex(expression))
            ]

            if integration_type == "Indefinite Integration":

                steps.append((
                    "Step 2: Apply Integration",
                    r"\int " + sp.latex(expression) + r"\,d" + variable_name
                ))

                result = sp.integrate(expression, x)
                final_latex = sp.latex(result) + r" + C"
                answer = str(result) + " + C"

                steps.append((
                    "Step 3: Integrate the expression",
                    final_latex
                ))

            else:
                a = sp.sympify(lower_limit)
                b = sp.sympify(upper_limit)

                steps.append((
                    "Step 2: Apply Definite Integration",
                    r"\int_{" + sp.latex(a) + "}^{" + sp.latex(b)
                    + "} " + sp.latex(expression) + r"\,d" + variable_name
                ))

                antiderivative = sp.integrate(expression, x)

                steps.append((
                    "Step 3: Find the Antiderivative",
                    sp.latex(antiderivative)
                ))

                steps.append((
                    "Step 4: Apply Upper and Lower Limits",
                    r"F(" + sp.latex(b) + r") - F(" + sp.latex(a) + ")"
                ))

                result = sp.integrate(expression, (x, a, b))
                final_latex = sp.latex(result)
                answer = str(result)

                steps.append((
                    "Step 5: Calculate the Final Value",
                    final_latex
                ))

            st.success("Integration completed successfully!")
            st.write("### Step-by-Step Solution")
            display_steps(steps)

            st.write("### Final Answer")
            st.latex(final_latex)

            save_history(
                f"{integration_type}: {expression_input}",
                answer,
                final_latex,
                steps
            )

        except Exception as error:
            st.error(f"Unable to integrate: {error}")


# ==================================================
# MODULE 5: GRAPH PLOTTING
# ==================================================

elif mode == "Graph Plotting":

    st.write("### Mathematical Graph Plotter")

    st.info(
        "Enter one function per line. "
        "Example: x**2 or sin(x)"
    )

    functions_input = st.text_area(
        "Enter mathematical functions:",
        value="x**2\n2*x + 3\nsin(x)",
        height=120
    )

    col1, col2 = st.columns(2)

    with col1:
        x_min = st.number_input(
            "X-axis minimum",
            value=-10.0
        )

    with col2:
        x_max = st.number_input(
            "X-axis maximum",
            value=10.0
        )

    if st.button("Generate Graph 📈", key="generate_graph"):

        try:
            if x_min >= x_max:
                raise ValueError("Maximum value must be greater than minimum value.")

            function_lines = [
                line.strip()
                for line in functions_input.splitlines()
                if line.strip()
            ]

            if not function_lines:
                raise ValueError("Please enter at least one function.")

            x = sp.Symbol("x")
            x_values = np.linspace(x_min, x_max, 500)

            fig, ax = plt.subplots(figsize=(9, 5))

            plotted = 0
            graph_steps = []

            for function_text in function_lines:

                expression = sp.sympify(
                    function_text,
                    locals={"x": x}
                )

                if expression.free_symbols - {x}:
                    raise ValueError(
                        f"Function {function_text} contains unsupported variables."
                    )

                function = sp.lambdify(x, expression, modules=["numpy"])

                y_values = np.asarray(
                    function(x_values),
                    dtype=float
                )

                if y_values.ndim == 0:
                    y_values = np.full_like(x_values, y_values)

                y_values = np.broadcast_to(y_values, x_values.shape)
                y_values = np.where(
                    np.isfinite(y_values),
                    y_values,
                    np.nan
                )

                ax.plot(
                    x_values,
                    y_values,
                    label=f"y = {function_text}"
                )

                graph_steps.append((
                    f"Function {plotted + 1}",
                    sp.latex(sp.Eq(sp.Symbol("y"), expression))
                ))

                plotted += 1

            ax.axhline(0, linewidth=1)
            ax.axvline(0, linewidth=1)
            ax.set_xlabel("X-axis")
            ax.set_ylabel("Y-axis")
            ax.set_title("Smart Math Solver - Function Graph")
            ax.grid(True, alpha=0.3)
            ax.legend()

            st.success("Graph generated successfully!")
            st.pyplot(fig)
            plt.close(fig)

            st.write("### Functions Plotted")
            display_steps(graph_steps)

            save_history(
                "Graph: " + ", ".join(function_lines),
                f"{plotted} function(s) plotted",
                None,
                graph_steps
            )

        except Exception as error:
            st.error(f"Unable to generate graph: {error}")


# ==================================================
# MODULE 6: EXAMPLE QUESTIONS
# ==================================================

elif mode == "Example Questions":

    st.write("### Ready-Made Mathematics Examples")

    topic = st.selectbox(
        "Select Mathematics Topic",
        [
            "Linear Equations",
            "Quadratic Equations",
            "Simplification",
            "Matrices",
            "Differentiation",
            "Integration"
        ]
    )

    examples = {
        "Linear Equations": [
            ("2*x + 5 = 15", "x = 5"),
            ("3*x + 6 = 18", "x = 4"),
            ("5*x - 10 = 20", "x = 6")
        ],
        "Quadratic Equations": [
            ("x**2 - 4 = 0", "[-2, 2]"),
            ("x**2 + 5*x + 6 = 0", "[-3, -2]"),
            ("x**2 - 9 = 0", "[-3, 3]")
        ],
        "Simplification": [
            ("(x + 2)**2", "x**2 + 4*x + 4"),
            ("(a + b)**2", "a**2 + 2*a*b + b**2"),
            ("sqrt(25)", "5")
        ],
        "Matrices": [
            ("Determinant of [[1, 2], [3, 4]]", "-2"),
            ("Transpose of [[1, 2], [3, 4]]", "[[1, 3], [2, 4]]"),
            ("Rank of [[1, 2], [2, 4]]", "1")
        ],
        "Differentiation": [
            ("Derivative of x**2", "2*x"),
            ("Derivative of x**3", "3*x**2"),
            ("Derivative of sin(x)", "cos(x)")
        ],
        "Integration": [
            ("Integral of x**2", "x**3/3 + C"),
            ("Integral of 2*x", "x**2 + C"),
            ("Integral of cos(x)", "sin(x) + C")
        ]
    }

    selected_example = st.selectbox(
        "Choose an Example",
        [item[0] for item in examples[topic]]
    )

    expected_answer = dict(examples[topic])[selected_example]

    st.write("### Selected Question")
    st.code(selected_example)

    if st.button("Show Example Answer 💡", key="show_example"):

        if topic == "Linear Equations" or topic == "Quadratic Equations":
            left, right = selected_example.split("=", 1)
            variable = list(
                sp.sympify(left).free_symbols |
                sp.sympify(right).free_symbols
            )

            if len(variable) == 1:
                result = sp.solve(
                    sp.Eq(sp.sympify(left), sp.sympify(right)),
                    variable[0]
                )
                st.latex(
                    sp.latex(variable[0]) + " = " + sp.latex(result)
                )
            else:
                st.write(expected_answer)

        elif topic == "Simplification":
            expression = sp.sympify(selected_example)
            result = sp.expand(sp.simplify(expression))
            st.latex(sp.latex(result))

        elif topic == "Matrices":
            if selected_example.startswith("Determinant"):
                matrix = parse_matrix("[[1, 2], [3, 4]]")
                result = matrix.det()
                st.latex(r"\det(A) = " + sp.latex(result))

            elif selected_example.startswith("Transpose"):
                matrix = parse_matrix("[[1, 2], [3, 4]]")
                result = matrix.T
                st.latex(sp.latex(result))

            else:
                matrix = parse_matrix("[[1, 2], [2, 4]]")
                result = matrix.rank()
                st.write(f"Rank = {result}")

        elif topic == "Differentiation":
            expression_text = selected_example.replace(
                "Derivative of ", ""
            )
            x = sp.Symbol("x")
            result = sp.diff(sp.sympify(expression_text), x)
            st.latex(sp.latex(result))

        elif topic == "Integration":
            expression_text = selected_example.replace(
                "Integral of ", ""
            )
            x = sp.Symbol("x")
            result = sp.integrate(sp.sympify(expression_text), x)
            st.latex(sp.latex(result) + " + C")

        st.success("Expected Answer: " + expected_answer)


# ==================================================
# SOLUTION HISTORY
# ==================================================

st.divider()
st.title("📚 Solution History")

if st.session_state.history:

    st.write("Your previously solved problems:")

    if st.button("🗑️ Clear History"):
        st.session_state.history = []
        st.rerun()

    for index, item in enumerate(
        st.session_state.history,
        start=1
    ):

        with st.expander(
            f"Problem {index}: {item['problem']}"
        ):

            st.write("**Question:**")
            st.code(item["problem"])

            st.write("**Complete Step-by-Step Solution:**")
            display_steps(item["steps"])

            st.write("**Final Answer:**")

            if item.get("answer_latex"):
                st.latex(item["answer_latex"])
            else:
                st.success(item["answer"])

else:

    st.info(
        "No previous solutions yet. "
        "Solve a problem to see your history!"
    )

st.divider()
st.caption("Smart Math Solver | Mini Project")
