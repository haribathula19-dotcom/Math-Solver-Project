
import streamlit as st
import sympy as sp
import ast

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
        "Integration"
    ]
)


# ==================================================
# MODULE 1: EQUATION AND EXPRESSION SOLVER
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
                solution_text = ""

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

                    variables = list(
                        lhs.free_symbols | rhs.free_symbols
                    )

                    if len(variables) == 1:

                        x = variables[0]
                        poly = sp.Poly(difference, x)
                        degree = poly.degree()

                        if degree == 1:

                            coefficient = poly.coeff_monomial(x)
                            constant = poly.coeff_monomial(1)

                            steps.append((
                                "Step 3: Move the constant",
                                sp.latex(coefficient*x)
                                + " = "
                                + sp.latex(-constant)
                            ))

                            answer = sp.simplify(
                                -constant / coefficient
                            )

                            steps.append((
                                "Step 4: Divide by the coefficient",
                                sp.latex(x)
                                + " = "
                                + sp.latex(answer)
                            ))

                            solution_text = f"{x} = {answer}"

                        elif degree == 2:

                            factorized = sp.factor(difference)
                            solutions = sp.solve(equation, x)

                            if factorized != difference and len(solutions) == 2:

                                steps.append((
                                    "Step 3: Factorisation",
                                    sp.latex(factorized) + " = 0"
                                ))

                                steps.append((
                                    "Step 4: Equate each factor to zero",
                                    r"\text{Set each factor equal to zero}"
                                ))

                                for factor in sp.Mul.make_args(factorized):

                                    if factor.has(x):
                                        steps.append((
                                            "Factor",
                                            sp.latex(factor) + " = 0"
                                        ))

                            else:

                                a = poly.coeff_monomial(x**2)
                                b = poly.coeff_monomial(x)
                                c = poly.coeff_monomial(1)

                                steps.append((
                                    "Step 3: Apply Quadratic Formula",
                                    r"x = \frac{-b \pm \sqrt{b^2-4ac}}{2a}"
                                ))

                                steps.append((
                                    "Step 4: Substitute the values",
                                    r"x = \frac{-("
                                    + sp.latex(b)
                                    + r") \pm \sqrt{("
                                    + sp.latex(b)
                                    + r")^2-4("
                                    + sp.latex(a)
                                    + r")("
                                    + sp.latex(c)
                                    + r")}}{2("
                                    + sp.latex(a)
                                    + r")}"
                                ))

                            for value in solutions:
                                steps.append((
                                    "Solution",
                                    sp.latex(x) + " = " + sp.latex(value)
                                ))

                            solution_text = str(solutions)

                        else:

                            solutions = sp.solve(equation, x)

                            steps.append((
                                "Step 3: Solve the equation",
                                sp.latex(solutions)
                            ))

                            solution_text = str(solutions)

                    else:

                        solutions = sp.solve(equation)

                        steps.append((
                            "Step 3: Solve the equation",
                            sp.latex(solutions)
                        ))

                        solution_text = str(solutions)

                else:

                    expression = sp.sympify(problem)

                    steps.append((
                        "Step 1: Given Expression",
                        sp.latex(expression)
                    ))

                    simplified = sp.simplify(expression)

                    steps.append((
                        "Step 2: Simplification",
                        sp.latex(simplified)
                    ))

                    expanded = sp.expand(simplified)

                    steps.append((
                        "Step 3: Expansion",
                        sp.latex(expanded)
                    ))

                    solution_text = str(expanded)

                st.success("Solution generated successfully!")

                display_steps(steps)

                st.write("### Final Answer")
                st.success(solution_text)

                save_history(
                    problem,
                    solution_text,
                    None,
                    steps
                )

            except Exception:
                st.error("Invalid expression! Please try again.")

        else:
            st.warning("Please enter a mathematical problem.")


# ==================================================
# MODULE 2: MATRICES AND DETERMINANTS
# ==================================================

