
import streamlit as st
import sympy as sp
import ast

st.set_page_config(
    page_title="Smart Math Solver",
    page_icon="🧮",
    layout="centered"
)

# Load Black and Gold Theme
with open("style.css", encoding="utf-8") as f:
    st.markdown(
        f"<style>{f.read()}</style>",
        unsafe_allow_html=True
    )

# Initialize History
if "history" not in st.session_state:
    st.session_state.history = []


# MATRIX INPUT VALIDATION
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


# APP HEADING
st.title("🧮 Smart Math Solver")
st.subheader("Your Personal Mathematics Assistant")

st.write("Choose a mathematics topic to get started.")

mode = st.selectbox(
    "Select Calculator",
    [
        "Equation & Expression Solver",
        "Matrices & Determinants"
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

                # EQUATION SOLVING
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

                        # LINEAR EQUATION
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

                        # QUADRATIC EQUATION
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
                                    "Each factor is set equal to zero."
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
                                str(solutions)
                            ))

                            solution_text = str(solutions)

                    else:

                        solutions = sp.solve(equation)

                        steps.append((
                            "Step 3: Solve the equation",
                            str(solutions)
                        ))

                        solution_text = str(solutions)

                # EXPRESSION SOLVING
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

                # DISPLAY SOLUTION
                st.success("Solution generated successfully!")

                for heading, content in steps:

                    st.write(f"### {heading}")

                    try:
                        st.latex(content)
                    except Exception:
                        st.write(content)

                st.write("### Final Answer")
                st.success(solution_text)

                # SAVE HISTORY
                st.session_state.history.insert(
                    0,
                    {
                        "problem": problem,
                        "answer": solution_text,
                        "answer_latex": None,
                        "steps": steps
                    }
                )

            except Exception:

                st.error(
                    "Invalid expression! Please try again."
                )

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

            # DETERMINANT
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

            # INVERSE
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

            # TRANSPOSE
            elif operation == "Transpose":

                result = A.T

                steps.append((
                    "Step 2: Interchange rows and columns",
                    sp.latex(result)
                ))

            # RANK
            elif operation == "Rank":

                result = A.rank()

                steps.append((
                    "Step 2: Calculate matrix rank",
                    r"\operatorname{Rank}(A) = " + sp.latex(result)
                ))

            # TRACE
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

            # OPERATIONS WITH TWO MATRICES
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

            # DISPLAY MATRIX STEPS
            st.write("### Step-by-Step Solution")

            for heading, content in steps[1:]:

                st.write(f"**{heading}**")

                try:
                    st.latex(content)
                except Exception:
                    st.write(content)

            # FINAL ANSWER
            st.write("### Final Answer")

            if isinstance(result, sp.MatrixBase):

                st.latex(sp.latex(result))

                answer_text = str(result)
                answer_latex = sp.latex(result)

            else:

                st.success(str(result))

                answer_text = str(result)
                answer_latex = sp.latex(result)

            # SAVE MATRIX HISTORY
            st.session_state.history.insert(
                0,
                {
                    "problem": (
                        operation
                        + " | A = "
                        + matrix_a_input
                        + (
                            " | B = " + matrix_b_input
                            if operation in binary_operations
                            else ""
                        )
                    ),
                    "answer": answer_text,
                    "answer_latex": answer_latex,
                    "steps": steps
                }
            )

        except Exception as error:

            st.error(str(error))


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

            for heading, content in item["steps"]:

                st.write(f"**{heading}**")

                try:
                    st.latex(content)
                except Exception:
                    st.write(content)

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