elif mode == "Matrices & Determinants":

    st.write("### Matrix Calculator")

    st.info(
        "Enter matrices using square brackets. "
        "Example: [[1, 2], [3, 4]]"
    )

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

            steps = []

            steps.append((
                "Step 1: Given Matrix A",
                sp.latex(A)
            ))

            st.success("Matrix A detected successfully!")

            st.write("### Step 1: Given Matrix A")
            st.latex(sp.latex(A))

            result = None

            if operation == "Determinant":

                if A.rows != A.cols:
                    raise ValueError(
                        "Determinant requires a square matrix."
                    )

                det = A.det()

                steps.append((
                    "Step 2: Determinant of Matrix A",
                    r"\det(A)"
                ))

                if A.shape == (2, 2):

                    a, b = A[0, 0], A[0, 1]
                    c, d = A[1, 0], A[1, 1]

                    calculation = a*d - b*c

                    steps.append((
                        "Step 3: Apply ad - bc",
                        sp.latex(a) + r"\times" + sp.latex(d)
                        + " - "
                        + sp.latex(b) + r"\times" + sp.latex(c)
                    ))

                    steps.append((
                        "Step 4: Simplification",
                        sp.latex(calculation)
                    ))

                else:

                    steps.append((
                        "Step 3: Calculate determinant",
                        r"\det(A) = " + sp.latex(det)
                    ))

                result = det

            elif operation == "Inverse":

                if A.rows != A.cols:
                    raise ValueError(
                        "Inverse requires a square matrix."
                    )

                det = A.det()

                steps.append((
                    "Step 2: Calculate determinant",
                    r"\det(A) = " + sp.latex(det)
                ))

                if det == 0:
                    raise ValueError(
                        "Inverse does not exist because determinant is zero."
                    )

                result = A.inv()

                steps.append((
                    "Step 3: Calculate inverse",
                    sp.latex(result)
                ))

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
                    raise ValueError(
                        "Trace requires a square matrix."
                    )

                result = A.trace()

                steps.append((
                    "Step 2: Add the diagonal elements",
                    r"\operatorname{Trace}(A) = " + sp.latex(result)
                ))

            else:

                B = parse_matrix(matrix_b_input)

                steps.append((
                    "Step 2: Given Matrix B",
                    sp.latex(B)
                ))

                st.write("### Step 2: Given Matrix B")
                st.latex(sp.latex(B))

                if operation == "Addition (A + B)":

                    if A.shape != B.shape:
                        raise ValueError(
                            "Both matrices must have the same dimensions."
                        )

                    result = A + B

                    steps.append((
                        "Step 3: Add corresponding elements",
                        sp.latex(result)
                    ))

                elif operation == "Subtraction (A - B)":

                    if A.shape != B.shape:
                        raise ValueError(
                            "Both matrices must have the same dimensions."
                        )

                    result = A - B

                    steps.append((
                        "Step 3: Subtract corresponding elements",
                        sp.latex(result)
                    ))

                elif operation == "Multiplication (A × B)":

                    if A.cols != B.rows:
                        raise ValueError(
                            "Columns of A must equal rows of B."
                        )

                    result = A * B

                    steps.append((
                        "Step 3: Multiply rows and columns",
                        sp.latex(result)
                    ))

            st.write("### Step-by-Step Solution")
            display_steps(steps[1:])

            st.write("### Final Answer")

            if isinstance(result, sp.MatrixBase):
                st.latex(sp.latex(result))
            else:
                st.success(str(result))

            answer_text = str(result)
            answer_latex = sp.latex(result)

            save_history(
                operation + " | A = " + matrix_a_input
                + (
                    " | B = " + matrix_b_input
                    if operation in binary_operations
                    else ""
                ),
                answer_text,
                answer_latex,
                steps
            )

        except Exception as error:
            st.error(str(error))


# ==================================================
# MODULE 3: DIFFERENTIATION
# ==================================================

elif mode == "Differentiation":

    st.write("### Differentiation Calculator")

    st.info(
        "Calculate derivatives of mathematical expressions."
    )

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

            if not variable_name.isidentifier():
                raise ValueError("Enter a valid variable name.")

            x = sp.Symbol(variable_name)

            expression = sp.sympify(
                expression_input,
                locals={variable_name: x}
            )

            steps = []

            steps.append((
                "Step 1: Given Expression",
                sp.latex(expression)
            ))

            steps.append((
                "Step 2: Apply Differentiation",
                r"\frac{d}{d" + variable_name + "}"
                + r"\left(" + sp.latex(expression) + r"\right)"
            ))

            current = expression

            for i in range(1, order + 1):

                current = sp.diff(current, x)

                steps.append((
                    f"Step {i + 2}: Derivative {i}",
                    sp.latex(current)
                ))

            st.success("Differentiation completed successfully!")

            st.write("### Step-by-Step Solution")
            display_steps(steps)

            st.write("### Final Answer")
            st.latex(sp.latex(current))

            save_history(
                f"Derivative of {expression_input} "
                f"(Order {order}, variable {variable_name})",
                str(current),
                sp.latex(current),
                steps
            )

        except Exception as error:
            st.error(f"Unable to differentiate: {error}")


# ==================================================
# MODULE 4: INTEGRATION
# ==================================================

elif mode == "Integration":

    st.write("### Integration Calculator")

    st.info(
        "Calculate indefinite and definite integrals."
    )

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
        [
            "Indefinite Integration",
            "Definite Integration"
        ]
    )

    lower_limit = 0
    upper_limit = 1

    if integration_type == "Definite Integration":

        col1, col2 = st.columns(2)

        with col1:
            lower_limit = st.text_input(
                "Lower Limit",
                value="0"
            )

        with col2:
            upper_limit = st.text_input(
                "Upper Limit",
                value="2"
            )

    if st.button("Integrate 🚀", key="integrate"):

        try:

            if not expression_input.strip():
                raise ValueError("Please enter an expression.")

            if not variable_name.isidentifier():
                raise ValueError("Enter a valid variable name.")

            x = sp.Symbol(variable_name)

            expression = sp.sympify(
                expression_input,
                locals={variable_name: x}
            )

            steps = []

            steps.append((
                "Step 1: Given Expression",
                sp.latex(expression)
            ))

            if integration_type == "Indefinite Integration":

                steps.append((
                    "Step 2: Apply Integration",
                    r"\int " + sp.latex(expression)
                    + r"\,d" + variable_name
                ))

                result = sp.integrate(expression, x)

                steps.append((
                    "Step 3: Integrate the expression",
                    sp.latex(result)
                ))

                final_latex = sp.latex(result) + " + C"
                answer_text = str(result) + " + C"

            else:

                a = sp.sympify(lower_limit)
                b = sp.sympify(upper_limit)

                steps.append((
                    "Step 2: Apply Definite Integration",
                    r"\int_{" + sp.latex(a) + "}^{" + sp.latex(b)
                    + "} " + sp.latex(expression)
                    + r"\,d" + variable_name
                ))

                antiderivative = sp.integrate(expression, x)

                steps.append((
                    "Step 3: Find the Antiderivative",
                    sp.latex(antiderivative)
                ))

                steps.append((
                    "Step 4: Apply Upper and Lower Limits",
                    r"F(" + sp.latex(b) + r") - F("
                    + sp.latex(a) + ")"
                ))

                result = sp.integrate(
                    expression,
                    (x, a, b)
                )

                steps.append((
                    "Step 5: Calculate the Final Value",
                    sp.latex(result)
                ))

                final_latex = sp.latex(result)
                answer_text = str(result)

            st.success("Integration completed successfully!")

            st.write("### Step-by-Step Solution")
            display_steps(steps)

            st.write("### Final Answer")
            st.latex(final_latex)

            save_history(
                f"{integration_type}: {expression_input}",
                answer_text,
                final_latex,
                steps
            )

        except Exception as error:
            st.error(f"Unable to integrate: {error}")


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
